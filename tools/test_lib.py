#!/usr/bin/env python3
"""Tests for the shared helpers in tools/_lib.py.

The cases pin the debug-name globs (AGENTS.md: debug artifacts are never
committed), the fence state, the output sanitiser and the cost-line grammar,
plus two guards: one copy of each moved helper, and no tool writes bytecode
when it imports _lib.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_lib.py [-v]
"""

import ast
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _lib as lib  # noqa: E402

TOOLS = ("claimcheck", "lane-brief", "lanecheck", "ledger", "snapshot",
         "task", "taskcommit", "mkmanifest")

# Names that only tools/_lib.py may define; a tool may wrap or alias them.
HELPER_NAMES = ("is_inside", "debug_name", "fence_step", "printable",
                "cost_numbers")
CONSTANT_NAMES = ("DEBUG_GLOBS", "COST_NUMBERS", "COST_PREFIX",
                  "LANE_COST_PREFIX")
DEBUG_STRINGS = ("vmcore*", "vmlinux*", "core.*", "*.debug")
LIB_MODULES = ("lib", "_lib")


class GlobTest(unittest.TestCase):
    def test_T_glob_pins_the_five_names(self):
        self.assertEqual(lib.DEBUG_GLOBS,
                         ("vmcore*", "vmlinux*", "core", "core.*", "*.debug"))

    def test_T_debug_matches(self):
        for name in ("vmcore", "vmcore-5.14.0", "vmlinux", "vmlinux-5.14.0-1",
                     "core", "core.4242", "app.debug"):
            with self.subTest(name=name):
                self.assertTrue(lib.debug_name(name))
        for name in ("notes.md", "scoreboard.md", "mycore", "a.debug.md",
                     "corefile"):
            with self.subTest(name=name):
                self.assertFalse(lib.debug_name(name))

    def test_T_inside(self):
        base = Path("/a/b")
        self.assertTrue(lib.is_inside(base, base))
        self.assertTrue(lib.is_inside(base, Path("/a/b/c/d")))
        self.assertFalse(lib.is_inside(base, Path("/a/x")))
        self.assertFalse(lib.is_inside(base, Path("/a/bc")))


class FenceTest(unittest.TestCase):
    def test_T_fence_opens_and_closes(self):
        self.assertEqual(lib.fence_step("```", None), ("`", 3))
        self.assertIsNone(lib.fence_step("```", ("`", 3)))
        self.assertEqual(lib.fence_step("~~~", None), ("~", 3))
        self.assertIsNone(lib.fence_step("~~~", ("~", 3)))
        self.assertIsNone(lib.fence_step("````", ("`", 3)))

    def test_T_fence_other_cases(self):
        # A tilde line does not close a backtick fence.
        self.assertEqual(lib.fence_step("~~~", ("`", 3)), ("`", 3))
        # A shorter closer does not close.
        self.assertEqual(lib.fence_step("``", ("`", 3)), ("`", 3))
        # Text after the closer does not close.
        self.assertEqual(lib.fence_step("``` x", ("`", 3)), ("`", 3))
        # A backtick opener holding another backtick is no fence.
        self.assertIsNone(lib.fence_step("``` `", None))
        self.assertIsNone(lib.fence_step("plain", None))
        self.assertIsNone(lib.fence_step("~~", None))


class PrintTest(unittest.TestCase):
    def test_T_print_maps_and_cuts(self):
        self.assertEqual(lib.printable("\x01"), " ")
        self.assertEqual(lib.printable("\u200e"), " ")
        self.assertEqual(lib.printable("|"), "|")
        self.assertEqual(lib.printable("abcdef", 3), "abc")
        self.assertEqual(lib.printable("\x01abcdef", 3), " ab")


class CostTest(unittest.TestCase):
    def test_T_cost_numbers(self):
        self.assertEqual(lib.cost_numbers("in=1 out=2"), (1, 2))
        self.assertEqual(lib.cost_numbers("in=1 out=2 trailing"), (1, 2))
        self.assertIsNone(lib.cost_numbers("in=1"))
        self.assertIsNone(lib.cost_numbers("out=1 in=2"))
        self.assertIsNone(lib.cost_numbers(" in=1 out=2"))
        self.assertIsNone(lib.cost_numbers("in=\u0661 out=2"))


class OneCopyTest(unittest.TestCase):
    def modules(self):
        """Every Python source in tools/ except _lib.py and test_*.py."""
        for path in sorted(HERE.iterdir()):
            if not path.is_file() or path.name == "_lib.py":
                continue
            if path.name.startswith("test_") and path.name.endswith(".py"):
                continue
            with path.open(encoding="utf-8", errors="replace") as handle:
                first = handle.readline()
            if path.name.endswith(".py") or (
                    first.startswith("#!") and "python" in first):
                yield path

    def tree(self, path):
        return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_T_no_local_helper(self):
        for path in self.modules():
            tree = self.tree(path)
            for node in tree.body:
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if node.name not in HELPER_NAMES:
                    continue
                with self.subTest(tool=path.name, name=node.name):
                    self.assertTrue(
                        _uses_lib(node, node.name),
                        f"{path.name}:{node.lineno} defines {node.name} "
                        f"without calling lib.{node.name}",
                    )

    def test_T_no_local_constant(self):
        for path in self.modules():
            tree = self.tree(path)
            for node in tree.body:
                if isinstance(node, ast.Assign):
                    targets, value = node.targets, node.value
                elif isinstance(node, ast.AnnAssign) and node.value is not None:
                    targets, value = [node.target], node.value
                else:
                    continue
                for target in targets:
                    for name in _target_names(target):
                        if name not in CONSTANT_NAMES:
                            continue
                        with self.subTest(tool=path.name, name=name):
                            self.assertTrue(
                                _uses_lib(value, name),
                                f"{path.name}:{node.lineno} assigns {name} "
                                f"a literal instead of lib.{name}",
                            )

    def test_T_no_debug_string(self):
        for path in self.modules():
            tree = self.tree(path)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Constant):
                    continue
                with self.subTest(tool=path.name, value=node.value):
                    self.assertNotIn(
                        node.value, DEBUG_STRINGS,
                        f"{path.name}:{node.lineno} holds a debug glob",
                    )

    def test_T_task_has_no_tokens_copy(self):
        """tools/task must call lib.tokens, never define its own."""
        tree = self.tree(HERE / "task")
        names = [node.name for node in tree.body
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        self.assertNotIn("tokens", names,
                         "tools/task defines a local tokens(); use lib.tokens")


def _uses_lib(node, name):
    """True when the subtree reads lib.NAME: a wrapper, an alias or a derived
    value such as re.compile(lib.NAME) is not a second copy."""
    return any(isinstance(child, ast.Attribute)
               and isinstance(child.value, ast.Name)
               and child.value.id in LIB_MODULES
               and child.attr == name
               for child in ast.walk(node))


def _target_names(target):
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            yield from _target_names(element)


class GuardShapeTest(unittest.TestCase):
    """The predicate behind the constant and helper guards, on small sources."""

    def uses(self, source, name):
        return _uses_lib(ast.parse(source), name)

    def test_T_wrapper_alias_and_derived_value_are_allowed(self):
        self.assertTrue(self.uses("COST_PREFIX = lib.COST_PREFIX", "COST_PREFIX"))
        self.assertTrue(self.uses(
            "COST_NUMBERS = re.compile(lib.COST_NUMBERS)", "COST_NUMBERS"))
        self.assertTrue(self.uses(
            "def is_inside(b, p):\n    return lib.is_inside(b, p)", "is_inside"))
        self.assertTrue(self.uses("COST_PREFIX = _lib.COST_PREFIX", "COST_PREFIX"))

    def test_T_literal_or_other_name_is_a_copy(self):
        self.assertFalse(self.uses("COST_PREFIX = 'cost: '", "COST_PREFIX"))
        self.assertFalse(self.uses(
            "LANE_COST_PREFIX = lib.COST_PREFIX", "LANE_COST_PREFIX"))
        self.assertFalse(self.uses(
            "def is_inside(b, p):\n    return b == p", "is_inside"))


class NoBytecodeTest(unittest.TestCase):
    def test_T_pyc(self):
        env = dict(os.environ)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        env.pop("PYTHONPYCACHEPREFIX", None)
        for name in TOOLS:
            with self.subTest(tool=name):
                with tempfile.TemporaryDirectory(prefix="lib-pyc-") as tmp:
                    folder = Path(tmp)
                    for source in (HERE / name, HERE / "_lib.py"):
                        shutil.copyfile(source, folder / source.name)
                    result = subprocess.run(
                        [sys.executable, str(folder / name), "--help"],
                        capture_output=True, text=True, env=env,
                        cwd=str(folder),
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertFalse((folder / "__pycache__").exists(),
                                     f"{name} wrote bytecode")


if __name__ == "__main__":
    unittest.main()

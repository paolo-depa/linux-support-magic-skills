#!/usr/bin/env python3
"""Tests for the shared helpers in tools/_lib.py.

The cases pin the debug-name globs (AGENTS.md: debug artifacts are never
committed), the fence state, the output sanitiser and the cost-line grammar,
plus two guards: one copy of each moved helper, and no tool writes bytecode
when it imports _lib.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_lib.py [-v]
"""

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
         "taskcommit", "mkmanifest")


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
    def source(self, name):
        return (HERE / name).read_text(encoding="utf-8")

    def test_T_one_copy(self):
        for name in ("snapshot", "taskcommit", "mkmanifest"):
            text = self.source(name)
            with self.subTest(name=name):
                self.assertNotIn("def is_inside", text)
                self.assertNotIn("def debug_name", text)
                self.assertNotIn('"vmcore*"', text)
        for name in ("claimcheck", "lane-brief", "lanecheck"):
            with self.subTest(name=name):
                self.assertNotIn("def fence_step", self.source(name))
        for name in ("claimcheck", "lanecheck"):
            with self.subTest(name=name):
                self.assertNotIn("def printable", self.source(name))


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

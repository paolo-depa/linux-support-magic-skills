#!/usr/bin/env python3
"""Tests for tools/task against a temporary repository.

Every case builds its own backlog and card spec under a temporary directory
and runs a temporary copy of the tool, so the real checkout is never read or
written.

Usage: python3 tools/test_task.py [-v]
"""

import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "task"
LIB = HERE / "_lib.py"

# Three rows, the last with a Needs cell that names the first two.
INDEX = (
    "# Backlog\n\n"
    "## Tasks\n\n"
    "| ID | Task | Tier | Pts | Needs | Done when |\n"
    "| - | - | - | - | - | - |\n"
    "| T001 | First task | M | 1 | - | it works |\n"
    "| T002 | Second task | M | 1 | - | it works |\n"
    "| T003 | Third task | M | 1 | T001 T002 | it works |\n"
)

SPEC = (
    "# Card spec\n\n"
    "## Location and identity\n\nOne.\n\n"
    "## Front matter\n\nTwo.\n\n"
    "## Body\n\nThree.\n\n"
    "## Rules\n\nFour.\n\n"
    "## Worked example\n\nFive.\n"
)


class TaskTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="task-")
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def copy_tools(self):
        tools = self.root / "tools"
        tools.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TOOL, tools / "task")
        shutil.copyfile(LIB, tools / "_lib.py")
        return tools / "task"

    def build(self):
        self.write("dev/backlog/INDEX.md", INDEX)
        self.write("dev/card-spec.md", SPEC)
        return self.copy_tools()

    def run_tool(self, tool, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(tool), *args],
                              capture_output=True, text=True, env=env)

    # -- acceptance 1: task, dependencies and spec blocks -----------------

    def test_1_prints_the_three_blocks(self):
        tool = self.build()
        result = self.run_tool(tool, "T001")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("=== TASK T001 ===", result.stdout)
        self.assertIn("=== DEPENDENCIES ===", result.stdout)
        self.assertIn("=== CARD SPEC (digest) ===", result.stdout)
        self.assertIn("=== RESEARCH (named in the task row) ===", result.stdout)

        with_needs = self.run_tool(tool, "T003")
        self.assertEqual(with_needs.returncode, 0, with_needs.stderr)
        self.assertIn("T001: First task", with_needs.stdout)
        self.assertIn("T002: Second task", with_needs.stdout)

    # -- acceptance 2: --no-spec leaves the spec block out -----------------

    def test_2_no_spec_omits_the_block(self):
        tool = self.build()
        result = self.run_tool(tool, "T001", "--no-spec")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("=== TASK T001 ===", result.stdout)
        self.assertNotIn("=== CARD SPEC", result.stdout)
        self.assertNotIn("## Location and identity", result.stdout)

    # -- acceptance 3: an unknown task id is exit 2 -----------------------

    def test_3_unknown_id_exits_two(self):
        tool = self.build()
        result = self.run_tool(tool, "T999")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("error:", result.stderr)
        self.assertIn("T999", result.stderr)

    # -- acceptance 4: a missing INDEX.md is exit 2 -----------------------

    def test_4_missing_index_exits_two(self):
        tool = self.copy_tools()
        result = self.run_tool(tool, "T001")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not found", result.stderr)

    # -- acceptance 5: the token line matches the output length ----------

    def test_5_token_line_matches_output(self):
        tool = self.build()
        result = self.run_tool(tool, "T001")
        self.assertEqual(result.returncode, 0, result.stderr)
        last = result.stderr.strip().split("\n")[-1]
        expected = math.ceil(len(result.stdout) / 3.5)
        self.assertEqual(last, f"tokens={expected} budget=2400 tasks=1")

    # -- acceptance 6: no bytecode without the environment flag -----------

    def test_6_no_bytecode_in_the_copy(self):
        env = dict(os.environ)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        env.pop("PYTHONPYCACHEPREFIX", None)
        tool = self.build()
        result = subprocess.run([sys.executable, str(tool), "T001"],
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((tool.parent / "__pycache__").exists(),
                         "the tool wrote bytecode next to its copy")

    # -- acceptance 7: the digest holds the four sections and no other ---

    def test_7_digest_sections(self):
        tool = self.build()
        result = self.run_tool(tool, "T001")
        self.assertEqual(result.returncode, 0, result.stderr)
        for heading in ("## Location and identity", "## Front matter",
                        "## Body", "## Rules"):
            self.assertIn(heading + "\n", result.stdout)
        self.assertNotIn("Worked example", result.stdout)
        self.assertNotIn("Five.", result.stdout)

    # -- acceptance 8: the budget drops, then truncates, research files ----

    def test_8_budget_drops_then_truncates(self):
        tool = self.build()
        index = INDEX + "| T004 | Fourth task | M | 1 | - | read 01_01 01_02 |\n"
        self.write("dev/backlog/INDEX.md", index)
        for number in ("01", "02"):
            body = "".join(f"note {number} line {n:03d}\n" for n in range(100))
            self.write(f"dev/research/01_topic/{number}_note.md", body)
        whole = self.run_tool(tool, "T004")
        self.assertEqual(whole.returncode, 0, whole.stderr)
        self.assertIn("01_topic/01_note.md", whole.stdout)
        self.assertIn("01_topic/02_note.md", whole.stdout)
        self.assertNotIn("truncated", whole.stdout)

        small = self.run_tool(tool, "T004", "--budget", "500")
        self.assertEqual(small.returncode, 0, small.stderr)
        self.assertNotIn("02_note.md", small.stdout)
        self.assertIn("<... truncated:", small.stdout)
        tokens = int(small.stderr.strip().split("\n")[-1].split()[0]
                     .split("=")[1])
        self.assertLessEqual(tokens, 500)


if __name__ == "__main__":
    unittest.main()

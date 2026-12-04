#!/usr/bin/env python3
"""Tests for tools/room against temporary files.

Every case builds its own files under a temporary directory. The bytecode case
copies the tool and `_lib.py` to a temporary directory and runs the copy with
`PYTHONDONTWRITEBYTECODE` unset.

Usage: tools/test_room.py [-v]
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # importing _lib in a test must not write a .pyc

HERE = Path(__file__).resolve().parent
TOOL = HERE / "room"
LIB = HERE / "_lib.py"
sys.path.insert(0, str(HERE))
import _lib as lib  # noqa: E402


class RoomTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="room-")
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return str(path)

    def run_tool(self, *args, env=None):
        if env is None:
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, env=env)

    # -- acceptance 1: one file, token and room figures -------------------

    def test_1_one_file(self):
        # 350 characters / 3.5 = 100 tokens; rooms are 560, 600, 700 minus 100.
        path = self.write("card.md", "a" * 350)
        result = self.run_tool(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0],
                         f"100 460 500 600 {path}")
        self.assertEqual(result.stdout.splitlines()[1], "files 1 over 0")

    # -- acceptance 2: --limit exit codes for the right sizes -------------

    def test_2_limit_exit_codes(self):
        first = self.write("a.md", "a" * 350)   # 100 tokens
        second = self.write("b.md", "b" * 350)  # 100 tokens
        result = self.run_tool(first, second, "--limit", "100")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "files 2 over 0")

        over = self.write("c.md", "c" * 351)    # 101 tokens
        result = self.run_tool(first, over, "--limit", "100")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines()[-1], "files 2 over 1")

    # -- acceptance 3: summary over 700 when --limit is absent ------------

    def test_3_summary_default_over_700(self):
        small = self.write("s.md", "a" * 350)    # 100 tokens
        big = self.write("b.md", "a" * 2451)     # 701 tokens
        result = self.run_tool(small, big)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "files 2 over 1")

    def test_3b_default_limit_boundary(self):
        # No --limit: 700 tokens is not over, 650 is far from it, 701 is over.
        mid = self.write("m.md", "a" * 2275)     # 650 tokens
        edge = self.write("e.md", "a" * 2450)    # 700 tokens
        result = self.run_tool(mid, edge)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "files 2 over 0")
        self.assertEqual(result.stdout.splitlines()[1],
                         f"700 -140 -100 0 {edge}")
        result = self.run_tool(edge, "--limit", "700")
        self.assertEqual(result.returncode, 0, result.stderr)

    # -- acceptance 4: a missing file is exit 2 with one error line -------

    def test_4_missing_file(self):
        missing = str(self.root / "nope.md")
        result = self.run_tool(missing)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertIn("nope.md", result.stderr)

    # -- acceptance 5: no __pycache__ with bytecode writing unset ---------

    def test_5_no_bytecode(self):
        tool = self.root / "room"
        shutil.copyfile(TOOL, tool)
        shutil.copyfile(LIB, self.root / "_lib.py")
        card = self.write("card.md", "a" * 350)
        env = dict(os.environ)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        result = subprocess.run([sys.executable, str(tool), card],
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "__pycache__").exists())

    # -- acceptance 6: a real card matches lib.tokens ---------------------

    def test_6_real_card(self):
        cards = sorted((HERE.parent / "deck" / "cards").rglob("*.md"))
        self.assertTrue(cards)
        card = cards[0]
        expected = lib.tokens(card.read_text(encoding="utf-8"))
        result = self.run_tool(str(card))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(int(result.stdout.split()[0]), expected)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for tools/state against temporary repositories.

Every case builds its own repository under a temporary directory; the last
case also reads the real repository, read-only, to check the five labels and
the live file counts.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_state.py [-v]
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "state"
ROOT = HERE.parent

EXPECTED = ("cards 3\n"
            "topics 2\n"
            "questions 4\n"
            "skills 1\n"
            "test-files 3\n")


class StateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="state-")
        self.repo = Path(self.tmp.name) / "repo"

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text=""):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def run_tool(self, *args, env=None):
        merged = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if env:
            merged.update(env)
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, env=merged)

    def build_repo(self):
        # 2 topics, 3 cards; a text file and a nested card are not cards.
        for rel in ("deck/cards/alpha/one.md", "deck/cards/alpha/two.md",
                    "deck/cards/beta/three.md"):
            self.write(rel, "# card\n")
        self.write("deck/cards/alpha/notes.txt", "not a card\n")
        self.write("deck/cards/alpha/deeper/four.md", "# nested\n")
        # A folder named like a card, a topic folder with no card and one that
        # holds only a non-card file are not cards and not topics.
        for rel in ("deck/cards/alpha/dir.md", "deck/cards/empty"):
            (self.repo / rel).mkdir(parents=True, exist_ok=True)
        self.write("deck/cards/gamma/notes.txt", "not a card\n")
        # 4 questions; the blank and the whitespace-only lines do not count.
        self.write("deck/eval/questions.jsonl", "q1\n  \nq2\n\t\nq3\nq4\n\n")
        # 2 skill folders, one without SKILL.md; a file is not a folder.
        self.write("skills/alpha/SKILL.md", "---\nname: alpha\n---\n")
        (self.repo / "skills" / "beta").mkdir(parents=True, exist_ok=True)
        self.write("skills/README.md", "not a skill\n")
        # 3 test files; a file with another suffix and a nested one are not.
        for name in ("test_one.py", "test_two.py", "test_three.py"):
            self.write(f"tools/{name}", "")
        self.write("tools/test_notes.txt", "")
        self.write("tools/fixtures/test_four.py", "")

    # -- acceptance 1: the exact five lines -------------------------------

    def test_1_exact_five_lines(self):
        self.build_repo()
        result = self.run_tool("--repo", str(self.repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, EXPECTED)
        self.assertEqual(result.stderr, "")

    # -- acceptance 2: a missing folder or path exits 2 -------------------

    def test_2_missing_repo_exits_2(self):
        result = self.run_tool("--repo", str(self.repo / "nope"))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr.count("\n"), 1)
        self.assertIn("no such directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_3_missing_counted_path_exits_2(self):
        for rel in ("deck/cards", "deck/eval/questions.jsonl",
                    "skills", "tools"):
            with self.subTest(rel=rel):
                self.build_repo()
                path = self.repo / rel
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                result = self.run_tool("--repo", str(self.repo))
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr.count("\n"), 1, result.stderr)
                self.assertIn(str(path), result.stderr)
                self.assertNotIn("Traceback", result.stderr)

        # --repo naming a file, not a folder, is the same kind of refusal.
        result = self.run_tool("--repo", str(self.repo / "deck" / "eval"
                                             / "questions.jsonl"))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr.count("\n"), 1)

    # -- acceptance 3: a temporary copy leaves no __pycache__ -------------

    def test_4_copy_writes_no_bytecode(self):
        self.build_repo()
        tools = self.repo / "tools"
        shutil.copyfile(TOOL, tools / "state")
        shutil.copyfile(HERE / "_lib.py", tools / "_lib.py")
        (tools / "state").chmod(0o755)
        env = dict(os.environ)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        env.pop("PYTHONPYCACHEPREFIX", None)
        # No --repo: the copy must default to the folder above its tools/.
        result = subprocess.run([sys.executable, str(tools / "state")],
                                capture_output=True, text=True, env=env,
                                cwd=str(self.repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, EXPECTED)
        self.assertEqual(list(self.repo.rglob("__pycache__")), [])

    # -- read-only and executable -----------------------------------------

    def test_5_read_only_and_executable(self):
        self.assertTrue(os.access(TOOL, os.X_OK), "tools/state is not executable")
        self.build_repo()
        before = {p.relative_to(self.repo).as_posix(): p.read_bytes()
                  for p in self.repo.rglob("*") if p.is_file()}
        result = self.run_tool("--repo", str(self.repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        after = {p.relative_to(self.repo).as_posix(): p.read_bytes()
                 for p in self.repo.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    # -- the real repository ----------------------------------------------

    def test_6_real_repository(self):
        result = self.run_tool("--repo", str(ROOT))
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.split("\n")
        self.assertEqual(lines[-1], "")
        labels = [line.split(" ")[0] for line in lines[:-1]]
        self.assertEqual(labels, ["cards", "topics", "questions",
                                  "skills", "test-files"])
        counts = {}
        for line in lines[:-1]:
            name, _, number = line.partition(" ")
            self.assertRegex(number, r"^[0-9]+$")
            counts[name] = int(number)
        live_cards = sum(1 for p in (ROOT / "deck" / "cards").glob("*/*.md")
                         if p.is_file())
        live_tests = sum(1 for p in (ROOT / "tools").glob("test_*.py")
                         if p.is_file())
        self.assertEqual(counts["cards"], live_cards)
        self.assertEqual(counts["test-files"], live_tests)


if __name__ == "__main__":
    unittest.main()

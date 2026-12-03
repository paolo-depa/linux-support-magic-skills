#!/usr/bin/env python3
"""Tests for tools/ledger against temporary logs.

Every case builds its own logs under a temporary directory; the last case also
reads the real dev/logs files, read-only, to check the published figures.

Usage: tools/test_ledger.py [-v]
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "ledger"
LOGS = HERE.parent / "dev" / "logs"


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ledger-")
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return str(path)

    def run_tool(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, env=env)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    # -- acceptance 1: golden table ---------------------------------------

    def test_1_golden_table(self):
        first = self.write("T100.md", (
            "# T100\n\n"
            "## Lane W1\n\nText.\n\n"
            "lane-cost: in=100 out=10 (estimate)\n\n"
            "## Lane W2\n\n"
            "lane-cost: in=50 out=5 (estimate)\n\n"
            "cost: in=150 out=15 (sum of the lane estimates)\n"
        ))
        second = self.write("R.md", (
            "# Lane R\n\ncost: in=7 out=3 (estimate)\n"
        ))
        result = self.run_tool(first, second)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (
            "| Task | Lanes | In | Out |\n"
            "| - | - | - | - |\n"
            "| T100 | 2 | 150 | 15 |\n"
            "| R | - | 7 | 3 |\n"
            "| Total | 2 | 157 | 18 |\n"
            "\n"
            "2 logs, 0 without a cost line.\n"
        ))

    # -- acceptance 2: two cost lines is a refusal ------------------------

    def test_2_two_cost_lines_refuse(self):
        log = self.write("T.md", (
            "# T\n\ncost: in=1 out=2\n\ncost: in=3 out=4\n"
        ))
        result = self.run_tool(log)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn(log, result.stderr)
        self.assertIn("lines 3, 5", result.stderr)

    # -- acceptance 3: a missing cost line --------------------------------

    def test_3_missing_cost_line(self):
        log = self.write("N.md", "# N\n\nNo cost here.\n")
        result = self.run_tool(log)
        self.assertEqual(result.returncode, 1)
        self.assertIn("| N | - | n/a | n/a |", result.stdout)
        self.assertIn("1 logs, 1 without a cost line.", result.stdout)
        self.assertIn("without a cost line: N", result.stdout)

        allowed = self.run_tool(log, "--allow-missing")
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertIn("| N | - | n/a | n/a |", allowed.stdout)

    # -- acceptance 4: --lanes --------------------------------------------

    def test_4_lanes_rows_and_bad_value(self):
        log = self.write("T.md", (
            "# T\n\n"
            "## Lane W1\n\nlane-cost: in=10 out=2 (estimate)\n\n"
            "## Lane W2\n\nlane-cost: oops\n\n"
            "cost: in=10 out=2\n"
        ))
        result = self.run_tool(log, "--lanes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| T/W1 | | 10 | 2 |", result.stdout)
        self.assertIn("| T/W2 | | n/a | n/a |", result.stdout)
        self.assertIn("W2", result.stderr)

        unlabeled = self.write("U.md", (
            "lane-cost: in=1 out=1\ncost: in=1 out=1\n"
        ))
        result = self.run_tool(unlabeled, "--lanes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| U/? | | 1 | 1 |", result.stdout)

    # -- acceptance 5: lane-sum note --------------------------------------

    def test_5_lane_sum_note(self):
        differ = self.write("D.md", (
            "# D\n\n## Lane W\n\nlane-cost: in=90 out=10\n\n"
            "cost: in=100 out=10\n"
        ))
        result = self.run_tool(differ)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "D: lane sums in=90 out=10 differ from the cost line",
            result.stdout,
        )

        same = self.write("S.md", (
            "# S\n\n## Lane W\n\nlane-cost: in=100 out=10\n\n"
            "cost: in=100 out=10\n"
        ))
        result = self.run_tool(same)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("differ from the cost line", result.stdout)

    # -- acceptance 6: per-card rounding ----------------------------------

    def test_6_per_card_rounding(self):
        log = self.write("T.md", "# T\n\ncost: in=5 out=1\n")
        result = self.run_tool(log, "--cards", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Per card (2 cards): in=3 out=1", result.stdout)

        result = self.run_tool(log, "--cards-of", "T=2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| In per card | Out per card |", result.stdout)
        self.assertIn("| T | - | 5 | 1 | 3 | 1 |", result.stdout)
        self.assertIn("| Total | 0 | 5 | 1 | - | - |", result.stdout)

        self.assertEqual(self.run_tool(log, "--cards", "0").returncode, 2)
        self.assertEqual(
            self.run_tool(log, "--cards-of", "NOPE=3").returncode, 2
        )

    # -- acceptance 7: formats and labels ---------------------------------

    def test_7_formats_and_labels(self):
        bad = self.write("T.md", "# T\n\ncost: in=1k out=2\n")
        result = self.run_tool(bad)
        self.assertEqual(result.returncode, 2)
        self.assertIn(f"{bad}:3:", result.stderr)

        one = self.write("d1/T.md", "# T\n\ncost: in=1 out=1\n")
        two = self.write("d2/T.md", "# T\n\ncost: in=2 out=2\n")
        result = self.run_tool(one, two)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| d1/T | - | 1 | 1 |", result.stdout)
        self.assertIn("| d2/T | - | 2 | 2 |", result.stdout)

        third = self.write("d3/logs/T.md", "# T\n\ncost: in=1 out=1\n")
        fourth = self.write("d4/logs/T.md", "# T\n\ncost: in=2 out=2\n")
        fifth = self.write("d5/logs/T.md", "# T\n\ncost: in=3 out=3\n")
        result = self.run_tool(third, fourth, fifth)
        self.assertEqual(result.returncode, 2)

    # -- acceptance 8: deterministic, read-only, real figures -------------

    def test_8_deterministic_read_only_and_real(self):
        first = self.write("A.md", "# A\n\ncost: in=10 out=1\n")
        second = self.write("B.md", "# B\n\ncost: in=20 out=2\n")
        before = self.snapshot()
        one = self.run_tool(first, second)
        two = self.run_tool(first, second)
        self.assertEqual(one.returncode, 0, one.stderr)
        self.assertEqual(one.stdout, two.stdout)
        self.assertEqual(before, self.snapshot())

        real = self.run_tool(
            str(LOGS / "E12-Z.md"),
            str(LOGS / "T133.md"),
            str(LOGS / "T074b.md"),
        )
        self.assertEqual(real.returncode, 0, real.stderr)
        self.assertIn("| E12-Z | - | 58000 | 7000 |", real.stdout)
        self.assertIn("| T133 | 7 | 294000 | 84500 |", real.stdout)
        self.assertIn("| T074b | 2 | 750000 | 68000 |", real.stdout)
        self.assertIn("| Total | 9 | 1102000 | 159500 |", real.stdout)

    # -- review additions (WF4-R1) ----------------------------------------

    def test_9_review_edge_cases(self):
        # A very long path is exit 2, not a traceback.
        result = self.run_tool(str(self.root / ("a" * 5000)))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

        # Non-ASCII digits are not an integer: exit 2, never a guessed figure.
        arabic = self.write("A.md", "# A\n\ncost: in=\u0661\u0662 out=3\n")
        result = self.run_tool(arabic)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        log = self.write("T.md", "# T\n\ncost: in=5 out=1\n")
        for bad in ("T=\u00b2", "T=\u0663", "T=0", "T=", "=3", "T"):
            result = self.run_tool(log, "--cards-of", bad)
            self.assertEqual(result.returncode, 2, bad)
            self.assertNotIn("Traceback", result.stderr, bad)

        # Lane ids come from log text: no pipe and no control character reaches
        # the table.
        lanes = self.write("L.md", ("# L\n\n## Lane a|b\x1b[31m\n\n"
                                    "lane-cost: in=1 out=1\n\ncost: in=1 out=1\n"))
        result = self.run_tool(lanes, "--lanes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("\x1b", result.stdout)
        self.assertIn("| L/a b [31m | | 1 | 1 |", result.stdout)

        # Empty log and a CRLF log; two cost lines win over a bad value.
        empty = self.write("E.md", "")
        result = self.run_tool(empty, "--allow-missing")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| E | - | n/a | n/a |", result.stdout)
        crlf = self.root / "C.md"
        crlf.write_bytes(b"# C\r\ncost: in=1 out=2 (estimate)\r\n")
        result = self.run_tool(str(crlf))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| C | - | 1 | 2 |", result.stdout)
        raw = self.root / "R.md"
        raw.write_bytes(b"# R\xff\ncost: in=1 out=2\n")
        result = self.run_tool(str(raw))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

        # The same file named twice shares a label even with the folder.
        self.assertEqual(self.run_tool(log, log).returncode, 2)


if __name__ == "__main__":
    unittest.main()

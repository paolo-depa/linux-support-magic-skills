#!/usr/bin/env python3
"""Test tools/validate.py against the six cards and the five seeded defects.

`dev/card-spec.md` lists five defects, each of which must fail validation:
a token count over 700, a pipe inside a table cell, `verified: man` while a
row is `unverified`, a Related link to a missing card, and a `topic` that does
not match the folder.

The test copies `tools/*.py` and `deck/cards/` into a temporary repository,
mutates one card per case and runs the validator there. Standard library only.

Usage: tools/test_validate.py [-v]
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
TOOL_FILES = ["validate.py", "_lib.py", "build.py"]


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="validate-")
        self.root = Path(self.tmp.name)
        (self.root / "tools").mkdir()
        for name in TOOL_FILES:
            shutil.copyfile(TOOLS / name, self.root / "tools" / name)
        shutil.copytree(ROOT / "deck" / "cards", self.root / "deck" / "cards")

    def tearDown(self):
        self.tmp.cleanup()

    def mutate(self, rel, old, new):
        path = self.root / "deck" / "cards" / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"fixture drift: {old!r} not in {rel}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def run_validator(self):
        return subprocess.run(
            [sys.executable, "tools/validate.py", "--cards-dir", "deck/cards"],
            cwd=self.root, capture_output=True, text=True)

    def assert_fails_with(self, needle):
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(needle, result.stdout, result.stdout + result.stderr)

    def test_six_cards_pass(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"{len(list((ROOT / 'deck' / 'cards').glob('*/*.md')))} cards", result.stdout)
        self.assertIn("0 errors", result.stdout)

    def test_defect_tokens_over_limit(self):
        filler = "- " + "padding words to push this card over the hard limit " * 12
        self.mutate("vmcore/task-struct-state-field-rename.md",
                    "\n## Commands", f"\n{filler}\n\n## Commands")
        self.assert_fails_with("exceeds the hard limit 700")

    def test_defect_pipe_inside_cell(self):
        self.mutate(
            "kernel-log/oops-address-to-source-line.md",
            "| man |\n",
            "| man | grep . |\n")
        self.assert_fails_with("a pipe inside a cell is not allowed")

    def test_defect_verified_above_lowest_tag(self):
        self.mutate("vmcore/task-struct-state-field-rename.md",
                    "verified: unverified", "verified: man")
        self.assert_fails_with("must equal the lowest tag used")

    def test_defect_related_link_missing(self):
        self.mutate("kernel-log/oops-saved-log-decode-script.md",
                    "- oops-address-to-source-line:",
                    "- oops-address-to-source-line-missing:")
        self.assert_fails_with("links to unknown card `oops-address-to-source-line-missing`")

    def test_defect_topic_not_matching_folder(self):
        self.mutate("kernel-log/kernel-taint-flags-decode.md",
                    "topic: kernel-log", "topic: vmcore")
        self.assert_fails_with("`topic` must equal the folder name")

    def test_mixed_table_with_different_commands_is_quiet(self):
        # kdump-failure-modes keeps an `all` row beside family rows whose
        # commands differ; that is allowed (ADR 0008).
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("repeats the command of an `all` row", result.stdout)

    def test_family_row_repeating_all_command_warns(self):
        # The family row drops the backticks on purpose: the comparison trims
        # spaces and backticks, so it still matches the `all` row above it.
        self.mutate("vmcore/kdump-failure-modes.md",
                    "| sles | `systemctl status kdump` | unverified |",
                    "| sles | cat /proc/cmdline | unverified |")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "WARN  deck/cards/vmcore/kdump-failure-modes.md: "
            "family row repeats the command of an `all` row",
            result.stdout)

    def test_artifact_log_accepted(self):
        self.mutate("vmcore/kdump-failure-modes.md",
                    "artifacts: [vmcore]", "artifacts: [log]")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_defect_unknown_artifact(self):
        self.mutate("vmcore/kdump-failure-modes.md",
                    "artifacts: [vmcore]", "artifacts: [journal]")
        self.assert_fails_with("`artifacts` must be a non-empty subset of")


if __name__ == "__main__":
    unittest.main()

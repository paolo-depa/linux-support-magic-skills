#!/usr/bin/env python3
"""Tests for tools/check-man flag matching on rows that name a subcommand."""

import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("check_man", str(HERE / "check-man"))
spec = importlib.util.spec_from_loader(loader.name, loader)
man = importlib.util.module_from_spec(spec)
loader.exec_module(man)

# Synthetic text in the shape of a tool's global options.
GLOBAL_HELP = """usage: zypper [--global-opts] <command> [--command-opts]

Global options:
    --table-style, -s        apply a table style
    --version                print the version
"""

# Synthetic text in the shape of the `search` subcommand's own options.
SEARCH_HELP = """usage: zypper search [options] [search-string]

Options:
    -s, --match-substrings   search for a match in name
    -n, --name               search for a match in the package name
"""


class ManCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        man.CACHE_ROOT = Path(self.tmp.name)
        self.image = man.Image("synthetic:1", "sles", False, "synthetic tree")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        directory = man.cache_dir(self.image.name)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / name).write_text(text, encoding="utf-8")

    def check(self, command):
        unit = man.parse_unit(command)
        self.assertIsNotNone(unit, command)
        return unit, man.check_unit(self.image, unit)

    def test_flag_in_global_help_only_is_not_confirmed(self):
        # -s is listed under the global options, but it belongs to `search`.
        self.write("zypper.help", GLOBAL_HELP)
        unit, check = self.check("zypper search -s kernel-default-debuginfo")
        self.assertEqual(unit.subcommands, ["search"], check)
        self.assertNotEqual(check["result"], "confirmed", check)
        self.assertEqual(check["result"], "not-checkable", check)
        self.assertIn("no cached help for zypper search", check["reason"])
        # Nothing confirmed means the row keeps its unverified tag.
        row = man.Row("card", 1, "sles", "", "unverified")
        self.assertEqual(man.proposed_tag(row, check["result"]), "unverified")

    def test_flag_in_subcommand_help_is_confirmed(self):
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.search.help", SEARCH_HELP)
        _, check = self.check("zypper search -s kernel-default-debuginfo")
        self.assertEqual(check["result"], "confirmed", check)
        self.assertEqual(check["docs"], "help-only", check)

    def test_flag_absent_from_subcommand_help_is_flag_missing(self):
        # The global -s must not rescue a flag the subcommand does not document.
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.search.help",
                   "usage: zypper search [options]\n\nOptions:\n    -n, --name   by name\n")
        _, check = self.check("zypper search -s kernel-default-debuginfo")
        self.assertEqual(check["result"], "flag-missing", check)
        self.assertEqual(check["missing"], ["-s"], check)

    def test_row_without_subcommand_uses_tool_help(self):
        self.write("rpm.help",
                   "usage: rpm -q [--info] PACKAGE\n\n    -q, --query   query packages\n"
                   "    -i, --info    print package information\n")
        unit, check = self.check("rpm -q kernel-debuginfo-6.4.0")
        self.assertEqual(unit.subcommands, [], check)
        self.assertEqual(check["result"], "confirmed", check)

    def test_row_without_subcommand_still_reports_a_missing_flag(self):
        self.write("rpm.help", "usage: rpm -q PACKAGE\n\n    -q, --query   query packages\n")
        _, check = self.check("rpm --build-id kernel-debuginfo-6.4.0")
        self.assertEqual(check["result"], "flag-missing", check)
        self.assertEqual(check["missing"], ["--build-id"], check)


if __name__ == "__main__":
    unittest.main()

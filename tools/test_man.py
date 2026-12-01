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

# Synthetic text in the shape of journalctl's options. It has no `-1` option:
# the -1 in `journalctl -b -1` is an argument that selects an earlier boot.
JOURNALCTL_HELP = """usage: journalctl [options] [MATCHES...]

Options:
    -b, --boot[=ID]          show messages from a specific boot
    -p, --priority=RANGE     show messages within a priority range
    --no-pager               do not pipe output into a pager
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

    def test_negative_number_is_an_argument_not_a_flag(self):
        # The -1 selects an earlier boot; it is not a flag and must not be
        # checked against the help text.
        unit = man.parse_unit("journalctl -b -1 -p err --no-pager")
        self.assertIsNotNone(unit)
        self.assertEqual(unit.flags, ["-b", "-p", "--no-pager"], unit)
        self.assertNotIn("-1", unit.flags, unit)
        # A bare -2 is the same kind of argument.
        self.assertEqual(man.parse_unit("journalctl -b -2").flags, ["-b"])

    def test_negative_number_argument_does_not_break_confirmation(self):
        # With -1 no longer read as a flag, the rest of the row is confirmed.
        self.write("journalctl.help", JOURNALCTL_HELP)
        _, check = self.check("journalctl -b -1 -p err --no-pager")
        self.assertEqual(check["result"], "confirmed", check)
        self.assertEqual(check["missing"], [], check)

    def test_equals_form_keeps_the_flag_name(self):
        # `--boot=-1` keeps the flag name `--boot`; only the value is negative.
        unit = man.parse_unit("journalctl --boot=-1 --no-pager")
        self.assertEqual(unit.flags, ["--boot", "--no-pager"], unit)


if __name__ == "__main__":
    unittest.main()

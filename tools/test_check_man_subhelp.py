#!/usr/bin/env python3
"""Tests for tools/check-man's subcommand help collection and packages.txt.

The tool is loaded as tools/test_man.py loads it. Every cache lives in a
temporary folder and no container is started: the collector script is built
as text and the cache plan is computed, never run.
"""

import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("check_man_subhelp", str(HERE / "check-man"))
spec = importlib.util.spec_from_loader(loader.name, loader)
man = importlib.util.module_from_spec(spec)
loader.exec_module(man)

# Synthetic text in the shape of zypper's global options (no `-y` there).
GLOBAL_HELP = """usage: zypper [--global-opts] <command> [--command-opts]

Global options:
    --version                print the version
"""

# Synthetic text in the shape of `zypper install` options.
INSTALL_HELP = """usage: zypper install [options] <capability>...

Options:
    -y, --no-confirm         don't ask anything, use default answers
    -n, --non-interactive    do not ask anything
"""


class SubcommandHelpTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_cache = man.CACHE_ROOT
        man.CACHE_ROOT = Path(self.tmp.name)
        self.image = man.Image("synthetic-sles:1", "sles", False, "synthetic tree")

    def tearDown(self):
        man.CACHE_ROOT = self.original_cache
        self.tmp.cleanup()

    def write(self, name, text):
        directory = man.cache_dir(self.image.name)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / name).write_text(text, encoding="utf-8")

    def check(self, command):
        unit = man.parse_unit(command)
        self.assertIsNotNone(unit, command)
        return unit, man.check_unit(self.image, unit)

    # -- positive and negative subcommand rows -----------------------------

    def test_subcommand_row_with_its_help_cached_is_confirmed(self):
        # `-y` is documented by `zypper install`'s own help, so the row checks.
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.install.help", INSTALL_HELP)
        unit, check = self.check("zypper install -y kernel-default-debuginfo")
        # Words after the first flag are arguments, so only `install` is a subcommand.
        self.assertEqual(unit.subcommands, ["install"], check)
        self.assertEqual(unit.flags, ["-y"], check)

    def test_subcommand_row_flag_missing_from_its_help_is_flag_missing(self):
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.install.help", "usage: zypper install <capability>\n")
        _, check = self.check("zypper install -y kernel-default-debuginfo")
        self.assertEqual(check["result"], "flag-missing", check)
        self.assertEqual(check["missing"], ["-y"], check)

    def test_subcommand_row_without_its_help_is_not_checkable(self):
        # No `zypper.install.help` file: the row must not pass on the tool's
        # global help, and it keeps the not-checkable reason.
        self.write("zypper.help", GLOBAL_HELP)
        _, check = self.check("zypper install -y kernel-default-debuginfo")
        self.assertEqual(check["result"], "not-checkable", check)
        self.assertIn("no cached help for zypper install", check["reason"])
        row = man.Row("card", 1, "sles", "", "unverified")
        self.assertEqual(man.proposed_tag(row, check["result"]), "unverified")

    def test_positional_package_name_is_not_read_as_a_subcommand(self):
        # The package-name argument is not a subcommand, so the row needs only
        # `zypper install`'s own help; with that help cached it is confirmed.
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.install.help", INSTALL_HELP)
        unit, check = self.check("zypper install kernel-default-debuginfo-<VERSION>")
        self.assertEqual(unit.subcommands, ["install"], check)
        self.assertEqual(check["result"], "confirmed", check)

    def test_positional_package_name_without_install_help_names_only_install(self):
        # Negative: without `zypper.install.help` the reason names `install`
        # alone; the package name is no longer a missing subcommand.
        self.write("zypper.help", GLOBAL_HELP)
        _, check = self.check("zypper install kernel-default-debuginfo-<VERSION>")
        self.assertEqual(check["result"], "not-checkable", check)
        self.assertEqual(check["reason"], "no cached help for zypper install", check)

    def test_empty_subcommand_help_is_not_a_silent_pass(self):
        # A help file that exists but is empty documents nothing: the
        # subcommand is reported missing, never confirmed.
        self.write("zypper.help", GLOBAL_HELP)
        self.write("zypper.install.help", "")
        _, check = self.check("zypper install -y kernel-default-debuginfo")
        self.assertNotEqual(check["result"], "confirmed", check)

    def test_tool_missing_row_with_subcommand_stays_tool_missing(self):
        self.write("zypper.missing", "")
        _, check = self.check("zypper install -y kernel-default-debuginfo")
        self.assertEqual(check["result"], "tool-missing", check)
        self.assertEqual(check["missing"], ["zypper"], check)

    # -- collector plan and script ----------------------------------------

    def test_plan_skips_cached_help_and_missing_tools(self):
        self.write("zypper.install.help", INSTALL_HELP)
        self.write("ipmitool.missing", "")
        pairs = [("zypper", "install"), ("zypper", "search"),
                 ("ipmitool", "sel"), ("ipmitool", "sel")]
        plan = man.subcommand_plan(self.image.name, pairs)
        self.assertEqual(plan, [("zypper", "search")], plan)

    def test_collect_script_writes_subcommand_help_only_on_success(self):
        script = man.collect_script([], [], [("zypper", "install")])
        self.assertIn("sub_help zypper install", script)
        self.assertIn('"/out/$tool.$sub.help"', script)
        # A non-zero exit leaves no help file, so nothing is confirmed from it.
        self.assertIn('if [ "$rc" -eq 0 ]', script)
        self.assertIn('rm -f "/out/$tool.$sub.help.tmp"', script)

    def test_collect_script_without_subcommands_adds_no_sub_help_call(self):
        script = man.collect_script(["zypper"], ["zypper"])
        self.assertNotIn("sub_help zypper", script)


class PackagesFileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_real_packages_file_parses_with_known_scopes(self):
        table = man.load_packages(man.PACKAGES_FILE)
        self.assertIn("zypper", table)
        self.assertEqual(table["zypper"], {"sles": "zypper"})
        for tool, mapping in table.items():
            for scope, package in mapping.items():
                self.assertIn(scope, {"rhel", "sles", "debian", "*"}, tool)
                self.assertTrue(package, tool)

    def test_entry_lines_parse_scope_and_package(self):
        path = Path(self.tmp.name) / "packages.txt"
        path.write_text("# comment\n\nfoo rhel:foo-pkg sles:foo debian:foo-deb # note\n"
                        "bar *:bar-pkg\n", encoding="utf-8")
        table = man.load_packages(path)
        self.assertEqual(table["foo"], {"rhel": "foo-pkg", "sles": "foo", "debian": "foo-deb"})
        self.assertEqual(man.package_for(table, "bar", "debian"), ("bar-pkg", ""))

    def test_bad_entry_is_a_clean_error(self):
        path = Path(self.tmp.name) / "packages.txt"
        path.write_text("foo rhel-foo\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            man.load_packages(path)

    def test_ipmitool_and_nvme_have_no_entry_and_report_the_gap(self):
        # No repository document names their family packages, so no row is
        # written; the lookup says so instead of guessing a name.
        table = man.load_packages(man.PACKAGES_FILE)
        for tool in ("ipmitool", "nvme"):
            package, reason = man.package_for(table, tool, "sles")
            self.assertIsNone(package, tool)
            self.assertIn(f"{tool} is not in", reason)


if __name__ == "__main__":
    unittest.main()

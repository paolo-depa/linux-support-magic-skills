#!/usr/bin/env python3
"""Tests for tools/check-man's default report folder and --out handling.

The tool is loaded as tools/test_man.py loads it, so no subprocess is needed
for the parser and the report run. Every temporary folder lives under
/tmp/opencode and is removed in tearDown.
"""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
loader = importlib.machinery.SourceFileLoader("check_man_out", str(HERE / "check-man"))
spec = importlib.util.spec_from_loader(loader.name, loader)
man = importlib.util.module_from_spec(spec)
loader.exec_module(man)

TODAY = man.datetime.date.today().isoformat()
TRACKED = [ROOT / "dev" / "logs" / "man-check-2026-11-30.json",
           ROOT / "dev" / "logs" / "man-check-2026-11-30.md"]

CARD = """---
id: synthetic-check-man
topic: synthetic
verified: unverified
---
# Synthetic

## Commands
| Family | Command | Tag |
| - | - | - |
| all | examplecmd --flag | unverified |
"""


def make_tmpdir():
    if not Path("/tmp/opencode").is_dir():
        raise unittest.SkipTest("/tmp/opencode is missing")
    return Path(tempfile.mkdtemp(dir="/tmp/opencode"))


class CheckManOutTest(unittest.TestCase):
    def setUp(self):
        self.original_default = man.DEFAULT_OUT
        self.original_cache = man.CACHE_ROOT
        self.tmp = make_tmpdir()
        man.DEFAULT_OUT = self.tmp / f"man-check-{TODAY}"
        man.CACHE_ROOT = self.tmp / "cache"
        self.cards = self.tmp / "cards"
        folder = self.cards / "synthetic"
        folder.mkdir(parents=True)
        (folder / "synthetic-check-man.md").write_text(CARD, encoding="utf-8")

    def tearDown(self):
        man.DEFAULT_OUT = self.original_default
        man.CACHE_ROOT = self.original_cache
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_tool(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = man.main([str(arg) for arg in args])
        return code, stdout.getvalue(), stderr.getvalue()

    def offline(self, *args):
        return self.run_tool("--offline", "--cards-dir", self.cards, *args)

    def help_text(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as caught:
                man.main(["--help"])
        self.assertEqual(caught.exception.code, 0)
        return stdout.getvalue()

    # -- acceptance 1 -----------------------------------------------------

    def test_default_out_is_under_tmp_opencode(self):
        path = self.original_default
        self.assertEqual(path.parent, Path("/tmp/opencode/man-check"))
        self.assertTrue(path.name.startswith("man-check-"), path.name)
        self.assertTrue(path.name.endswith(TODAY), path.name)

    # -- acceptance 2 -----------------------------------------------------

    def test_help_builds_and_shows_the_new_default(self):
        text = self.help_text()
        self.assertIn(str(man.DEFAULT_OUT), text)

    # -- acceptance 3 -----------------------------------------------------

    def test_default_writes_there_and_not_under_dev_logs(self):
        logs = ROOT / "dev" / "logs"
        before = sorted(path.name for path in logs.iterdir())
        code, out, err = self.offline()
        self.assertEqual(code, 0, out + err)
        prefix = man.DEFAULT_OUT
        self.assertTrue(Path(f"{prefix}.json").is_file())
        self.assertTrue(Path(f"{prefix}.md").is_file())
        after = sorted(path.name for path in logs.iterdir())
        self.assertEqual(before, after)

    # -- acceptance 4 -----------------------------------------------------

    def test_explicit_out_and_dev_logs_warning(self):
        explicit = self.tmp / "x" / "rep"
        code, out, err = self.offline("--out", explicit)
        self.assertEqual(code, 0, out + err)
        self.assertTrue((self.tmp / "x" / "rep.json").is_file())
        self.assertTrue((self.tmp / "x" / "rep.md").is_file())

        repo_prefix = ROOT / "dev" / "logs" / f"_test_check_man_{os.getpid()}_rep"
        try:
            code, out, err = self.offline("--out", repo_prefix)
            self.assertEqual(code, 0, out + err)
            self.assertIn("check-man: report goes under dev/logs/; it is "
                          "untracked unless you commit it", err)
            self.assertTrue(Path(f"{repo_prefix}.json").is_file())
            self.assertTrue(Path(f"{repo_prefix}.md").is_file())
        finally:
            for suffix in (".json", ".md"):
                path = Path(f"{repo_prefix}{suffix}")
                if path.exists():
                    path.unlink()

    # -- acceptance 5 -----------------------------------------------------

    def test_old_default_text_is_gone(self):
        self.assertNotIn("dev/logs/man-check", man.__doc__ or "")
        self.assertNotIn("dev/logs/man-check", self.help_text())

    # -- acceptance 6 -----------------------------------------------------

    def test_tracked_reports_are_byte_identical(self):
        def digest(path):
            return hashlib.sha256(path.read_bytes()).hexdigest()

        before = [digest(path) for path in TRACKED]
        code, out, err = self.offline()
        self.assertEqual(code, 0, out + err)
        after = [digest(path) for path in TRACKED]
        self.assertEqual(before, after)

    # -- ADR 0015: `--apply` recomputes `verified` per subject tool ------

    def test_apply_recomputes_verified_per_subject_tool(self):
        card = self.cards / "synthetic" / "synthetic-check-man.md"
        card.write_text(
            "---\n"
            "id: synthetic-check-man\n"
            "topic: synthetic\n"
            "tools: [rpm]\n"
            "tool: rpm\n"
            "verified: unverified\n"
            "---\n"
            "# Synthetic\n\n"
            "## Commands\n"
            "| Family | Command | Tag |\n"
            "| - | - | - |\n"
            "| all | `rpm -qa` | man |\n"
            "| all | `cat /etc/os-release` | unverified |\n",
            encoding="utf-8")
        cards = man.lib.load_cards(self.cards)
        changed = man.write_cards(cards, {"records": []})
        self.assertEqual(changed, [])
        self.assertEqual(man.lib.load_card(card).fm["verified"], "man")


class TopicFilterTest(unittest.TestCase):
    """`--topic` scopes a whole run (report and --apply) to one topic."""

    def setUp(self):
        self.original_default = man.DEFAULT_OUT
        self.original_cache = man.CACHE_ROOT
        self.tmp = make_tmpdir()
        man.CACHE_ROOT = self.tmp / "cache"
        self.out = self.tmp / "report"
        self.cards = self.tmp / "cards"
        self.add_card("alpha", "alpha-card", "alphacmd --flag")
        self.add_card("beta", "beta-card", "betacmd --other")

    def tearDown(self):
        man.DEFAULT_OUT = self.original_default
        man.CACHE_ROOT = self.original_cache
        shutil.rmtree(self.tmp, ignore_errors=True)

    def add_card(self, topic, card_id, command):
        folder = self.cards / topic
        folder.mkdir(parents=True, exist_ok=True)
        text = (f"---\nid: {card_id}\ntopic: {topic}\nverified: unverified\n"
                f"---\n# {topic}\n\n## Commands\n"
                f"| Family | Command | Tag |\n| - | - | - |\n"
                f"| all | {command} | unverified |\n")
        (folder / f"{card_id}.md").write_text(text, encoding="utf-8")

    def run_tool(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = man.main([str(arg) for arg in args])
        return code, stdout.getvalue(), stderr.getvalue()

    def offline(self, *args):
        return self.run_tool("--offline", "--cards-dir", self.cards,
                             "--out", self.out, *args)

    def report_cards(self):
        report = json.loads(Path(f"{self.out}.json").read_text(encoding="utf-8"))
        return {record["card"] for record in report["records"]}

    def test_topic_limits_the_report_to_one_topic(self):
        code, out, err = self.offline("--topic", "alpha")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.report_cards(), {"alpha-card"})

    def test_no_topic_covers_every_topic(self):
        code, out, err = self.offline()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.report_cards(), {"alpha-card", "beta-card"})

    def test_unknown_topic_is_a_clean_error(self):
        code, out, err = self.offline("--topic", "nosuchtopic")
        self.assertEqual(code, 2, out + err)
        self.assertIn("no cards with topic 'nosuchtopic'", err)
        self.assertNotIn("Traceback", err)
        self.assertFalse(Path(f"{self.out}.json").exists())


class DemotePathOrScriptTest(unittest.TestCase):
    """A confirmed row that names a path or a gdb -ex/-iex stays unverified."""

    def tag(self, command, existing="unverified", result="confirmed"):
        row = man.Row("synthetic-check-man", 1, "all", command, existing)
        return man.proposed_tag(row, result)

    def test_confirmed_row_with_path_token_is_unverified(self):
        self.assertEqual(self.tag("crash /var/crash/vmcore vmlinux"), "unverified")

    def test_confirmed_row_with_placeholder_path_is_unverified(self):
        # A literal path below a placeholder counts as a path (N6-RV follow-up).
        self.assertEqual(
            self.tag('grep -n "X86_PF_" <KERNEL_SRC>/arch/x86/include/asm/trap_pf.h'),
            "unverified")

    def test_placeholder_without_slash_is_not_a_path(self):
        # A bare placeholder names no path, so the row can stay man.
        self.assertEqual(self.tag("somecmd --root <PLACEHOLDER>"), "man")

    def test_confirmed_row_with_gdb_ex_is_unverified(self):
        self.assertEqual(
            self.tag('gdb -c /var/crash/core -ex "bt" -ex "info registers"'),
            "unverified")

    def test_confirmed_row_with_gdb_iex_is_unverified(self):
        self.assertEqual(self.tag("gdb vmlinux -iex 'set pagination off'"),
                         "unverified")

    def test_confirmed_plain_tool_and_flags_is_man(self):
        self.assertEqual(self.tag("journalctl -b -1 -p err --no-pager"), "man")

    def test_lab_row_stays_lab(self):
        self.assertEqual(self.tag("gdb -c /var/crash/core", existing="lab"), "lab")

    def test_long_option_containing_ex_is_not_a_script_option(self):
        # Only the exact -ex/-iex option counts, never a longer option.
        self.assertEqual(self.tag("rgrep --exclude-dir old"), "man")

    def test_unconfirmed_row_keeps_unverified(self):
        self.assertEqual(self.tag("journalctl -b", result="flag-missing"),
                         "unverified")


if __name__ == "__main__":
    unittest.main()

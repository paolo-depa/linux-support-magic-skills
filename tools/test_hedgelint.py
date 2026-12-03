#!/usr/bin/env python3
"""Tests for tools/hedgelint against synthetic cards and audit files.

Every case builds its own cards under a temporary directory; the --out cases
create their folder with tempfile.mkdtemp(dir="/tmp/opencode") and remove only
that folder. Nothing here reads the real deck or audit except through the
synthetic files it writes.

Usage: tools/test_hedgelint.py [-v]
"""

import importlib.machinery
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "hedgelint"
OUT_ROOT = Path("/tmp/opencode")


def load_tool():
    loader = importlib.machinery.SourceFileLoader("hedgelint", str(TOOL))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


MOD = load_tool()


class HedgeLintTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hedgelint-")
        self.root = Path(self.tmp.name)
        self.cards = self.root / "cards"
        self.cards.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def card(self, cid, summary, details, pitfalls=None):
        text = (
            "---\n"
            "id: %s\n"
            "title: %s\n"
            "topic: vmcore\n"
            "---\n"
            "\n"
            "# %s\n"
            "\n"
            "## Summary\n"
            "%s\n"
            "\n"
            "## Details\n"
            "%s\n"
            % (cid, cid, cid, summary, details)
        )
        if pitfalls is not None:
            text += "\n## Pitfalls\n%s\n" % pitfalls
        path = self.write("cards/%s/%s.md" % (cid.split("-")[0], cid), text)
        return path

    def run_tool(self, *args, env=None):
        run_env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if env:
            run_env.update(env)
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, env=run_env)

    # -- acceptance 1: one sentence per class in each section -------------

    def test_1_classes_flagged(self):
        text = "\n".join([
            "---",
            "id: t1",
            "title: always all",
            "topic: vmcore",
            "---",
            "",
            "# always here",
            "",
            "## Summary",
            "always here.",
            "only here.",
            "any here.",
            "all here.",
            "every here.",
            "never here.",
            "",
            "## Details",
            "- default here.",
            "- since here.",
            "- from version 5 here.",
            "- v6.12 here.",
            "- 5.14 here.",
            "",
            "## Pitfalls",
            "- always here.",
            "",
        ])
        self.write("cards/t/t1.md", text)
        result = self.run_tool("t1", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = [
            "t1.md:10  Summary  FLAG  always  - always here.",
            "t1.md:11  Summary  FLAG  only  - only here.",
            "t1.md:12  Summary  FLAG  any  - any here.",
            "t1.md:13  Summary  FLAG  all  - all here.",
            "t1.md:14  Summary  FLAG  every  - every here.",
            "t1.md:15  Summary  FLAG  never  - never here.",
            "t1.md:18  Details  FLAG  default  - default here.",
            "t1.md:19  Details  FLAG  since  - since here.",
            "t1.md:20  Details  FLAG  version  - from version 5 here.",
            "t1.md:21  Details  FLAG  version  - v6.12 here.",
            "t1.md:22  Details  FLAG  version  - 5.14 here.",
            "t1.md:25  Pitfalls  FLAG  always  - always here.",
        ]
        for line in expected:
            self.assertIn(line, result.stdout)
        self.assertIn("1 cards, 12 sentences read, 12 flagged "
                      "(0 hedged, 12 unhedged)", result.stdout)

    # -- acceptance 2: out of scope text and code spans -------------------

    def test_2_out_of_scope(self):
        text = (
            "---\n"
            "id: t2\n"
            "title: always all\n"
            "---\n"
            "\n"
            "# all here\n"
            "\n"
            "## Summary\n"
            "- Use `--all` and `default` here.\n"
            "- A version `v6.12` here.\n"
            "\n"
            "## Details\n"
            "- plain words here.\n"
            "\n"
            "```\n"
            "always never here\n"
            "```\n"
            "\n"
            "## Commands\n"
            "\n"
            "| Family | Command | Verified |\n"
            "| - | - | - |\n"
            "| all | `x --all` | unverified |\n"
            "\n"
            "## Related\n"
            "- t1: always\n"
        )
        self.write("cards/t/t2.md", text)
        result = self.run_tool("t2", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 flagged", result.stdout)
        self.assertIn("t2.md:", result.stdout)
        self.assertIn("version", result.stdout)
        self.assertNotIn("always", result.stdout)
        self.assertNotIn("default", result.stdout)
        self.assertNotIn("--all", result.stdout)

    # -- acceptance 3: hedges ---------------------------------------------

    def test_3_hedges(self):
        summary = "\n".join([
            "- A processor failed line is always written at notice level, by default.",
            "- always here on one host.",
            "- only here, not checked.",
            "- always here. Not checked there.",
        ])
        self.card("t3", summary, "- text.")
        result = self.run_tool("t3", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Summary  FLAG  always, default  - "
                      "A processor failed", result.stdout)
        self.assertIn("Summary  HEDGED  always  - always here on one host.",
                      result.stdout)
        self.assertIn("Summary  HEDGED  only  - only here, not checked.",
                      result.stdout)
        self.assertIn("Summary  FLAG  always  - always here.", result.stdout)
        self.assertIn("4 flagged (2 hedged, 2 unhedged)", result.stdout)

    # -- acceptance 4: sentence splitting ---------------------------------

    def test_4_sentence_splitting(self):
        self.assertEqual(
            MOD.split_sentences("A value of 3.5 is fine. Next one."),
            ["A value of 3.5 is fine.", "Next one."])
        self.assertEqual(
            MOD.split_sentences("The file corosync.conf is here. Next one."),
            ["The file corosync.conf is here.", "Next one."])
        self.assertEqual(
            MOD.split_sentences("Use e.g. this value. Next one."),
            ["Use e.g. this value.", "Next one."])
        self.assertEqual(
            MOD.split_sentences("This vs. that value. Next one."),
            ["This vs. that value.", "Next one."])
        self.assertEqual(
            MOD.split_sentences("... always. Next sentence only."),
            ["... always.", "Next sentence only."])
        self.assertEqual(
            MOD.split_sentences("- if A -> B happens. Next."),
            ["if A -> B happens.", "Next."])

    # -- acceptance 5: version heuristic ----------------------------------

    def test_5_version_heuristic(self):
        for text in ("3000 ms", "1.2 times", "10.0.0.1",
                     "corosync.conf.5", "rhel9"):
            self.assertFalse(MOD.has_bare_version(text), text)
        for text in ("5.14", "v6.12", "4.18.0"):
            self.assertTrue(MOD.has_bare_version(text), text)

    # -- acceptance 6: exit codes and --out -------------------------------

    def test_6_exit_codes(self):
        self.card("t6", "always here.", "- text.")
        ok = self.run_tool("t6", "--cards-dir", str(self.cards))
        self.assertEqual(ok.returncode, 0)
        self.assertIn("NOTE:", ok.stdout)

        missing = self.run_tool("no-such-card", "--cards-dir", str(self.cards))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("no card file", missing.stderr)

        self.write("cards/t/nofm.md",
                   "# t\n\n## Summary\nalways here.\n\n## Details\n- text.\n")
        nofm = self.run_tool("nofm", "--cards-dir", str(self.cards))
        self.assertEqual(nofm.returncode, 2)
        self.assertIn("no front matter", nofm.stderr)

        outside = self.run_tool("t6", "--cards-dir", str(self.cards),
                                "--out", "/home/x/r.txt")
        self.assertEqual(outside.returncode, 2)
        self.assertIn("/tmp/opencode", outside.stderr)

        if not OUT_ROOT.is_dir():
            self.skipTest("/tmp/opencode does not exist")
        outdir = Path(tempfile.mkdtemp(dir=str(OUT_ROOT)))
        try:
            out = outdir / "r.txt"
            written = self.run_tool("t6", "--cards-dir", str(self.cards),
                                    "--out", str(out))
            self.assertEqual(written.returncode, 0, written.stderr)
            self.assertEqual(written.stdout.encode("utf-8"), out.read_bytes())
        finally:
            shutil.rmtree(outdir)

    # -- acceptance 7: calibration on a synthetic audit -------------------

    def test_7_calibration(self):
        self.card("c1", "The token timeout is always the same value now.",
                  "- text.")
        self.card("c2", "Default settings appear in this example.", "- text.")
        audit = self.write("audit.md", "\n".join([
            "# Audit",
            "",
            "## T074 synthetic block",
            "",
            "### Lane A",
            "",
            "## c1",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| the token timeout is always the same value now "
            "| the token timeout value is recorded | src |",
            "| - related-other: why | - related-other: why fixed | src |",
            "",
            "## T074b other block",
            "",
            "## c2",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| unrelated words always present in claim "
            "| unrelated words present in claim | src |",
            "",
            "## T076-e12 skill block",
            "",
            "## some-skill",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| a skill claim with always | a skill claim | src |",
            "",
        ]))
        result = self.run_tool(
            "--calibrate", str(audit), "--blocks", "T074,T074b,T076-e12",
            "c1", "c2", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("block T074 synthetic block: card=1 related=1 other=0",
                      result.stdout)
        self.assertIn("block T074b other block: card=1 related=0 other=0",
                      result.stdout)
        self.assertIn("block T076-e12 skill block: card=0 related=0 other=1",
                      result.stdout)
        self.assertIn("old claims (class card): N=2", result.stdout)
        self.assertIn("old claims with a flagged word: K=2 (100.0%)",
                      result.stdout)
        self.assertIn("flagged sentences in the named cards: F=2",
                      result.stdout)
        self.assertIn("in an audit row: 1", result.stdout)
        self.assertIn("not in an audit row: U=1 (50.0% of flags)",
                      result.stdout)

        missing = self.run_tool(
            "--calibrate", str(audit), "--blocks", "NOPE",
            "c1", "--cards-dir", str(self.cards))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("no block named", missing.stderr)

    # -- review additions: --out guards, block selection ----------------------

    def test_out_guards(self):
        card = self.card("t9", "always here.", "- text.")
        if not OUT_ROOT.is_dir():
            self.skipTest("/tmp/opencode does not exist")
        for target in ("/tmp/opencode", "/tmp/opencode/"):
            result = self.run_tool("t9", "--cards-dir", str(self.cards),
                                   "--out", target)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        outdir = Path(tempfile.mkdtemp(dir=str(OUT_ROOT)))
        try:
            # a directory is refused, an input card is never overwritten
            result = self.run_tool("t9", "--cards-dir", str(self.cards),
                                   "--out", str(outdir))
            self.assertEqual(result.returncode, 2, result.stderr)
            before = card.read_bytes()
            copy = outdir / "t9.md"
            copy.write_bytes(before)
            result = self.run_tool(str(copy), "--out", str(copy))
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(copy.read_bytes(), before)
            # a path through a symlink that leaves /tmp/opencode is refused
            link = outdir / "link"
            link.symlink_to(self.root)
            result = self.run_tool("t9", "--cards-dir", str(self.cards),
                                   "--out", str(link / "r.txt"))
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse((self.root / "r.txt").exists())
        finally:
            shutil.rmtree(outdir)

    def test_block_name_does_not_match_a_longer_name(self):
        self.card("c1", "The token timeout is always the same value now.",
                  "- text.")
        audit = self.write("audit.md", "\n".join([
            "# Audit",
            "",
            "## T074 first",
            "",
            "## c1",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| the token timeout is always the same value now | x | src |",
            "",
            "## T074b second",
            "",
            "## c1",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| a second claim with never in it | y | src |",
            "",
        ]))
        result = self.run_tool("--calibrate", str(audit), "--blocks", "T074",
                               "c1", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("block T074 first: card=1", result.stdout)
        self.assertNotIn("T074b", result.stdout)
        self.assertIn("N=1", result.stdout)

    def test_review_gaps(self):
        # every hedge phrase, any case, makes a flagged sentence HEDGED
        for phrase in ("on one host", "on this host", "not checked", "this page",
                       "checked on", "unverified", "not proven", "not stated",
                       "in tag", "at tag", "upstream main"):
            self.assertTrue(MOD.is_hedged("always so, " + phrase.upper() + " x."),
                            phrase)
        self.assertFalse(MOD.is_hedged("always so everywhere."))
        # release ids and file names with dots are not version numbers
        for text in ("sles15.6 here", "file_1.2 here", "/usr/lib/libfoo.so.1.2",
                     "see 5.14x", "v6.12abc"):
            self.assertFalse(MOD.has_bare_version(text), text)
        # a pattern in the list that the other tests do not reach
        self.assertEqual(MOD.find_hits("Only from v5 on, always, all of it."),
                         ["all", "always", "only", "version"])
        self.assertEqual(MOD.find_hits("Cut `always` here."), [])
        # the abbreviation rule: an upper-case word after the abbreviation
        self.assertEqual(MOD.split_sentences("Use e.g. Corosync here. Next."),
                         ["Use e.g. Corosync here.", "Next."])
        self.assertEqual(MOD.split_sentences("This vs. That here. Next."),
                         ["This vs. That here.", "Next."])

    def test_calibration_overlap_and_miss_limit(self):
        self.card("c1", "The token timeout is always the same value now.",
                  "- text.")
        rows = ["| old claim number %d has no word of the list here | n | s |"
                % number for number in range(25)]
        rows.append("| Use `always` here | n | s |")
        # three shared words are not a five-word run
        rows.append("| the token timeout is x | the same value now y | s |")
        audit = self.write("audit.md", "\n".join(
            ["# Audit", "", "## T074 block", "", "## c1",
             "| Old claim | New claim | Source |", "| - | - | - |"]
            + rows + [""]))
        result = self.run_tool("--calibrate", str(audit), "--blocks", "T074",
                               "c1", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("N=27", out)
        self.assertIn("K=1 ", out)
        self.assertEqual(out.count("  c1: old claim number"), 20)
        self.assertIn("not in an audit row: U=1 ", out)
        # exactly five consecutive shared words count as "in an audit row"
        audit = self.write("audit5.md", "\n".join(
            ["# Audit", "", "## T074 block", "", "## c1",
             "| Old claim | New claim | Source |", "| - | - | - |",
             "| x the token timeout is always y | z | s |", ""]))
        result = self.run_tool("--calibrate", str(audit), "--blocks", "T074",
                               "c1", "--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not in an audit row: U=0 ", result.stdout)

    # -- acceptance 8: read-only and no git -------------------------------

    def test_8_read_only(self):
        card = self.card("t8", "always here. default there.", "- text.")
        audit = self.write("audit.md", "\n".join([
            "# Audit",
            "",
            "## T074 block",
            "",
            "## t8",
            "| Old claim | New claim | Source |",
            "| - | - | - |",
            "| always here | always here | src |",
            "",
        ]))
        before = (card.read_bytes(), audit.read_bytes())

        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        marker = self.root / "git-called"
        stub = bin_dir / "git"
        stub.write_text("#!/bin/sh\necho called > %s\n" % marker,
                        encoding="utf-8")
        stub.chmod(0o755)
        env = {"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", "")}

        first = self.run_tool("t8", "--cards-dir", str(self.cards),
                              "--calibrate", str(audit),
                              "--blocks", "T074", env=env)
        second = self.run_tool("t8", "--cards-dir", str(self.cards),
                               "--calibrate", str(audit),
                               "--blocks", "T074", env=env)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(before, (card.read_bytes(), audit.read_bytes()))
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Acceptance tests for tools/lanecheck, following section 1 of dev/workflow-v4.md.

Every case builds its own temporary repository tree.  No test runs git, no test
touches the real deck, and every subprocess sets PYTHONDONTWRITEBYTECODE=1.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_lanecheck.py [-v]
"""

import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "lanecheck"

VALID_LOG = "# Lane log\n\nResult: done.\n\nSTATUS: DONE\ncost: in=10 out=5 (estimate)\n"

STUB = '''#!/usr/bin/env python3
import os
import sys
import time

mode = os.environ.get("STUB_MODE", "ok")
marker = os.environ.get("STUB_MARKER")
if marker:
    with open(marker, "a", encoding="utf-8") as handle:
        handle.write("ran\\n")
if mode == "sleep":
    time.sleep(30)
if mode == "bad":
    print("FILE:1  C1  missing  man:demo  a claim")
    print("--- claimcheck: 2 rows: ok 1, missing 1, no-page 0, no-quote 0; long 0")
    sys.exit(1)
if mode == "binary":
    sys.stdout.buffer.write(b"\\xff\\xfe junk\\n--- claimcheck: 1 rows \\xff\\n")
    sys.exit(1)
if mode == "usage":
    print("claimcheck: bad table at line 3", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
'''

GIT_STUB = '''#!/bin/sh
touch "$GIT_MARKER"
exit 0
'''


def card_text(tokens, card_id="card"):
    """A file whose _lib.tokens value is exactly `tokens` (characters / 3.5)."""
    target = int(tokens * 3.5)
    head = f"# Card {card_id}\n\n"
    return head + "x" * (target - len(head))


def related_card(card_id, topic, related, details="One fact.", updated="2026-12-03",
                 extra_section=""):
    lines = [
        "---",
        f"id: {card_id}",
        "title: A temporary card",
        f"topic: {topic}",
        "type: concept",
        "families: [all]",
        "releases: [all]",
        "arch: [x86_64]",
        "tools: []",
        "artifacts: [log]",
        "symptoms: [a symptom]",
        "verified: none",
        "risk: read-only",
        f"updated: {updated}",
        "---",
        "",
        "# A temporary card",
        "",
        "## Summary",
        "A summary sentence.",
        "",
        "## Details",
        details,
        "",
    ]
    if extra_section:
        lines.extend(extra_section.rstrip("\n").split("\n"))
        lines.append("")
    lines.append("## Related")
    lines.extend(related)
    return "\n".join(lines) + "\n"


class LaneCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="lanecheck-")
        self.root = Path(self.tmp.name)
        self.stub = self.write("stub-claimcheck.py", STUB)
        self.stub.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text, newline=None):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if newline is not None:
            path.write_bytes(text.encode("utf-8").replace(b"\n", newline))
        else:
            path.write_text(text, encoding="utf-8")
        return path

    def write_bytes(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_tool(self, *args, extra_env=None):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if extra_env:
            env.update(extra_env)
        return subprocess.run([sys.executable, str(TOOL), *args,
                               "--root", str(self.root)],
                              cwd=str(self.root), capture_output=True,
                              text=True, env=env)

    def snapshot(self):
        tree = {}
        for path in sorted(self.root.rglob("*")):
            rel = path.relative_to(self.root).as_posix()
            tree[rel] = (path.is_dir(),
                         path.read_bytes() if path.is_file() else None)
        return tree

    def target_cards(self, ids):
        for card_id in ids:
            self.write(f"deck/cards/other/{card_id}.md", f"# {card_id}\n")

    def tracked_file(self, paths):
        return self.write("tracked.txt", "\n".join(paths) + "\n")

    def log_file(self, text=VALID_LOG, name="lane.log"):
        return self.write(name, text)

    def assert_check(self, result, outcome, check, fragment=""):
        line = next((line for line in result.stdout.splitlines()
                     if line.startswith(f"{outcome}  {check}  ")), None)
        self.assertIsNotNone(line, result.stdout)
        if fragment:
            self.assertIn(fragment, line)

    # -- acceptance 1: all good ------------------------------------------

    def test_1_all_checks_pass(self):
        self.write("deck/cards/topic/good-card.md", card_text(549, "good-card"))
        log = self.log_file()
        log_dir = self.root / "dev" / "logs"
        log_dir.mkdir(parents=True)
        (log_dir / "man-check-x.json").write_text("{}", encoding="utf-8")
        tracked = self.tracked_file(["dev/logs/man-check-x.json"])

        result = self.run_tool("good-card", "--log", str(log), "--claimcheck",
                               "--tracked", str(tracked),
                               "--claimcheck-cmd", str(self.stub))
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assert_check(result, "PASS", "size", "549 tokens, limit 560")
        self.assert_check(result, "PASS", "log-h1")
        self.assert_check(result, "PASS", "log-status", "STATUS: DONE")
        self.assert_check(result, "PASS", "log-cost")
        self.assert_check(result, "PASS", "claimcheck", "exit 0")
        self.assert_check(result, "PASS", "stray", "tracked")
        self.assertIn("--- lanecheck: 6 checks: pass 6, fail 0", result.stdout)

    # -- acceptance 2: size ----------------------------------------------

    def test_2_size_boundaries_and_bad_ids(self):
        self.write("deck/cards/topic/card-560.md", card_text(560, "card-560"))
        self.write("deck/cards/topic/card-561.md", card_text(561, "card-561"))

        ok = self.run_tool("card-560", "--no-stray")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assert_check(ok, "PASS", "size", "560 tokens, limit 560")

        bad = self.run_tool("card-561", "--no-stray")
        self.assertEqual(bad.returncode, 1)
        self.assert_check(bad, "FAIL", "size", "561 tokens, limit 560")

        raised = self.run_tool("card-561", "--no-stray", "--limit", "700")
        self.assertEqual(raised.returncode, 0, raised.stderr)

        for bad_limit in ("701", "0"):
            usage = self.run_tool("card-560", "--no-stray", "--limit", bad_limit)
            self.assertEqual(usage.returncode, 2, bad_limit)

        missing = self.run_tool("no-such-card", "--no-stray")
        self.assertEqual(missing.returncode, 1)
        self.assert_check(missing, "FAIL", "size", "no card file")

        self.write("deck/cards/one/dup-card.md", card_text(100, "dup-card"))
        self.write("deck/cards/two/dup-card.md", card_text(100, "dup-card"))
        twice = self.run_tool("dup-card", "--no-stray")
        self.assertEqual(twice.returncode, 1)
        self.assert_check(twice, "FAIL", "size", "2 card files")

    # -- acceptance 3: log checks ----------------------------------------

    def test_3_log_failures(self):
        cases = {
            "no h1": ("Just text.\n\nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n",
                      "log-h1"),
            "two status": ("# Log\nSTATUS: DONE\nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n",
                           "log-status"),
            "blocked": ("# Log\nSTATUS: BLOCKED_TOO_COMPLEX: x\ncost: in=1 out=2 (estimate)\n",
                        "log-status"),
            "done dot": ("# Log\nSTATUS: DONE.\ncost: in=1 out=2 (estimate)\n",
                         "log-status"),
            "no cost": ("# Log\nSTATUS: DONE\n", "log-cost"),
            "two cost": ("# Log\nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n"
                         "cost: in=1 out=2 (estimate)\n", "log-cost"),
            "bad cost": ("# Log\nSTATUS: DONE\ncost: in=1k out=2 (estimate)\n",
                         "log-cost"),
            "missing estimate": ("# Log\nSTATUS: DONE\ncost: in=1 out=2\n",
                                 "log-cost"),
            "lane cost": ("# Log\nSTATUS: DONE\nlane-cost: in=1 out=2\n",
                          "log-cost"),
        }
        for name, (text, check) in cases.items():
            with self.subTest(case=name):
                log = self.log_file(text)
                result = self.run_tool("--log", str(log), "--no-stray")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assert_check(result, "FAIL", check)

        cr = self.write_bytes("cr.log",
                              b"# Log\r\n\r\nSTATUS: DONE\r\n"
                              b"cost: in=1 out=2 (estimate)\r\n")
        result = self.run_tool("--log", str(cr), "--no-stray")
        self.assertEqual(result.returncode, 1)
        self.assert_check(result, "FAIL", "log-h1", "CR")

    # -- acceptance 4: claimcheck ----------------------------------------

    def test_4_claimcheck_results_and_timeout(self):
        log = self.log_file()

        ok = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                           "--claimcheck-cmd", str(self.stub))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assert_check(ok, "PASS", "claimcheck", "exit 0")

        bad = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                            "--claimcheck-cmd", str(self.stub),
                            extra_env={"STUB_MODE": "bad"})
        self.assertEqual(bad.returncode, 1)
        self.assert_check(bad, "FAIL", "claimcheck", "--- claimcheck:")

        usage = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                              "--claimcheck-cmd", str(self.stub),
                              extra_env={"STUB_MODE": "usage"})
        self.assertEqual(usage.returncode, 1)
        self.assert_check(usage, "FAIL", "claimcheck", "bad table at line 3")

        slow = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                             "--claimcheck-cmd", str(self.stub),
                             "--claimcheck-timeout", "0.3",
                             extra_env={"STUB_MODE": "sleep"})
        self.assertEqual(slow.returncode, 1)
        self.assert_check(slow, "FAIL", "claimcheck", "timed out")

        missing = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                                "--claimcheck-cmd", str(self.root / "nope.py"))
        self.assertEqual(missing.returncode, 1)
        self.assert_check(missing, "FAIL", "claimcheck", "program not found")

        marker = self.root / "claimcheck-ran"
        silent = self.run_tool("--log", str(log), "--no-stray",
                               "--claimcheck-cmd", str(self.stub),
                               extra_env={"STUB_MARKER": str(marker)})
        self.assertEqual(silent.returncode, 0, silent.stderr)
        self.assertFalse(marker.exists())

    # -- acceptance 5: stray ---------------------------------------------

    def test_5_stray_files(self):
        log = self.log_file()
        stray = self.write("dev/logs/man-check-x.json", "{}")
        other = self.write("dev/logs/other.md", "x")

        untracked = self.run_tool("--log", str(log),
                                  "--tracked", str(self.tracked_file(["dev/logs/other.md"])))
        self.assertEqual(untracked.returncode, 1)
        self.assert_check(untracked, "FAIL", "stray", "dev/logs/man-check-x.json")
        self.assertNotIn(other.name, untracked.stdout)

        tracked = self.run_tool("--log", str(log), "--tracked",
                                str(self.tracked_file(["dev/logs/man-check-x.json"])))
        self.assertEqual(tracked.returncode, 0, tracked.stdout)
        self.assert_check(tracked, "PASS", "stray", "tracked")

        stray.unlink()
        clean = self.run_tool("--log", str(log),
                              "--tracked", str(self.tracked_file([])))
        self.assertEqual(clean.returncode, 0)
        self.assertIn("PASS  stray  dev/logs  none untracked", clean.stdout)
        self.assertNotIn(other.name, clean.stdout)

        neither = self.run_tool("--log", str(log))
        self.assertEqual(neither.returncode, 2)
        self.assertIn("pass --tracked FILE or --no-stray", neither.stderr)

        both = self.run_tool("--log", str(log), "--no-stray", "--tracked",
                             str(self.tracked_file([])))
        self.assertEqual(both.returncode, 2)

        skipped = self.run_tool("--log", str(log), "--no-stray")
        self.assertEqual(skipped.returncode, 0, skipped.stderr)
        self.assertNotIn("stray", skipped.stdout)

    # -- acceptance 6: related-only pass ---------------------------------

    def test_6_related_only_passes(self):
        self.target_cards(["alpha-one", "beta-two", "gamma-three", "delta-four"])
        base = self.root / "base"
        base_card = related_card("link-card", "topic",
                                 ["- alpha-one: first", "- beta-two: second"])
        work_card = related_card("link-card", "topic",
                                 ["- beta-two: second", "- gamma-three: third",
                                  "- delta-four: fourth"])
        self.write("deck/cards/topic/link-card.md", work_card)
        path = base / "deck" / "cards" / "topic" / "link-card.md"
        path.parent.mkdir(parents=True)
        path.write_text(base_card, encoding="utf-8")

        result = self.run_tool("link-card", "--no-stray", "--related-only",
                               "--base", str(base))
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assert_check(result, "PASS", "related-only", "+2 -1 lines")

        # Editing the base to the work copy makes the diff empty.
        path.write_text(work_card, encoding="utf-8")
        same = self.run_tool("link-card", "--no-stray", "--related-only",
                             "--base", str(base))
        self.assertEqual(same.returncode, 0, same.stderr + same.stdout)
        self.assert_check(same, "PASS", "related-only", "unchanged")
        self.assertIn("unchanged 1", same.stdout)

        # The related-only default limit is 700, not 560.
        self.write("deck/cards/topic/large-card.md", card_text(690, "large-card"))
        large = base / "deck" / "cards" / "topic" / "large-card.md"
        large.write_text(card_text(690, "large-card"), encoding="utf-8")
        big = self.run_tool("large-card", "--no-stray", "--related-only",
                            "--base", str(base))
        self.assertEqual(big.returncode, 0, big.stderr + big.stdout)
        self.assert_check(big, "PASS", "size", "limit 700")

    # -- acceptance 7: related-only failures -----------------------------

    def related_run(self, card_id, base_text, work_text, *extra):
        base = self.root / "base"
        self.write(f"deck/cards/topic/{card_id}.md", work_text)
        path = base / "deck" / "cards" / "topic" / f"{card_id}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        if base_text is not None:
            path.write_text(base_text, encoding="utf-8")
        return self.run_tool(card_id, "--no-stray", "--related-only",
                             "--base", str(base), *extra)

    def test_7_related_only_failures(self):
        self.target_cards(["alpha-one", "beta-two", "gamma-three"])

        def base_for(card_id, related, **kwargs):
            return related_card(card_id, "topic", related, **kwargs)

        cases = {
            "changed details": (
                "details-card",
                base_for("details-card", ["- alpha-one: why"]),
                base_for("details-card", ["- alpha-one: why"],
                         details="Another fact."),
                "section body changed"),
            "changed updated": (
                "updated-card",
                base_for("updated-card", ["- alpha-one: why"], updated="2026-12-02"),
                base_for("updated-card", ["- alpha-one: why"]),
                "front matter changed"),
            "section added": (
                "added-card",
                base_for("added-card", ["- alpha-one: why"]),
                base_for("added-card", ["- alpha-one: why"],
                         extra_section="## Pitfalls\nA trap.\n"),
                "sections added"),
            "bad grammar": (
                "grammar-card",
                base_for("grammar-card", []),
                base_for("grammar-card", ["not a related link"]),
                "does not match"),
            "missing id": (
                "missing-card",
                base_for("missing-card", []),
                base_for("missing-card", ["- no-such-card: why"]),
                "missing card id"),
            "own id": (
                "self-card",
                base_for("self-card", []),
                base_for("self-card", ["- self-card: why"]),
                "to itself"),
            "repeated id": (
                "repeat-card",
                base_for("repeat-card", []),
                base_for("repeat-card", ["- alpha-one: why", "- alpha-one: again"]),
                "repeats the id"),
            "not in base": (
                "new-card",
                None,
                base_for("new-card", ["- alpha-one: why"]),
                "new card"),
            "related not last": (
                "order-card",
                base_for("order-card", ["- alpha-one: why"]),
                base_for("order-card", ["- alpha-one: why"])
                + "\n## Pitfalls\nA trap.\n",
                "Related is not the last"),
        }
        for name, (card_id, base_text, work_text, fragment) in cases.items():
            with self.subTest(case=name):
                result = self.related_run(card_id, base_text, work_text)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assert_check(result, "FAIL", "related-only", fragment)

        over = self.related_run(
            "size-card",
            base_for("size-card", ["- alpha-one: why"]),
            base_for("size-card", ["- alpha-one: why"]),
            "--limit", "20")
        self.assertEqual(over.returncode, 1)
        self.assertTrue("FAIL  related-only  size-card" in over.stdout
                        or "FAIL  size  size-card" in over.stdout)

    # -- review additions (WF4-R1) ---------------------------------------

    def test_9_review_edge_cases(self):
        self.target_cards(["alpha-one", "beta-two"])
        base = self.root / "base"
        two = ["- alpha-one: first", "- beta-two: second"]
        # A reordered Related list is not "unchanged": the bytes differ.
        result = self.related_run("order-card",
                                  related_card("order-card", "topic", two),
                                  related_card("order-card", "topic", two[::-1]))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assert_check(result, "PASS", "related-only", "+0 -0 lines")
        self.assertNotIn("unchanged", result.stdout)

        # Two Related sections would let the first one change unchecked.
        def doubled(body):
            return related_card("twice-card", "topic", ["- alpha-one: x"],
                                extra_section="## Related\n" + body)
        result = self.related_run("twice-card", doubled("- beta-two: a"),
                                  doubled("ANYTHING"))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assert_check(result, "FAIL", "related-only")

        # A card file that is a symlink out of deck/cards/ is not read.
        outside = self.write("outside.md", "# outside\n")
        link = self.root / "deck" / "cards" / "topic" / "link-out.md"
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(outside)
        result = self.run_tool("link-out", "--no-stray")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assert_check(result, "FAIL", "size", "outside deck/cards")

        # A very long --base path is exit 2, not a traceback.
        self.write("deck/cards/topic/some-card.md", "# x\n")
        result = self.run_tool("some-card", "--no-stray", "--related-only",
                               "--base", "/" + "a" * 5000)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

        # Empty log: three FAIL lines; non-UTF-8 log: exit 2.
        empty = self.log_file("", name="empty.log")
        result = self.run_tool("--log", str(empty), "--no-stray")
        self.assertEqual(result.returncode, 1)
        self.assertIn("pass 0, fail 3", result.stdout)
        raw = self.write_bytes("raw.log", b"# x\n\xff\n")
        self.assertEqual(self.run_tool("--log", str(raw), "--no-stray").returncode, 2)

        # Mutation survivors of the first review: preamble, lane-cost beside a
        # valid cost line, and an H1 without the space or without text.
        pre_base = related_card("pre-card", "topic", ["- alpha-one: x"])
        pre_work = pre_base.replace("# A temporary card\n", "# Another title\n", 1)
        result = self.related_run("pre-card", pre_base, pre_work)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assert_check(result, "FAIL", "related-only", "preamble")

        for name, text, check, fragment in (
                ("lane-cost", "# Log\nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n"
                              "lane-cost: in=1 out=2\n", "log-cost", "lane-cost"),
                ("h1 no space", "#Log\nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n",
                 "log-h1", "not an H1"),
                ("h1 empty", "# \nSTATUS: DONE\ncost: in=1 out=2 (estimate)\n",
                 "log-h1", "not an H1")):
            with self.subTest(case=name):
                result = self.run_tool("--log", str(self.log_file(text, "m.log")),
                                       "--no-stray")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assert_check(result, "FAIL", check, fragment)

        # Non-UTF-8 claimcheck output is a FAIL line, not a traceback.
        log = self.log_file()
        result = self.run_tool("--log", str(log), "--claimcheck", "--no-stray",
                               "--claimcheck-cmd", str(self.stub),
                               extra_env={"STUB_MODE": "binary"})
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assert_check(result, "FAIL", "claimcheck", "exit 1")

    # -- acceptance 8: read-only, git-free, usage ------------------------

    def test_8_read_only_and_usage(self):
        self.write("deck/cards/topic/read-card.md", card_text(400, "read-card"))
        log = self.log_file()
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        git = bin_dir / "git"
        git.write_text(GIT_STUB, encoding="utf-8")
        git.chmod(0o755)
        marker = self.root / "git-called"

        before = self.snapshot()
        result = self.run_tool("read-card", "--log", str(log), "--no-stray",
                               extra_env={"PATH": str(bin_dir) + os.pathsep
                                          + os.environ.get("PATH", ""),
                                          "GIT_MARKER": str(marker)})
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(marker.exists())

        base_without_related = self.run_tool("read-card", "--no-stray",
                                             "--base", str(self.root))
        self.assertEqual(base_without_related.returncode, 2)

        outside = self.write("outside.md", card_text(100, "outside"))
        bad_path = self.run_tool(str(outside), "--no-stray")
        self.assertEqual(bad_path.returncode, 2)

        deep = self.write("deck/cards/topic/sub/deep.md", card_text(100, "deep"))
        self.assertEqual(self.run_tool(str(deep), "--no-stray").returncode, 2)

        self.assertEqual(self.run_tool("--no-stray").returncode, 2)

        # A card named twice is exit 2.
        twice = self.run_tool("read-card", "read-card", "--no-stray")
        self.assertEqual(twice.returncode, 2)


if __name__ == "__main__":
    unittest.main()

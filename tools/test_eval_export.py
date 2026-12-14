#!/usr/bin/env python3
"""Tests for `tools/eval.py --baseline` and `tools/export.py --cards-dir`.

The eval tests build a tiny chunks/questions pair in a temporary directory and
compare against baseline files written by hand in the shape a plain run prints.
The export tests build a fake repository so that no test can write the real
`deck/index.jsonl`; the `--cards-dir` runs use a temporary directory under
`/tmp/opencode/`, the only place that form may write.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_eval_export.py [-v]
"""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCRATCH = Path("/tmp/opencode")
TOOL_FILES = ["_lib.py", "export.py"]

sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("eval_tool", str(HERE / "eval.py"))
spec = importlib.util.spec_from_loader(loader.name, loader)
eval_tool = importlib.util.module_from_spec(spec)
loader.exec_module(eval_tool)

loader = importlib.machinery.SourceFileLoader("export_tool", str(HERE / "export.py"))
spec = importlib.util.spec_from_loader(loader.name, loader)
export_tool = importlib.util.module_from_spec(spec)
loader.exec_module(export_tool)

DOCS = [
    {"id": "alpha", "text": "alpha card about disk mounts and filesystem tables"},
    {"id": "beta", "text": "beta card about memory pages and the oom killer"},
    {"id": "gamma", "text": "gamma card about network sockets and packet loss"},
    {"id": "delta", "text": "delta card about tracing probes and perf counters"},
    {"id": "epsilon", "text": "epsilon card about boot logs and early console output"},
]
QUESTIONS = [
    {"q": "disk mounts", "expect": ["alpha"], "k": 1, "topic": "vmcore"},
    {"q": "zebra quantum", "expect": ["beta"], "k": 1, "topic": "vmcore"},
    {"q": "tables", "expect": ["alpha", "beta"], "k": 1, "topic": "vmcore"},
    {"q": "packet loss", "expect": ["gamma"], "k": 1, "topic": "performance"},
]

CARD = """---
id: {ident}
title: A synthetic card for the export test
topic: {topic}
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat]
artifacts: [kernel-log]
symptoms: [one sample, a second sample]
verified: none
risk: read-only
updated: 2026-12-02
---

# A synthetic card

## Summary
This card exists only to prove that the export tool reads a card set outside the deck and writes one record per card. It carries no command, so nothing here is checked against a host.
"""


class EvalBaselineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="eval-baseline-")
        self.dir = Path(self.tmp.name)
        self.chunks = self.dir / "chunks.jsonl"
        self.questions = self.dir / "questions.jsonl"
        self.write_jsonl(self.chunks, DOCS)
        self.write_jsonl(self.questions, QUESTIONS)

    def tearDown(self):
        self.tmp.cleanup()

    def write_jsonl(self, path, records):
        text = "\n".join(json.dumps(record) for record in records) + "\n"
        path.write_text(text, encoding="utf-8")

    def run_eval(self, *argv, chunks=None, questions=None):
        """Run main() and capture both streams; a SystemExit becomes its code."""
        out, err = io.StringIO(), io.StringIO()
        args = ["--chunks", str(chunks or self.chunks),
                "--questions", str(questions or self.questions)] + list(argv)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = eval_tool.main(args)
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 1
        return code, out.getvalue(), err.getvalue()

    def write_baseline(self, topics, question_lines=(), name="base.txt"):
        """Write a file in the shape of a saved plain run; topics are (name, recall, n)."""
        lines = list(question_lines)
        if question_lines:
            lines.append("")
        lines.append("--- recall@k by topic (4 questions, 5 records) ---")
        for topic, recall, count in topics:
            lines.append(f"{topic:<18} {recall}  ({count} questions)")
        lines.append("")
        path = self.dir / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def test_equal_baseline_is_all_same_and_exits_0(self):
        _, plain, _ = self.run_eval()
        path = self.dir / "base.txt"
        path.write_text(plain, encoding="utf-8")
        code, out, err = self.run_eval("--baseline", str(path))
        self.assertEqual(code, 0, err)
        self.assertIn("--- baseline compare (tolerance 0.00) ---", out)
        self.assertIn("vmcore             0.50 -> 0.50  same", out)
        self.assertIn("performance        1.00 -> 1.00  same", out)
        self.assertNotIn("DROP", out)

    def test_drop_fails_unless_the_tolerance_covers_it(self):
        path = self.write_baseline([("vmcore", "0.55", 3)])
        code, out, _ = self.run_eval("--baseline", str(path))
        self.assertEqual(code, 1)
        self.assertIn("vmcore             0.55 -> 0.50  DROP 0.05", out)
        code, out, _ = self.run_eval("--baseline", str(path), "--tolerance", "0.05")
        self.assertEqual(code, 0)
        self.assertIn("ok (drop 0.05, within tolerance)", out)

    def test_new_topic_is_reported_and_gone_topic_fails(self):
        path = self.write_baseline([("vmcore", "0.50", 3)])
        code, out, _ = self.run_eval("--baseline", str(path))
        self.assertEqual(code, 0)
        self.assertIn("performance        n/a  -> 1.00  new topic, no baseline "
                      "(report only)", out)
        path = self.write_baseline([("vmcore", "0.50", 3),
                                    ("kernel-log", "0.40", 2)], name="gone.txt")
        code, out, _ = self.run_eval("--baseline", str(path))
        self.assertEqual(code, 1)
        self.assertIn("kernel-log         0.40 -> n/a   GONE (no questions now)", out)

    def test_membership_swap_prints_a_line_and_does_not_fail(self):
        path = self.write_baseline(
            [("vmcore", "0.50", 3), ("performance", "1.00", 1)],
            ["[vmcore] recall@1=1.00 q='disk mounts'",
             "[vmcore] recall@1=0.00 q='zebra quantum'",
             "[vmcore] recall@1=0.50 q='tables'  miss=['alpha']"])
        code, out, _ = self.run_eval("--baseline", str(path), "--show-misses")
        self.assertEqual(code, 0)
        self.assertIn("same recall 0.50, miss ['alpha'] -> ['beta']", out)
        self.assertNotIn("DROP", out)

    def test_bad_baseline_and_refused_options_exit_2(self):
        broken = self.dir / "broken.txt"
        broken.write_text("nothing useful here\n", encoding="utf-8")
        code, _, err = self.run_eval("--baseline", str(broken))
        self.assertEqual(code, 2)
        self.assertIn("has no '--- recall@k by topic' block", err)

        bad_line = self.dir / "badline.txt"
        bad_line.write_text("--- recall@k by topic (1 questions, 5 records) ---\n"
                            "vmcore   high   (3 questions)\n\n", encoding="utf-8")
        code, _, err = self.run_eval("--baseline", str(bad_line))
        self.assertEqual(code, 2)
        self.assertIn("cannot parse the topic line", err)

        code, _, err = self.run_eval("--baseline", str(self.dir / "missing.txt"))
        self.assertEqual(code, 2)
        self.assertIn("is missing", err)

        path = self.write_baseline([("vmcore", "0.50", 3)])
        code, _, err = self.run_eval("--baseline", str(path), "-k", "5")
        self.assertEqual(code, 2)
        self.assertIn("-k", err)
        for option in (["--only-class", "log"], ["--no-normalize"]):
            code, _, err = self.run_eval("--baseline", str(path), *option)
            self.assertEqual(code, 2, option)
            self.assertIn(option[0], err)
        code, _, err = self.run_eval("--tolerance", "1.5")
        self.assertEqual(code, 2)
        self.assertIn("--tolerance", err)
        code, _, err = self.run_eval("--tolerance", "0.005")
        self.assertEqual(code, 2)

    def test_a_rise_is_not_called_same_and_an_empty_block_is_refused(self):
        # T202 review: a rise printed as `same`; an empty topic block gated nothing.
        path = self.write_baseline([("vmcore", "0.25", 3)])
        code, out, _ = self.run_eval("--baseline", str(path))
        self.assertEqual(code, 0)
        self.assertIn("vmcore             0.25 -> 0.50  up 0.25 (report only)", out)
        self.assertNotIn("0.25 -> 0.50  same", out)
        empty = self.dir / "empty-block.txt"
        for name, text in (("heading", "--- recall@k by topic (0 questions, 5 records) ---\n\n"),
                           ("eof", "--- recall@k by topic")):
            empty.write_text(text, encoding="utf-8")
            code, _, err = self.run_eval("--baseline", str(empty))
            self.assertEqual(code, 2, name)
            self.assertIn("holds no topic line", err)

    def test_more_than_50_changes_are_cut_with_a_count(self):
        many_questions = self.dir / "many.jsonl"
        records = [{"q": f"q{index:02d}", "expect": ["epsilon"], "k": 1,
                    "topic": "vmcore"} for index in range(55)]
        self.write_jsonl(many_questions, records)
        lines = [f"[vmcore] recall@1=1.00 q='q{index:02d}'" for index in range(55)]
        path = self.write_baseline([("vmcore", "1.00", 55)], lines, name="many-base.txt")
        code, out, _ = self.run_eval("--baseline", str(path),
                                     questions=many_questions)
        self.assertEqual(code, 1)
        body = out.split("--- per-question changes (printed only, not a gate) ---\n")[1]
        changes = [line for line in body.splitlines() if line.startswith("[vmcore] q=")]
        self.assertEqual(len(changes), 50)
        self.assertTrue(body.rstrip().endswith("... 5 more"), body[-80:])
        again = self.run_eval("--baseline", str(path), questions=many_questions)[1]
        self.assertEqual(out, again)

    # --- T167 A5: recall@1 and recall@3 in the same run, informational ---

    def test_informational_section_reports_recall_1_and_3(self):
        code, out, err = self.run_eval()
        self.assertEqual(code, 0, err)
        self.assertIn("--- recall@1 / recall@3 (informational; the target and the "
                      "gate stay at the question's k) ---", out)
        self.assertIn("vmcore             recall@1=0.50  recall@3=1.00  (3 questions)",
                      out)
        self.assertIn("performance        recall@1=1.00  recall@3=1.00  (1 questions)",
                      out)
        self.assertIn("overall            recall@1=0.60  recall@3=1.00  "
                      "(recall over all expected ids)", out)
        # It follows the class block and the overall line, and ends the report.
        self.assertGreater(out.index("--- recall@k by class ---"),
                           out.index("--- recall@k by topic"))
        self.assertGreater(out.index("--- recall@1 / recall@3"),
                           out.index("overall            0.60"))
        self.assertTrue(out.rstrip().endswith(
            "overall            recall@1=0.60  recall@3=1.00  "
            "(recall over all expected ids)"), out[-120:])

    def test_gated_blocks_and_fail_under_keep_the_question_k(self):
        code, out, err = self.run_eval()
        self.assertEqual(code, 0, err)
        self.assertIn("--- recall@k by topic (4 questions, 5 records) ---\n"
                      "vmcore             0.50  (3 questions)\n"
                      "performance        1.00  (1 questions)\n", out)
        self.assertIn("--- recall@k by class ---\n"
                      "prose              0.62  (4 questions)\n"
                      "overall            0.60  (recall over all expected ids)\n", out)
        self.assertIn("[vmcore] recall@1=0.50 q='tables'", out)
        code, _, err = self.run_eval("--fail-under", "0.61")
        self.assertEqual(code, 1)
        self.assertIn("eval: overall recall 0.60 is below 0.61", err)
        self.assertEqual(self.run_eval("--fail-under", "0.60")[0], 0)

    def test_a_question_k_other_than_3_still_gets_recall_1_and_3(self):
        questions = self.dir / "k5.jsonl"
        self.write_jsonl(questions, [dict(record, k=5) for record in QUESTIONS])
        code, out, err = self.run_eval(questions=questions)
        self.assertEqual(code, 0, err)
        # The gate moves with k=5; the informational section keeps 1 and 3.
        self.assertIn("vmcore             1.00  (3 questions)", out)
        self.assertIn("[vmcore] recall@5=1.00 q='tables'", out)
        self.assertIn("vmcore             recall@1=0.50  recall@3=1.00  (3 questions)",
                      out)
        self.assertIn("overall            recall@1=0.60  recall@3=1.00  "
                      "(recall over all expected ids)", out)


class ExportCardsDirTest(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix="export-cards-", dir=SCRATCH)
        self.base = Path(self.tmp.name)
        self.repo = self.base / "repo"
        (self.repo / "tools").mkdir(parents=True)
        for name in TOOL_FILES:
            shutil.copyfile(HERE / name, self.repo / "tools" / name)
        (self.repo / "deck" / "cards").mkdir(parents=True)
        self.write_card(self.repo / "deck" / "cards" / "vmcore" / "deck-card.md",
                        "deck-card", "vmcore")
        self.out = self.base / "out.jsonl"
        self.cards = self.base / "cards"
        self.write_card(self.cards / "vmcore" / "lane-card-a.md", "lane-card-a", "vmcore")
        self.write_card(self.cards / "performance" / "lane-card-b.md",
                        "lane-card-b", "performance")

    def tearDown(self):
        self.tmp.cleanup()

    def write_card(self, path, ident, topic, text=None):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text or CARD.format(ident=ident, topic=topic),
                        encoding="utf-8")

    def run_export(self, *argv, cwd=None):
        return subprocess.run([sys.executable, "tools/export.py"] + list(argv),
                              cwd=str(cwd or self.repo), capture_output=True,
                              text=True)

    def index_hash(self):
        path = self.repo / "deck" / "index.jsonl"
        return None if not path.exists() else hashlib.sha256(path.read_bytes()).hexdigest()

    def test_cards_dir_without_out_is_refused(self):
        before = self.index_hash()
        result = self.run_export("--cards-dir", str(self.cards))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("--cards-dir needs --out", result.stderr)
        self.assertEqual(before, self.index_hash())
        self.assertFalse((self.repo / "deck" / "index.jsonl").exists())

    def test_out_must_lie_under_scratch(self):
        """The guard refuses deck/index.jsonl, an outside path, `..`, and a symlink."""
        targets = [
            ROOT / "deck" / "index.jsonl",
            Path("/tmp") / f"escape-{self.base.name}.jsonl",
            self.base / ".." / ".." / "escaped.jsonl",
        ]
        for target in targets:
            problem = export_tool.guard_cards_dir(self.cards, target)
            self.assertIsNotNone(problem, f"{target} must be refused")
            self.assertIn("only under /tmp/opencode/", problem)
        link = self.base / "link"
        link.symlink_to(ROOT)
        problem = export_tool.guard_cards_dir(self.cards, link / "through-link.jsonl")
        self.assertIsNotNone(problem, "a symlink that leaves /tmp/opencode must be refused")
        self.assertIn("only under /tmp/opencode/", problem)
        self.assertIsNone(export_tool.guard_cards_dir(self.cards, self.out))

        # End to end: the same refusal, and nothing is written.
        target = Path("/tmp") / f"escape-{self.base.name}.jsonl"
        result = self.run_export("--cards-dir", str(self.cards), "--out", str(target))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("only under /tmp/opencode/", result.stderr)
        self.assertFalse(target.exists())
        self.assertFalse((self.repo / "deck" / "index.jsonl").exists())

    def test_two_cards_give_the_same_records_as_a_plain_run(self):
        result = self.run_export("--cards-dir", str(self.cards), "--out", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("wrote 2 records to", result.stdout)
        records = [json.loads(line) for line in self.out.read_text().splitlines()]
        self.assertEqual([record["id"] for record in records],
                         ["lane-card-a", "lane-card-b"])

    def test_two_cards_match_the_plain_run_bytes(self):
        self.assertEqual(self.run_export("--cards-dir", str(self.cards),
                                         "--out", str(self.out)).returncode, 0)
        plain = self.base / "plain"
        (plain / "tools").mkdir(parents=True)
        for name in TOOL_FILES:
            shutil.copyfile(HERE / name, plain / "tools" / name)
        for card in self.cards.glob("*/*.md"):
            target = plain / "deck" / "cards" / card.parent.name / card.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(card, target)
        plain_out = self.base / "plain.jsonl"
        result = subprocess.run([sys.executable, "tools/export.py", "--out",
                                 str(plain_out)], cwd=str(plain), capture_output=True,
                                text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.out.read_bytes(), plain_out.read_bytes())

    def test_bad_cards_dir_is_refused(self):
        missing = self.base / "no-such-dir"
        result = self.run_export("--cards-dir", str(missing), "--out", str(self.out))
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not exist or is not a directory", result.stderr)

        afile = self.base / "afile"
        afile.write_text("x\n", encoding="utf-8")
        result = self.run_export("--cards-dir", str(afile), "--out", str(self.out))
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not exist or is not a directory", result.stderr)

        empty = self.base / "empty"
        empty.mkdir()
        result = self.run_export("--cards-dir", str(empty), "--out", str(self.out))
        self.assertEqual(result.returncode, 2)
        self.assertIn("no cards found under", result.stderr)

        broken = self.base / "broken"
        (broken / "vmcore").mkdir(parents=True)
        (broken / "vmcore" / "no-front-matter.md").write_text("# no front matter\n",
                                                              encoding="utf-8")
        result = self.run_export("--cards-dir", str(broken), "--out", str(self.out))
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing or unterminated front matter", result.stderr)
        self.assertIn("no-front-matter.md", result.stderr)

        inside_repo = self.repo / "deck" / "cards"
        result = self.run_export("--cards-dir", str(inside_repo), "--out", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("wrote 1 records to", result.stdout)

    def test_io_errors_are_messages_not_tracebacks(self):
        # T202 review: --out naming a directory and a non-UTF-8 card gave a traceback.
        folder = self.base / "a-folder"
        folder.mkdir()
        for extra in ([], ["--check"]):
            result = self.run_export("--cards-dir", str(self.cards), "--out", str(folder),
                                     *extra)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn("Is a directory", result.stderr)
        binary = self.base / "binary"
        (binary / "vmcore").mkdir(parents=True)
        (binary / "vmcore" / "bad.md").write_bytes(b"\xff\xfe---\n")
        result = self.run_export("--cards-dir", str(binary), "--out", str(self.out))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("cannot read the cards", result.stderr)
        self.assertFalse(self.out.exists())

    def test_cards_dir_outside_the_allowed_roots_is_refused(self):
        outside = self.base / ".." / ".." / "outside-cards"
        outside.mkdir(parents=True, exist_ok=True)
        try:
            self.write_card(outside / "vmcore" / "outside.md", "outside", "vmcore")
            result = self.run_export("--cards-dir", str(outside), "--out", str(self.out))
            self.assertEqual(result.returncode, 2)
            self.assertIn("is outside", result.stderr)
        finally:
            shutil.rmtree(outside, ignore_errors=True)

    def test_plain_run_and_check_behave_as_before(self):
        result = self.run_export()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("wrote 1 records to deck/index.jsonl", result.stdout)
        result = self.run_export("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 records OK: deck/index.jsonl", result.stdout)
        self.write_card(self.repo / "deck" / "cards" / "vmcore" / "deck-card.md",
                        "deck-card", "vmcore", text=CARD.format(ident="deck-card",
                                                                topic="vmcore") + "\nextra\n")
        result = self.run_export("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("is out of date", result.stderr)

    def test_check_with_cards_dir(self):
        result = self.run_export("--cards-dir", str(self.cards), "--out", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_export("--check", "--cards-dir", str(self.cards),
                                 "--out", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 records OK", result.stdout)
        self.out.write_bytes(self.out.read_bytes().replace(b"vmcore", b"vmcorf", 1))
        result = self.run_export("--check", "--cards-dir", str(self.cards),
                                 "--out", str(self.out))
        self.assertEqual(result.returncode, 1)
        self.assertIn("is out of date", result.stderr)


if __name__ == "__main__":
    unittest.main()

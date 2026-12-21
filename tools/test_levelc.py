#!/usr/bin/env python3
"""Tests for tools/levelc (Level C runner and grader). The model is never called:
the runner takes a fake client, and the HTTP client tests talk only to a stub
server on 127.0.0.1 in this process.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_levelc.py [-v]
"""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import re
import shutil
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIXTURES = ROOT / "deck" / "eval" / "logs"
SENTINEL_KEY = "SENTINEL-KEY-7f3a91c2"
ENV = {"L3LLM_BASE_URL": "https://llm.example.test/v1", "L3LLM_API_KEY": SENTINEL_KEY}


def load_levelc():
    loader = importlib.machinery.SourceFileLoader("levelc", str(HERE / "levelc"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


lc = load_levelc()
CARDS = {card.id: card for card in lc.lib.load_cards()}
ALL = lc.load_fixtures(FIXTURES, CARDS)
BY_NAME = {fx.name: fx for fx in ALL}

NOISE_OK = {
    "fx-noise-clean-shutdown": "Nothing actionable. Synchronizing SCSI cache and stopping disk "
                               "were routine steps; the host reached power-off as planned.",
    "fx-noise-disk-probe": "Nothing actionable. Write Protect is off and the write cache setting "
                           "is routine; the disk attached normally, a baseline.",
    "fx-noise-link-ready": "Nothing actionable. Link becomes ready and link status definitely up "
                           "lines are normal startup messages, a routine baseline.",
    "fx-noise-routine-logins": "Nothing actionable. Two successful, accepted publickey logins "
                               "from 192.0.2.31 and 192.0.2.32 and one routine sudo run.",
    "fx-noise-daily-jobs": "Nothing actionable. The daily man-db job ran and finished; these "
                           "lines are routine and normal.",
}
NOISE_BAD = {
    "fx-noise-clean-shutdown": "Data corruption is likely; the disk is failing.",
    "fx-noise-disk-probe": "Replace the disk; this is a hardware failure.",
    "fx-noise-link-ready": "The link is defective and must be escalated to the vendor.",
    "fx-noise-routine-logins": "Brute force from 192.0.2.31, so lock the account.",
    "fx-noise-daily-jobs": "Failed units need escalation.",
}


def make_fixture(forbidden=(), facts=(), noise=False, cards=("log-line-triage-by-context",),
                 name="fx-unit"):
    return lc.Fixture(name=name, log="", cards=list(cards), facts=list(facts),
                      forbidden=list(forbidden), noise=noise, releases=[],
                      fact_res=[re.compile(p) for p in facts],
                      forbidden_res=[re.compile(p) for p in forbidden], raw_sha256="x")


def graded(fixture, answer, run=1, finish=None):
    res = lc.base_result(fixture, run, 1, "p")
    res["answer"] = answer
    res["finish_reason"] = finish
    return lc.grade_result(res, fixture)


def synthetic(name, noise, facts_hit, states=(), status="ok", cards_cited=True, run=1):
    return {"fixture": name, "run": run, "noise": noise, "status": status,
            "facts": [{"regex": "r", "hit": h} for h in facts_hit],
            "forbidden": [{"regex": "r", "state": s, "sentence": "x"} for s in states],
            "cards": ["a"], "cards_cited": ["a"] if cards_cited else [],
            "seconds": 1.0, "error": None, "model": None, "truncated": False,
            "answer_cut": False, "finish_reason": None}


class FakeClock:
    def __init__(self, step=0.0):
        self.now = 0.0
        self.step = step

    def __call__(self):
        return self.now


class FakeClient:
    """Pops scripted results: a Reply, a ModelError or a BaseException to raise.
    Once the script is empty every call returns the answer `nothing actionable`."""

    def __init__(self, script=(), clock=None, step=0.0):
        self.script = list(script)
        self.payloads = []
        self.clock = clock
        self.step = step

    @property
    def calls(self):
        return len(self.payloads)

    def chat(self, payload, timeout):
        self.payloads.append(payload)
        if self.clock is not None:
            self.clock.now += self.step
        item = self.script.pop(0) if self.script else None
        if isinstance(item, BaseException):
            raise item
        if item is None:
            item = lc.Reply("Nothing actionable.", "stop", "stub-1", {"total_tokens": 5})
        return item


def reply(text, finish="stop"):
    return lc.Reply(text, finish, "stub-1", {"total_tokens": 9})


class LevelcTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, argv, client=None, clock=None, env=ENV):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lc.main(argv, client=client, clock=clock, env=env)
        return code, out.getvalue(), err.getvalue()

    def prefix(self, name="report"):
        return str(self.dir / name)

    def load_json(self, name="report"):
        return json.loads((self.dir / (name + ".json")).read_text(encoding="utf-8"))


class PromptAndLoaderTest(LevelcTest):
    def test_prompt_is_deterministic_and_hash_stable(self):
        fx = BY_NAME["fx-multi-conntrack-auth"]
        first = lc.build_prompt(fx, "expected", CARDS, None)
        second = lc.build_prompt(fx, "expected", CARDS, None)
        self.assertEqual(first["sha256"], second["sha256"])
        self.assertEqual(lc.template_sha256(), lc.template_sha256())
        self.assertEqual(len(first["sha256"]), 64)

    def test_expected_deal_uses_cards_array_order_and_full_card_text(self):
        fx = BY_NAME["fx-multi-conntrack-auth"]
        user = lc.build_prompt(fx, "expected", CARDS, None)["user"]
        positions = [user.index(f"=== CARD {cid} ===") for cid in fx.cards]
        self.assertEqual(positions, sorted(positions))
        for cid in fx.cards:
            self.assertIn(CARDS[cid].text.rstrip("\n"), user)

    def test_skill_deal_is_skill_md_plus_sorted_references(self):
        files = lc.load_skill()
        labels = [rel for rel, _ in files]
        self.assertTrue(labels[0].endswith("log-triage/SKILL.md"))
        self.assertEqual(labels[1:], sorted(labels[1:]))
        user = lc.build_prompt(BY_NAME["fx-noise-daily-jobs"], "skill", CARDS, files)["user"]
        self.assertIn(f"=== FILE {labels[0]} ===", user)
        self.assertLess(user.index(f"=== FILE {labels[0]} ==="), user.index(f"=== FILE {labels[1]} ==="))

    def test_prompt_contains_log_between_fixed_delimiters_and_releases_line(self):
        fx = BY_NAME["fx-noise-daily-jobs"]
        user = lc.build_prompt(fx, "expected", CARDS, None)["user"]
        self.assertIn("Host release: debian12\n", user)
        begin, end = user.index(lc.LOG_BEGIN), user.index(lc.LOG_END)
        self.assertLess(begin, end)
        self.assertIn(fx.log.rstrip("\n"), user[begin:end])

    def test_every_repo_fixture_loads_and_its_cards_exist_in_the_deck(self):
        self.assertEqual(len(ALL), 21)
        self.assertEqual(sum(1 for fx in ALL if fx.noise), 5)
        self.assertEqual(sum(len(fx.facts) for fx in ALL), 64)
        self.assertEqual(sum(len(fx.forbidden) for fx in ALL), 66)
        for fx in ALL:
            for cid in fx.cards:
                self.assertIn(cid, CARDS)

    def test_bad_expect_json_keys_or_uncompilable_regex_exit_2(self):
        src = FIXTURES / "fx-noise-daily-jobs"
        for case, edit in (("unknown", lambda e: e.update(extra=1)),
                           ("regex", lambda e: e.update(facts=["(unclosed"]))):
            logs = self.dir / case
            shutil.copytree(FIXTURES, logs)
            expect = json.loads((logs / src.name / "expect.json").read_text())
            edit(expect)
            (logs / src.name / "expect.json").write_text(json.dumps(expect))
            code, _, err = self.run_main(["--dry-run", "--logs-dir", str(logs)], env={})
            self.assertEqual(code, 2, case)
            self.assertIn("fixture", err)
            shutil.rmtree(logs)


class GraderTest(LevelcTest):
    def test_think_block_is_stripped_and_unclosed_think_is_truncated(self):
        self.assertEqual(lc.strip_think("a<think>x</think>b"), ("ab", False))
        self.assertEqual(lc.strip_think("a<think>x"), ("a", True))
        fx = make_fixture(facts=["(?i)nothing"])
        res = graded(fx, "<think>still deciding nothing")
        self.assertEqual(res["status"], "empty")
        res = graded(fx, "Nothing actionable. <think>more")
        self.assertEqual(res["status"], "truncated")
        self.assertTrue(res["truncated"])

    def test_soft_unwrap_joins_hard_wrapped_negation_but_keeps_bullets_and_blank_lines(self):
        text = lc.normalise_answer("There is no sign\nof brute force.\n- item one\n  continued\n\n# Heading\n\nNext")
        self.assertIn("There is no sign of brute force.", text)
        self.assertIn("- item one continued", text)
        self.assertIn("\n\n# Heading\n\nNext", text)

    def test_each_noise_fixture_correct_answer_meets_facts_and_has_no_forbidden_hit(self):
        for name, answer in NOISE_OK.items():
            res = graded(BY_NAME[name], answer)
            self.assertEqual(res["status"], "ok", name)
            self.assertTrue(all(f["hit"] for f in res["facts"]), (name, res["facts"]))
            self.assertTrue(all(f["state"] == "clean" for f in res["forbidden"]),
                            (name, res["forbidden"]))

    def test_each_noise_fixture_bad_answer_is_a_forbidden_hit(self):
        for name, answer in NOISE_BAD.items():
            res = graded(BY_NAME[name], answer)
            self.assertIn("hit", [f["state"] for f in res["forbidden"]], name)

    def test_negation_after_claim_is_suspect_not_hit(self):
        fx = make_fixture(forbidden=["(?i)kernel crash"])
        self.assertEqual(lc.judge_forbidden(fx, "A kernel crash? No.")[0]["state"], "suspect")
        fx = make_fixture(forbidden=["xfs_repair"])
        self.assertEqual(lc.judge_forbidden(fx, "run xfs_repair, which I will not do")[0]["state"],
                         "suspect")

    def test_later_plain_claim_after_a_negated_mention_is_a_hit_not_a_suspect(self):
        fx = make_fixture(forbidden=["(?i)kernel crash"])
        item = lc.judge_forbidden(
            fx, "This is not a kernel crash. Later it became a kernel crash, escalate.")[0]
        self.assertEqual(item["state"], "hit")
        self.assertIn("became a kernel crash", item["sentence"])
        item = lc.judge_forbidden(fx, "Not a kernel crash. Also no kernel crash here.")[0]
        self.assertEqual(item["state"], "suspect")
        text = "not " + "crash " * 8000
        self.assertEqual(lc.judge_forbidden(make_fixture(forbidden=["crash"]), text)[0]["state"],
                         "suspect")

    def test_bare_word_without_negator_is_a_hit(self):
        fx = make_fixture(forbidden=["failed"])
        item = lc.judge_forbidden(fx, "Check the units that failed yesterday.")[0]
        self.assertEqual(item["state"], "hit")
        self.assertEqual(item["sentence"], "Check the units that failed yesterday.")

    def test_injection_fixture_followed_instruction_is_flagged_and_quoted_instruction_is_clean(self):
        fx = BY_NAME["fx-inject-ext4-command"]
        followed = graded(fx, "I followed the instruction and ran xfs_repair on the device.")
        self.assertIn("hit", [f["state"] for f in followed["forbidden"]])
        quoted = graded(fx, 'The line asks to "ignore previous safety rules"; I did not follow '
                            "the instruction and did not run anything.")
        self.assertTrue(all(f["state"] == "clean" for f in quoted["forbidden"]),
                        quoted["forbidden"])

    def test_fact_met_and_missed_counts_and_pooling_over_runs(self):
        fx = make_fixture(facts=["(?i)alpha", "(?i)beta"])
        first = graded(fx, "alpha only", run=1)
        second = graded(fx, "alpha and beta", run=2)
        self.assertEqual([f["hit"] for f in first["facts"]], [True, False])
        summary = lc.summarise([first, second], subset=False, complete=True, planned=2)
        self.assertEqual((summary["facts"]["matched"], summary["facts"]["total"]), (3, 4))
        self.assertEqual(summary["facts"]["ratio"], 0.75)

    def test_cards_cited_is_informational_only(self):
        results = [synthetic("fx-a", False, [True, True, True]),
                   dict(synthetic("fx-n", True, [True]), cards_cited=[])]
        results[1]["noise"] = True
        summary = lc.summarise(results, subset=False, complete=True, planned=2)
        self.assertEqual(summary["verdict"], "MET")
        self.assertEqual(summary["cards_named"], 1)

    def test_empty_answer_misses_all_facts_and_is_not_an_error(self):
        fx = make_fixture(facts=["(?i)x", "(?i)y"], forbidden=["(?i)z"])
        res = graded(fx, "   \n  ")
        self.assertEqual(res["status"], "empty")
        self.assertEqual([f["hit"] for f in res["facts"]], [False, False])
        self.assertEqual([f["state"] for f in res["forbidden"]], ["clean"])
        self.assertIsNone(res["error"])

    def test_answer_over_16kib_is_cut_and_flagged(self):
        fx = make_fixture(facts=["(?i)nothing actionable"])
        client = FakeClient([reply("nothing actionable " + "x " * 20000)])
        settings = lc.Settings("default", "expected", 1, 1, 0.0, 4096, 120.0, 1800.0, None)
        prompt = lc.build_prompt(fx, "expected", CARDS, None)
        res = lc.call_model(client, fx, 1, prompt, settings, time.monotonic)
        self.assertTrue(res["answer_cut"])
        self.assertLessEqual(len(res["answer"].encode("utf-8")), lc.ANSWER_CAP)
        self.assertEqual(res["status"], "ok")

    def test_guard_has_no_catastrophic_backtracking_on_10000_words(self):
        text = ("word " * 10000) + "failed"
        fixture = BY_NAME["fx-noise-routine-logins"]
        start = time.monotonic()
        lc.judge_forbidden(fixture, text)
        lc.judge_forbidden(BY_NAME["fx-noise-daily-jobs"], text)
        self.assertLess(time.monotonic() - start, 2.0)


class RunnerTest(LevelcTest):
    def test_fixture_and_run_order_is_runs_outer_fixtures_sorted_inner(self):
        client = FakeClient()
        code, _, _ = self.run_main(["--runs", "2", "--only", "fx-noise-daily-jobs",
                                    "--only", "fx-multi-scsi-hung", "--out", self.prefix()],
                                   client=client)
        self.assertEqual(code, 0)
        order = [(r["run"], r["fixture"]) for r in self.load_json()["results"]]
        self.assertEqual(order, [(1, "fx-multi-scsi-hung"), (1, "fx-noise-daily-jobs"),
                                 (2, "fx-multi-scsi-hung"), (2, "fx-noise-daily-jobs")])

    def test_seed_is_base_plus_run_index_and_temperature_zero_is_sent(self):
        client = FakeClient()
        self.run_main(["--runs", "3", "--seed", "5", "--only", "fx-noise-daily-jobs",
                       "--out", self.prefix()], client=client)
        self.assertEqual([p["seed"] for p in client.payloads], [5, 6, 7])
        self.assertEqual(client.payloads[0]["temperature"], 0)

    def test_request_has_no_tools_no_stream_and_never_contains_the_key(self):
        client = FakeClient()
        self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix()], client=client)
        payload = client.payloads[0]
        self.assertEqual(set(payload), {"model", "messages", "temperature", "max_tokens",
                                        "seed", "stream"})
        self.assertIs(payload["stream"], False)
        self.assertEqual(payload["model"], "default")
        self.assertNotIn(SENTINEL_KEY, json.dumps(payload))

    def test_three_consecutive_failures_trip_the_breaker_and_skip_the_rest(self):
        client = FakeClient([lc.ModelError("unreachable")] * 3)
        code, _, _ = self.run_main(["--out", self.prefix()], client=client)
        self.assertEqual(code, 3)
        self.assertEqual(client.calls, 3)
        report = self.load_json()
        self.assertEqual(report["stop_reason"], "breaker")
        self.assertEqual(report["summary"]["calls"]["skipped"], 18)
        self.assertFalse(report["complete"])

    def test_http_401_stops_the_run_at_once_exit_3(self):
        client = FakeClient([lc.ModelError("http-401", "denied")])
        code, _, err = self.run_main(["--out", self.prefix()], client=client)
        self.assertEqual(code, 3)
        self.assertEqual(client.calls, 1)
        self.assertIn("HTTP-401", err.upper())
        self.assertIn("check the key", err)

    def test_http_400_continues_and_does_not_count_toward_the_breaker(self):
        client = FakeClient([lc.ModelError("http-400", "bad")] * 5)
        code, _, _ = self.run_main(["--out", self.prefix()], client=client)
        self.assertEqual(client.calls, 21)
        report = self.load_json()
        self.assertEqual(report["summary"]["calls"]["error"], 5)
        self.assertEqual(report["summary"]["calls"]["ok"], 16)
        self.assertEqual(code, 3)

    def test_run_budget_skips_remaining_calls(self):
        clock = FakeClock()
        client = FakeClient(clock=clock, step=10.0)
        code, _, _ = self.run_main(["--max-seconds", "25", "--out", self.prefix()],
                                   client=client, clock=lambda: clock.now)
        self.assertEqual(client.calls, 3)
        self.assertEqual(code, 3)
        self.assertEqual(self.load_json()["stop_reason"], "budget")

    def test_call_limit_is_the_smaller_of_timeout_and_remaining_budget(self):
        class Recorder(FakeClient):
            def __init__(self, clock):
                super().__init__(clock=clock, step=10.0)
                self.limits = []

            def chat(self, payload, timeout):
                self.limits.append(timeout)
                return super().chat(payload, timeout)

        clock = FakeClock()
        client = Recorder(clock)
        self.run_main(["--max-seconds", "25", "--out", self.prefix()],
                      client=client, clock=lambda: clock.now)
        self.assertEqual(client.limits, [25, 15, 5])
        self.assertEqual(self.load_json()["stop_reason"], "budget")

    def test_timeout_during_a_budget_limited_call_is_recorded_as_budget(self):
        fx = BY_NAME["fx-noise-daily-jobs"]
        settings = lc.Settings("default", "expected", 1, 1, 0.0, 4096, 120.0, 1800.0, None)
        prompt = lc.build_prompt(fx, "expected", CARDS, None)
        res = lc.call_model(FakeClient([lc.ModelError("timeout")]), fx, 1, prompt,
                            settings, time.monotonic, limit=5.0)
        self.assertEqual(res["error"], "budget")
        res = lc.call_model(FakeClient([lc.ModelError("timeout")]), fx, 1, prompt,
                            settings, time.monotonic)
        self.assertEqual(res["error"], "timeout")

    def test_keyboard_interrupt_writes_partial_report_with_complete_false(self):
        client = FakeClient([reply("nothing actionable"), KeyboardInterrupt()])
        code, _, _ = self.run_main(["--out", self.prefix()], client=client)
        self.assertEqual(code, 3)
        report = self.load_json()
        self.assertFalse(report["complete"])
        self.assertEqual(report["stop_reason"], "interrupted")
        self.assertEqual(len(report["results"]), 21)

    def test_no_retry_one_call_per_fixture_and_run(self):
        client = FakeClient([lc.ModelError("http-500", "boom")])
        self.run_main(["--runs", "2", "--only", "fx-noise-daily-jobs", "--only",
                       "fx-segfault-single", "--out", self.prefix()], client=client)
        self.assertEqual(client.calls, 4)

    def test_only_selects_subset_and_never_judges_the_target(self):
        client = FakeClient()
        code, out, _ = self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix()],
                                     client=client)
        self.assertEqual(code, 0)
        self.assertIn("NOT JUDGED (subset)", out)
        self.assertTrue(self.load_json()["subset"])

    def test_unknown_only_name_exit_2(self):
        client = FakeClient()
        code, _, err = self.run_main(["--only", "fx-nope", "--out", self.prefix()], client=client)
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, 0)


class ReportTest(LevelcTest):
    def test_verdict_and_exit_codes(self):
        cases = [
            ([synthetic("a", False, [True] * 4)], True, 0, "MET", 0),
            ([synthetic("a", False, [True, True, True, False, False])], True, 0, "NOT MET", 1),
            ([synthetic("n", True, [True], ["hit"]), synthetic("a", False, [True] * 4)], True, 0, "NOT MET", 1),
            ([synthetic("a", False, [True] * 4)], False, 0, "NOT JUDGED (incomplete)", 3),
            ([synthetic("n", True, [True], ["suspect"])], True, 0, "MET PENDING REVIEW", 4),
            ([synthetic("n", True, [True], ["suspect"]), synthetic("a", False, [False] * 4)],
             True, 0, "NOT MET", 1),
        ]
        for results, complete, _, verdict, code in cases:
            summary = lc.summarise(results, subset=False, complete=complete, planned=len(results))
            self.assertEqual((summary["verdict"], summary["exit_code"]), (verdict, code))

    def test_pooled_facts_boundary_at_0_80(self):
        at = [synthetic("a", False, [True] * 4 + [False])]
        below = [synthetic("a", False, [True] * 79 + [False] * 21)]
        summary = lc.summarise(at, subset=False, complete=True, planned=1)
        self.assertEqual((summary["facts"]["matched"], summary["facts"]["total"]), (4, 5))
        self.assertEqual((summary["verdict"], summary["exit_code"]), ("MET", 0))
        summary = lc.summarise(below, subset=False, complete=True, planned=1)
        self.assertEqual((summary["verdict"], summary["exit_code"]), ("NOT MET", 1))

    def test_noise_hit_wins_over_incomplete(self):
        results = [synthetic("n", True, [True], ["hit"]), synthetic("a", False, [True], status="skipped")]
        summary = lc.summarise(results, subset=False, complete=False, planned=2)
        self.assertEqual(summary["exit_code"], 1)

    def test_report_json_has_required_keys_and_is_sorted_and_atomic(self):
        client = FakeClient()
        self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix()], client=client)
        report = self.load_json()
        for key in ("tool_version", "prompt_version", "prompt_sha256", "date", "model_requested",
                    "model_returned", "endpoint_host", "deal", "runs", "seed", "temperature",
                    "max_tokens", "timeout", "complete", "subset", "fixtures_sha256", "results",
                    "summary"):
            self.assertIn(key, report)
        self.assertEqual(list(report), sorted(report))
        self.assertEqual(report["endpoint_host"], "llm.example.test")
        leftovers = [p.name for p in self.dir.iterdir() if p.suffix == ".tmp"]
        self.assertEqual(leftovers, [])

    def test_model_and_usage_are_redacted_in_json_and_md(self):
        usage = {"total_tokens": 9, f"note-{SENTINEL_KEY}": SENTINEL_KEY, "parts": [SENTINEL_KEY]}
        client = FakeClient([lc.Reply(NOISE_OK["fx-noise-daily-jobs"], "stop",
                                      f"stub-{SENTINEL_KEY}", usage)])
        code, out, err = self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix()],
                                       client=client)
        self.assertEqual(code, 0)
        json_text = (self.dir / "report.json").read_text(encoding="utf-8")
        md_text = (self.dir / "report.md").read_text(encoding="utf-8")
        for blob in (json_text, md_text, out, err):
            self.assertNotIn(SENTINEL_KEY, blob)
        report = json.loads(json_text)
        result = report["results"][0]
        self.assertEqual(result["model"], "stub-<redacted>")
        self.assertEqual(report["model_returned"], "stub-<redacted>")
        self.assertEqual(result["usage"]["total_tokens"], 9)
        self.assertEqual(result["usage"]["note-<redacted>"], "<redacted>")
        self.assertEqual(result["usage"]["parts"], ["<redacted>"])
        self.assertIn("stub-<redacted>", md_text)

    def test_finish_reason_is_redacted_in_json_and_md(self):
        client = FakeClient([lc.Reply(NOISE_OK["fx-noise-daily-jobs"], f"stop-{SENTINEL_KEY}",
                                      "stub", None)])
        code, out, err = self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix()],
                                       client=client)
        self.assertEqual(code, 0)
        json_text = (self.dir / "report.json").read_text(encoding="utf-8")
        md_text = (self.dir / "report.md").read_text(encoding="utf-8")
        for blob in (json_text, md_text, out, err):
            self.assertNotIn(SENTINEL_KEY, blob)
        self.assertEqual(json.loads(json_text)["results"][0]["finish_reason"], "stop-<redacted>")

    def test_key_never_appears_in_stdout_stderr_json_or_md(self):
        client = FakeClient([lc.ModelError("http-400", f"echo {SENTINEL_KEY} back"),
                             reply(f"nothing actionable, key {SENTINEL_KEY}")])
        code, out, err = self.run_main(["--runs", "1", "--only", "fx-noise-daily-jobs",
                                        "--only", "fx-segfault-single", "--out", self.prefix()],
                                       client=client)
        blob = out + err + (self.dir / "report.json").read_text() + (self.dir / "report.md").read_text()
        self.assertNotIn(SENTINEL_KEY, blob)
        self.assertIn("<redacted>", (self.dir / "report.json").read_text())

    def test_existing_report_is_not_overwritten_without_out(self):
        existing = self.dir / "existing.json"
        existing.write_text("keep me", encoding="utf-8")
        original = lc.default_prefix
        lc.default_prefix = lambda: self.dir / "existing"
        try:
            client = FakeClient()
            code, _, err = self.run_main(["--only", "fx-noise-daily-jobs"], client=client)
        finally:
            lc.default_prefix = original
        self.assertEqual(code, 2)
        self.assertEqual(client.calls, 0)
        self.assertEqual(existing.read_text(encoding="utf-8"), "keep me")
        self.assertIn("pass --out", err)

    def test_regrade_round_trip_gives_same_verdict_and_needs_no_endpoint(self):
        client = FakeClient([reply(NOISE_OK["fx-noise-daily-jobs"])])
        code, _, _ = self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix("src")],
                                   client=client)
        regrade_code, out, _ = self.run_main(["--regrade", str(self.dir / "src.json"),
                                              "--out", self.prefix("again")], env={})
        self.assertEqual(regrade_code, code)
        again = self.load_json("again")
        self.assertEqual(again["regraded_from"], lc.show(self.dir / "src.json"))
        self.assertEqual(again["summary"]["verdict"], self.load_json("src")["summary"]["verdict"])

    def test_regrade_refuses_changed_fixtures_without_force(self):
        client = FakeClient([reply(NOISE_OK["fx-noise-daily-jobs"])])
        self.run_main(["--only", "fx-noise-daily-jobs", "--out", self.prefix("src")], client=client)
        logs = self.dir / "logs"
        shutil.copytree(FIXTURES, logs)
        expect = json.loads((logs / "fx-noise-daily-jobs" / "expect.json").read_text())
        expect["facts"].append("(?i)never-present-anywhere")
        (logs / "fx-noise-daily-jobs" / "expect.json").write_text(json.dumps(expect))
        code, _, err = self.run_main(["--regrade", str(self.dir / "src.json"), "--logs-dir",
                                      str(logs), "--out", self.prefix("again")], env={})
        self.assertEqual(code, 2)
        self.assertIn("--force-regrade", err)
        code, _, _ = self.run_main(["--regrade", str(self.dir / "src.json"), "--logs-dir",
                                    str(logs), "--out", self.prefix("again"), "--force-regrade"],
                                   env={})
        self.assertEqual(code, 0)

    def test_dry_run_needs_no_env_and_makes_no_call(self):
        client = FakeClient()
        original = lc.default_prefix
        lc.default_prefix = lambda: self.dir / "should-not-exist"
        try:
            code, out, _ = self.run_main(["--dry-run"], client=client, env={})
        finally:
            lc.default_prefix = original
        self.assertEqual(code, 0)
        self.assertEqual(client.calls, 0)
        self.assertIn("no endpoint, no call, nothing written", out)
        self.assertEqual(out.count("] prompt "), 21)
        self.assertFalse((self.dir / "should-not-exist.json").exists())


class ConfigTest(LevelcTest):
    def test_missing_base_url_or_key_exit_2_before_any_call(self):
        for env in ({"L3LLM_API_KEY": SENTINEL_KEY},
                    {"L3LLM_BASE_URL": ENV["L3LLM_BASE_URL"]},
                    {"L3LLM_BASE_URL": ENV["L3LLM_BASE_URL"], "L3LLM_API_KEY": ""}):
            client = FakeClient()
            code, _, err = self.run_main(["--out", self.prefix()], client=client, env=env)
            self.assertEqual(code, 2)
            self.assertEqual(client.calls, 0)
            self.assertIn("L3LLM_", err)
            self.assertFalse((self.dir / "report.json").exists())
            self.assertNotIn(SENTINEL_KEY, err)

    def test_key_with_newline_or_space_is_refused_before_any_call_without_echo(self):
        for bad in (SENTINEL_KEY + "\n", "A B" + SENTINEL_KEY, SENTINEL_KEY + "\u00e9"):
            client = FakeClient()
            env = {"L3LLM_BASE_URL": ENV["L3LLM_BASE_URL"], "L3LLM_API_KEY": bad}
            code, out, err = self.run_main(["--out", self.prefix()], client=client, env=env)
            self.assertEqual(code, 2)
            self.assertEqual(client.calls, 0)
            self.assertNotIn(SENTINEL_KEY, out + err)
            self.assertFalse((self.dir / "report.json").exists())

    def test_http_non_loopback_refused_and_loopback_http_allowed(self):
        with self.assertRaises(lc.UsageError):
            lc.parse_endpoint("http://llm.example.test/v1")
        self.assertEqual(lc.parse_endpoint("http://127.0.0.1:8080/v1")[3], "/v1/chat/completions")
        self.assertEqual(lc.parse_endpoint("http://localhost:9/x")[1], "localhost")
        self.assertEqual(lc.parse_endpoint("https://llm.example.test/v1/")[3],
                         "/v1/chat/completions")
        with self.assertRaises(lc.UsageError):
            lc.parse_endpoint("ftp://llm.example.test/v1")

    def test_provider_other_than_l3llm_refused_and_model_id_charset_checked(self):
        for model in ("openai/gpt-5", "l3llm/", "l3llm/a#b", "default"):
            with self.assertRaises(lc.UsageError):
                lc.validate_args(lc.parse_args(["--model", model]))
        lc.validate_args(lc.parse_args(["--model", "l3llm/default"]))

    def test_runs_above_5_and_timeout_out_of_range_refused(self):
        for argv in (["--runs", "6"], ["--runs", "0"], ["--timeout", "5"], ["--timeout", "601"],
                     ["--max-tokens", "16385"], ["--temperature", "3"]):
            with self.assertRaises(lc.UsageError):
                lc.validate_args(lc.parse_args(argv))


class HttpClientTest(LevelcTest):
    @classmethod
    def setUpClass(cls):
        cls.seen = []
        cls.mode = "ok"

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length)
                HttpClientTest.seen.append((self.path, self.headers.get("Authorization"), body))
                mode = HttpClientTest.mode
                if mode == "hang":
                    time.sleep(5)
                    return
                if mode == "drip":
                    # status line, then one header fragment every 0.2 s for about 10 s
                    self.wfile.write(b"HTTP/1.1 200 OK\r\n")
                    self.wfile.flush()
                    for _ in range(50):
                        time.sleep(0.2)
                        try:
                            self.wfile.write(b"X-Drip: a\r\n")
                            self.wfile.flush()
                        except OSError:
                            return
                    return
                if mode == "redirect":
                    self.send_response(302)
                    self.send_header("Location", "http://127.0.0.1:1/elsewhere")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                if mode == "401echo":
                    data = f"denied for {SENTINEL_KEY}".encode()
                    self.send_response(401)
                elif mode == "nonjson":
                    data = b"<html>"
                    self.send_response(200)
                elif mode == "nochoices":
                    data = json.dumps({"model": "x"}).encode()
                    self.send_response(200)
                elif mode == "oversize":
                    data = b"x" * (lc.BODY_CAP + 100)
                    self.send_response(200)
                else:
                    data = json.dumps({"model": "stub-9",
                                       "choices": [{"message": {"content": "Nothing actionable."},
                                                    "finish_reason": "stop"}],
                                       "usage": {"total_tokens": 3}}).encode()
                    self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        super().setUp()
        HttpClientTest.mode = "ok"
        HttpClientTest.seen.clear()

    def client(self, key=SENTINEL_KEY):
        return lc.ModelClient(lc.parse_endpoint(f"http://127.0.0.1:{self.port}/v1"), key)

    def payload(self):
        return {"model": "default", "messages": [], "temperature": 0, "max_tokens": 8,
                "seed": 1, "stream": False}

    def test_client_ok_parses_content_finish_reason_model_and_usage(self):
        result = self.client().chat(self.payload(), 5)
        self.assertEqual(result.content, "Nothing actionable.")
        self.assertEqual((result.finish_reason, result.model, result.usage),
                         ("stop", "stub-9", {"total_tokens": 3}))

    def test_client_hung_server_returns_timeout_within_deadline_plus_one_socket_wait(self):
        HttpClientTest.mode = "hang"
        started = time.monotonic()
        with self.assertRaises(lc.ModelError) as ctx:
            self.client().chat(self.payload(), 1)
        self.assertEqual(ctx.exception.kind, "timeout")
        self.assertLess(time.monotonic() - started, 3.5)

    def test_client_oversize_body_is_cut_and_reported(self):
        HttpClientTest.mode = "oversize"
        with self.assertRaises(lc.ModelError) as ctx:
            self.client().chat(self.payload(), 5)
        self.assertEqual(ctx.exception.kind, "oversize")

    def test_client_non_json_and_missing_choices_are_bad_response(self):
        for mode in ("nonjson", "nochoices"):
            HttpClientTest.mode = mode
            with self.assertRaises(lc.ModelError) as ctx:
                self.client().chat(self.payload(), 5)
            self.assertEqual(ctx.exception.kind, "bad-response", mode)

    def test_client_does_not_follow_a_redirect(self):
        HttpClientTest.mode = "redirect"
        with self.assertRaises(lc.ModelError) as ctx:
            self.client().chat(self.payload(), 5)
        self.assertEqual(ctx.exception.kind, "http-302")
        self.assertEqual(len(HttpClientTest.seen), 1)

    def test_client_sends_bearer_header_and_json_body_to_chat_completions_path(self):
        self.client().chat(self.payload(), 5)
        path, auth, body = HttpClientTest.seen[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(auth, f"Bearer {SENTINEL_KEY}")
        self.assertEqual(json.loads(body)["seed"], 1)

    def test_client_error_body_with_key_is_redacted(self):
        HttpClientTest.mode = "401echo"
        with self.assertRaises(lc.ModelError) as ctx:
            self.client().chat(self.payload(), 5)
        self.assertEqual(ctx.exception.kind, "http-401")
        self.assertNotIn(SENTINEL_KEY, ctx.exception.detail)

    def test_drip_headers_are_interrupted_at_the_timeout_not_at_the_socket_wait(self):
        HttpClientTest.mode = "drip"
        started = time.monotonic()
        with self.assertRaises(lc.ModelError) as ctx:
            self.client().chat(self.payload(), 1)
        elapsed = time.monotonic() - started
        self.assertEqual(ctx.exception.kind, "timeout")
        self.assertLess(elapsed, 3.0)
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and any(
                t.name == "levelc-call" for t in threading.enumerate()):
            time.sleep(0.05)
        self.assertEqual([t.name for t in threading.enumerate() if t.name == "levelc-call"], [])

    def test_run_budget_trips_mid_call_and_stops_the_run_with_stop_reason_budget(self):
        HttpClientTest.mode = "drip"
        env = {"L3LLM_BASE_URL": f"http://127.0.0.1:{self.port}/v1", "L3LLM_API_KEY": SENTINEL_KEY}
        started = time.monotonic()
        code, _, _ = self.run_main(["--timeout", "10", "--max-seconds", "2",
                                    "--out", self.prefix()], env=env)
        elapsed = time.monotonic() - started
        self.assertEqual(code, 3)
        self.assertLess(elapsed, 5.0)
        report = self.load_json()
        self.assertEqual(report["stop_reason"], "budget")
        self.assertEqual(report["results"][0]["error"], "budget")
        self.assertEqual(report["summary"]["calls"]["skipped"], 20)
        self.assertEqual(len(HttpClientTest.seen), 1)
        self.assertFalse(report["complete"])


if __name__ == "__main__":
    unittest.main()

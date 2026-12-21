#!/usr/bin/env python3
"""Tests for tools/lab slices LB1-2 to LB1-5c and the lab helpers in tools/_lib.py.

Design: dev/lab.md. Every file lives in a temporary directory; nothing is
written to dev/lab/. No test starts a process, a VM or a container or opens a
socket: the RUN and OPEN_URL seams are replaced by recording stubs.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tools.test_lab
"""

import contextlib
import datetime
import importlib.machinery
import importlib.util
import inspect
import io
import json
import os
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _lib as lib  # noqa: E402

loader = importlib.machinery.SourceFileLoader("lab_tool", str(HERE / "lab"))
spec = importlib.util.spec_from_loader(loader.name, loader)
lab = importlib.util.module_from_spec(spec)
with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen at import")), \
        mock.patch.object(socket, "socket", side_effect=AssertionError("socket at import")):
    loader.exec_module(lab)

CARD = """---
id: {id}
title: Test card
topic: packages
type: howto
families: [all]
releases: {releases}
arch: [x86_64]
tools: [rpm]
artifacts: [live]
symptoms: [x]
verified: unverified
risk: {risk}
updated: 2026-12-01
---

# Test card

## Summary
Test.

## Details
- if x -> y.

## Commands

{confirm}
| Family | Command | Verified |
| - | - | - |
| all | `rpm  -qf /bin/sh` | man |
| debian | `dpkg -S <FILE>` | unverified |
| sles | n/a: not applicable | none |
| rhel9 | `cat /proc/sys/kernel/core_pattern` | {tag3} |

## Pitfalls
- none.

## Related
- other-card: x
"""

SCENARIO = """schema = 1
card = "{card}"
[[target]]
name = "alma9"
family = "rhel"
release = "rhel9"
image = "alma9-container"
[[target]]
name = "deb13"
family = "debian"
release = "debian13"
image = "debian13-genericcloud"
[[row]]
family = "all"
command = "{command}"
targets = ["{target}"]
kind = "{kind}"
changes_state = {changes}
kernel_dependent = {kernel}
{extra}
{checks}
"""

REGEX_CHECK = '[[row.check]]\nform = "regex"\npattern = "^bash-[0-9]"\n'
T0 = datetime.datetime(2026, 12, 6, 1, 12, 9, tzinfo=datetime.timezone.utc)
T1 = T0 + datetime.timedelta(seconds=1)


class Recorder:
    def __init__(self):
        self.calls = []

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        raise AssertionError("seam called")


class LabCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="lab-test-")
        self.root = Path(self.tmp.name)
        self.cards = self.root / "cards"
        self.results = self.root / "results"
        self.run_stub, self.url_stub = Recorder(), Recorder()
        self.which_calls = []
        self.set_signal_calls = []      # (signum, handler) of every SET_SIGNAL call
        lab.interrupt_reset()
        self.addCleanup(lab.interrupt_reset)

        def set_signal(signum, handler):
            # LB1b-10: no test installs a real handler; the old one is a marker.
            self.set_signal_calls.append((signum, handler))
            return f"old-{int(signum)}"

        def which(name):
            self.which_calls.append(name)
            return f"/usr/bin/{name}"

        patches = [mock.patch.object(lab, "RUN", self.run_stub),
                   mock.patch.object(lab, "OPEN_URL", self.url_stub),
                   mock.patch.object(lab, "CARDS_DIR", self.cards),
                   mock.patch.object(lab, "RESULTS_DIR", self.results),
                   mock.patch.object(lab, "ROOT", self.root),
                   mock.patch.object(lab, "WHICH", which),
                   mock.patch.object(lab, "KVM_ACCESS", lambda path: (True, "ok")),
                   mock.patch.object(lab, "SET_SIGNAL", set_signal),
                   mock.patch.object(lab, "FREE_BYTES", lambda path: 100 * 2 ** 30),
                   mock.patch.object(lab, "NOW", lambda: T0)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def tearDown(self):
        self.assertEqual(self.run_stub.calls, [], "RUN was called")
        self.assertEqual(self.url_stub.calls, [], "OPEN_URL was called")
        self.tmp.cleanup()

    def card(self, card_id="test-card", risk="read-only", confirm="",
             releases="[all]", tag3="unverified"):
        path = self.cards / "packages" / f"{card_id}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(CARD.format(id=card_id, risk=risk, confirm=confirm,
                                    releases=releases, tag3=tag3), encoding="utf-8")
        return lib.load_card(path)

    def scenario(self, card="test-card", command="rpm -qf /bin/sh", target="alma9",
                 kind="container", changes="false", kernel="false", extra="",
                 checks=REGEX_CHECK, topic="packages", text=None):
        path = self.root / "scenarios" / topic / f"{card}.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        if text is None:
            text = SCENARIO.format(card=card, command=command, target=target,
                                   kind=kind, changes=changes, kernel=kernel,
                                   extra=extra, checks=checks)
        path.write_text(text, encoding="utf-8")
        return path

    @contextlib.contextmanager
    def second_process(self, points, root=None):
        """LB1b-10: a second tool process runs `destroy --stale` (the stub
        PID_ALIVE of the test must call the first process alive) before and
        after every os.mkdir, os.open and os.rename of the first one. Records
        (when, call, lines of destroy_stale) in `points`."""
        real = {name: getattr(os, name) for name in ("mkdir", "open", "rename")}
        busy = []

        def scan(when, name):
            busy.append(1)
            try:
                points.append((when, name, lab.destroy_stale(root or self.root).lines))
            finally:
                busy.pop()

        def wrap(name):
            def call(*args, **kwargs):
                if busy:
                    return real[name](*args, **kwargs)
                scan("before", name)
                result = real[name](*args, **kwargs)
                scan("after", name)
                return result
            return call

        patches = [mock.patch.object(os, name, wrap(name)) for name in real]
        for patch in patches:
            patch.start()
        try:
            yield
        finally:
            for patch in patches:
                patch.stop()

    def code(self, func, *args, **kwargs):
        with self.assertRaises(lab.LabError) as ctx:
            func(*args, **kwargs)
        return ctx.exception

    def result(self, card=None, card_row=None, stdout=b"bash-5.2.26-4.el9\n",
               started=T0, checks=None, release="rhel9", family="rhel",
               name="alma9", stand_in=True, row_index=1,
               guest={"kernel": None, "os_release_id": "almalinux", "version_id": "9.4"}):
        card = card or self.card()
        card_row = card_row or lab.card_rows(card)[0]
        checks = checks if checks is not None else [
            {"form": "regex", "stream": "stdout", "pattern": "^bash-[0-9]"}]
        evaluation = lab.evaluate(checks, stdout.decode(), "", 0)
        scen = {"path": self.root / "s.toml", "sha256": "a" * 64}
        target = {"name": name, "kind": "container", "family": family,
                  "release": release, "image": "img", "image_digest": "sha256:" + "b" * 64,
                  "stand_in": stand_in, "stand_in_for": release if stand_in else None}
        step = lab.make_step(0, "command", 0, 1, stdout)
        return lab.build_result(card_id=card.id, card_row=card_row, row_index=row_index,
                                target=target,
                                started=started, finished=started + datetime.timedelta(seconds=1),
                                steps=[step], evaluation=evaluation,
                                previous_tag=card_row["tag"], scenario=scen, guest=guest)


class FingerprintTest(unittest.TestCase):
    BASE = lib.row_fingerprint("all", "`rpm -qf /bin/sh`")

    def test_golden_value(self):
        import hashlib
        expected = hashlib.sha256(b"lab-fp1\nall\nrpm -qf /bin/sh").hexdigest()
        self.assertEqual(self.BASE, expected)

    def test_equal_variants(self):
        for family, command in (("all", "rpm -qf /bin/sh"),
                                ("ALL", "`rpm -qf /bin/sh`"),
                                (" All ", "rpm  -qf\t/bin/sh "),
                                ("all", "`rpm` -qf `/bin/sh`")):
            with self.subTest(family=family, command=command):
                self.assertEqual(lib.row_fingerprint(family, command), self.BASE)

    def test_nfc(self):
        self.assertEqual(lib.row_fingerprint("all", "grep caf\u00e9"),
                         lib.row_fingerprint("all", "grep cafe\u0301"))

    def test_other_changes_differ(self):
        for family, command in (("rhel", "rpm -qf /bin/sh"),
                                ("all", "rpm -qf /bin/bash"),
                                ("all", "rpm -qf /bin/SH"),
                                ("all", "rpm -q -f /bin/sh"),
                                ("all", "rpm -qf <FILE>")):
            with self.subTest(family=family, command=command):
                self.assertNotEqual(lib.row_fingerprint(family, command), self.BASE)

    def test_command_text(self):
        self.assertEqual(lib.command_text("  `rpm  -qf /bin/sh`  "), "rpm  -qf /bin/sh")
        self.assertEqual(lib.command_text("`a` and `b`"), "a` and `b")
        self.assertEqual(lib.command_text("plain"), "plain")
        self.assertEqual(lib.normalize_command(" `a`  b\n c "), "a b c")

    def test_run_id_re(self):
        self.assertTrue(lib.RUN_ID_RE.match("20261206-3fa9c1d2"))
        for bad in ("20261206-3FA9C1D2", "2026126-3fa9c1d2", "20261206-3fa9c1d", "x"):
            self.assertFalse(lib.RUN_ID_RE.match(bad))


class ScenarioTest(LabCase):
    def test_good_scenario_and_row_lookup(self):
        card = self.card()
        scenario = lab.load_scenario(self.scenario())
        self.assertEqual(scenario["rows"][0]["timeout_s"], 60)
        pairs = lab.match_rows(scenario, card)
        self.assertEqual(pairs[0][1]["number"], 1)
        self.assertEqual(lab.render_command(pairs[0][1], {}), "rpm  -qf /bin/sh")

    def test_row_numbers_skip_na(self):
        rows = lab.card_rows(self.card())
        self.assertEqual([r["number"] for r in rows], [1, 2, 3])
        self.assertEqual(rows[2]["family"], "rhel9")

    def test_row_not_in_card_is_exit_2(self):
        card = self.card()
        scenario = lab.load_scenario(self.scenario(command="rpm -qf /bin/bash"))
        err = self.code(lab.match_rows, scenario, card)
        self.assertEqual(err.code, 2)
        self.assertIn("test-card.toml", err.message)

    def test_missing_declarations_are_exit_2(self):
        for key in ("kind", "changes_state", "kernel_dependent"):
            with self.subTest(key=key):
                text = SCENARIO.format(card="test-card", command="rpm -qf /bin/sh",
                                       target="alma9", kind="container",
                                       changes="false", kernel="false", extra="",
                                       checks=REGEX_CHECK)
                text = "\n".join(line for line in text.split("\n")
                                 if not line.startswith(key + " "))
                err = self.code(lab.load_scenario, self.scenario(text=text))
                self.assertEqual(err.code, 2)
                self.assertIn(key, err.message)
                self.assertIn("test-card.toml", err.message)

    def test_bad_toml_names_file(self):
        err = self.code(lab.load_scenario, self.scenario(text="schema = = 1"))
        self.assertEqual(err.code, 2)
        self.assertIn("test-card.toml", err.message)

    def test_name_and_folder(self):
        self.card()
        path = self.scenario()
        other = path.with_name("other-name.toml")
        path.rename(other)
        self.assertEqual(self.code(lab.load_scenario, other).code, 2)
        wrong = self.scenario(topic="vmcore")
        scenario = lab.load_scenario(wrong)
        self.assertEqual(self.code(lab.scenario_card, scenario).code, 2)

    def test_placeholder_rules(self):
        card = self.card()
        ok = self.scenario(command="dpkg -S <FILE>", target="deb13",
                           extra='placeholders = {FILE = "/bin/sh"}')
        ok_text = ok.read_text().replace('family = "all"\ncommand',
                                         'family = "debian"\ncommand')
        ok.write_text(ok_text)
        scenario = lab.load_scenario(ok)
        row, card_row = lab.match_rows(scenario, card)[0]
        self.assertEqual(lab.render_command(card_row, row["placeholders"]), "dpkg -S /bin/sh")
        bad = ok_text.replace('"/bin/sh"', '"/bin/sh; rm -rf /"')
        self.assertEqual(self.code(lab.load_scenario, self.scenario(text=bad)).code, 2)
        missing = ok_text.replace('placeholders = {FILE = "/bin/sh"}', "")
        self.assertEqual(self.code(lab.load_scenario, self.scenario(text=missing)).code, 2)

    def test_target_misfit_is_exit_2(self):
        text = self.scenario().read_text().replace('family = "all"\ncommand',
                                                   'family = "debian"\ncommand')
        self.assertEqual(self.code(lab.load_scenario, self.scenario(text=text)).code, 2)

    def test_timeout_bounds(self):
        self.assertEqual(self.code(lab.load_scenario,
                                   self.scenario(extra="timeout_s = 601")).code, 2)
        self.assertEqual(lab.load_scenario(self.scenario(extra="timeout_s = 600"))
                         ["rows"][0]["timeout_s"], 600)


class GuardTest(LabCase):
    def test_dot_star_rejected_at_load(self):
        for checks in ('[[row.check]]\nform = "regex"\npattern = ".*"\n',
                       '[[row.check]]\nform = "regex"\npattern = "^$"\n',
                       '[[row.check]]\nform = "field"\npattern = "(?P<v>[0-9]*)"\nequals = "1"\n'):
            with self.subTest(checks=checks):
                err = self.code(lab.load_scenario, self.scenario(checks=checks))
                self.assertEqual(err.code, 2)
                self.assertIn("empty string", err.message)

    def test_absent_may_match_empty(self):
        checks = REGEX_CHECK + '[[row.check]]\nform = "absent"\npattern = "error"\n'
        scenario = lab.load_scenario(self.scenario(checks=checks))
        self.assertEqual(len(scenario["rows"][0]["check"]), 2)

    def checks_of(self, checks):
        return lab.load_scenario(self.scenario(checks=checks))["rows"][0]["check"]

    def test_only_exit_code(self):
        checks = self.checks_of('[[row.check]]\nform = "exit_code"\n')
        ev = lab.evaluate(checks, "bash-5\n", "", 0)
        self.assertEqual(ev["outcome"], "pass")
        self.assertFalse(ev["guard"]["positive_check"])
        self.assertFalse(ev["tag_eligible"])
        self.assertEqual(ev["note"], lab.NO_OUTPUT_CHECK)

    def test_only_absent(self):
        checks = self.checks_of('[[row.check]]\nform = "absent"\npattern = "error"\n')
        ev = lab.evaluate(checks, "bash-5\n", "", 0)
        self.assertEqual(ev["outcome"], "pass")
        self.assertFalse(ev["tag_eligible"])
        self.assertEqual(ev["note"], lab.NO_OUTPUT_CHECK)

    def test_no_checks_must_fail_6(self):
        # Must-fail (6): the row runs, the tag stays, the report says no output check.
        checks = self.checks_of("")
        self.assertEqual(checks, [])
        ev = lab.evaluate(checks, "anything\n", "", 0)
        self.assertEqual(ev["note"], lab.NO_OUTPUT_CHECK)
        self.assertFalse(ev["guard"]["passed"])
        self.assertFalse(ev["tag_eligible"])

    def test_positive_pass_and_fail(self):
        checks = self.checks_of(REGEX_CHECK + '[[row.check]]\nform = "absent"\n'
                                'pattern = "error"\nstream = "both"\n')
        ev = lab.evaluate(checks, "bash-5.2\n", "", 0)
        self.assertTrue(ev["tag_eligible"])
        self.assertEqual(ev["checks"][0]["detail"], "line 1")
        ev = lab.evaluate(checks, "bash-5.2\n", "error: x\n", 0)
        self.assertFalse(ev["tag_eligible"])
        ev = lab.evaluate(checks, "bash-5.2\n", "", 1)
        self.assertEqual(ev["outcome"], "fail")
        self.assertFalse(ev["tag_eligible"])

    def test_field_forms(self):
        base = '[[row.check]]\nform = "field"\npattern = "^n = (?P<v>[0-9]+)$"\n'
        for test, out, ok in (('equals = "10"', "n = 10\n", True),
                              ('equals = "10"', "n = 11\n", False),
                              ("int_min = 5", "n = 4\n", False),
                              ("int_max = 5", "n = 4\n", True),
                              ('matches = "1[0-9]"', "n = 12\n", True),
                              ('matches = "1[0-9]"', "n = 120\n", False)):
            with self.subTest(test=test, out=out):
                checks = self.checks_of(base + test + "\n")
                self.assertEqual(lab.evaluate(checks, out, "", 0)["tag_eligible"], ok)

    def test_stderr_stream(self):
        checks = self.checks_of('[[row.check]]\nform = "regex"\npattern = "warn"\n'
                                'stream = "stderr"\n')
        self.assertFalse(lab.evaluate(checks, "warn\n", "", 0)["tag_eligible"])
        self.assertTrue(lab.evaluate(checks, "", "warn\n", 0)["tag_eligible"])


class ClassifierTest(LabCase):
    def step(self, **kw):
        step = {"kind": "container", "changes_state": False, "kernel_dependent": False,
                "command": "rpm -qf /bin/sh"}
        step.update(kw)
        return step

    def test_ok(self):
        self.assertIsNone(lab.classify(self.step(), self.card()))
        self.assertIsNone(lab.classify(self.step(kind="vm", command="cat /proc/x",
                                                 kernel_dependent=True), self.card()))

    def test_row1_kind_not_container_or_vm(self):
        for kind in ("host", "", "Container"):
            self.assertEqual(lab.classify(self.step(kind=kind), self.card())[0], "refused")

    def test_row2_container_changes_state(self):
        card = self.card(risk="intrusive", confirm="CONFIRM WITH HUMAN: x")
        verdict = lab.classify(self.step(changes_state=True), card)
        self.assertEqual(verdict[0], "refused")
        self.assertIn("state", verdict[1])

    def test_row3_container_kernel_dependent(self):
        verdict = lab.classify(self.step(kernel_dependent=True), self.card())
        self.assertEqual(verdict[0], "refused")
        self.assertIn("kernel", verdict[1])

    def test_row4_container_on_risky_or_confirm_card(self):
        self.assertEqual(lab.classify(self.step(), self.card(risk="intrusive"))[0], "refused")
        card = self.card(card_id="c2", confirm="CONFIRM WITH HUMAN: changes things")
        verdict = lab.classify(self.step(), card)
        self.assertEqual(verdict[0], "refused")
        self.assertIn("CONFIRM", verdict[1])

    def test_row5_lexical_backstop(self):
        card = self.card()
        for command in ("cat /proc/meminfo", "ls /sys/block", "sysctl vm.swappiness",
                        "dmesg -T", "journalctl -k -b", "systemctl status x",
                        "mount", "ulimit -c", "uname -r", "lsmod", "kill -0 1",
                        "/usr/bin/rm x", "echo a > b", "tee x"):
            with self.subTest(command=command):
                verdict = lab.classify(self.step(command=command), card)
                self.assertEqual(verdict[0], "refused")
                self.assertIn("lexical backstop", verdict[1])
        for command in ("rpm -qf /usr/lib/systemd/systemd", "rpm --qf %{NAME} -q bash",
                        "dpkg -S /bin/sh", "journalctl -b"):
            with self.subTest(command=command):
                self.assertIsNone(lab.classify(self.step(command=command), card))
        self.assertEqual(len(lab.LEXICAL_BACKSTOP), 14)

    def test_row6_changes_state_on_read_only_card(self):
        verdict = lab.classify(self.step(kind="vm", changes_state=True), self.card())
        self.assertEqual(verdict[0], "card disagreement")

    def test_must_fail_1_preflight(self):
        self.card(risk="intrusive", confirm="CONFIRM WITH HUMAN: x")
        path = self.scenario(changes="true")
        err = self.code(lab.preflight, path, self.cards)
        self.assertEqual((err.code, err.cls), (1, "refused"))

    def test_must_fail_2_preflight(self):
        self.card(risk="intrusive", confirm="CONFIRM WITH HUMAN: x")
        err = self.code(lab.preflight, self.scenario(), self.cards)
        self.assertEqual((err.code, err.cls), (1, "refused"))
        self.assertIn("CONFIRM", err.message)

    def test_preflight_disagreement_and_ok(self):
        self.card()
        err = self.code(lab.preflight, self.scenario(kind="vm", changes="true"), self.cards)
        self.assertEqual((err.code, err.cls), (1, "card disagreement"))
        _scenario, card, plan = lab.preflight(self.scenario(), self.cards)
        self.assertEqual(plan[0][1]["number"], 1)

    def test_backstop_refuses_card_text_without_placeholders(self):
        self.card()
        text = SCENARIO.format(card="test-card", command="cat /proc/sys/kernel/core_pattern",
                               target="alma9", kind="container", changes="false",
                               kernel="false", extra="", checks=REGEX_CHECK)
        text = text.replace('family = "all"\ncommand', 'family = "rhel9"\ncommand')
        err = self.code(lab.preflight, self.scenario(text=text), self.cards)
        self.assertEqual(err.cls, "refused")

    def test_placeholder_row_not_refused_by_closing_bracket(self):
        # LB3-2x: <FILE> ends in >, so the raw card text hits the backstop;
        # the rendered command (dpkg -S /bin/sh) does not, and preflight and
        # _plan both accept the row.
        self.card()
        text = SCENARIO.format(card="test-card", command="dpkg -S <FILE>",
                               target="deb13", kind="container", changes="false",
                               kernel="false", extra='placeholders = {FILE = "/bin/sh"}',
                               checks=REGEX_CHECK)
        text = text.replace('family = "all"\ncommand', 'family = "debian"\ncommand')
        path = self.scenario(text=text)
        _scenario, _card, plan = lab.preflight(path, self.cards)
        self.assertEqual(plan[0][1]["number"], 2)
        scenario = lab.load_scenario(path)
        card = lab.scenario_card(scenario, self.cards)
        pairs = lab._plan(scenario, card)
        self.assertIsNone(pairs[0].outcome)
        self.assertEqual(pairs[0].command, "dpkg -S /bin/sh")

    def test_rendered_value_that_hits_the_backstop_is_refused(self):
        # LB3-2x: values are checked too; FILE = "rm" renders to
        # `dpkg -S rm`, which the backstop must still refuse.
        self.card()
        text = SCENARIO.format(card="test-card", command="dpkg -S <FILE>",
                               target="deb13", kind="container", changes="false",
                               kernel="false", extra='placeholders = {FILE = "rm"}',
                               checks=REGEX_CHECK)
        text = text.replace('family = "all"\ncommand', 'family = "debian"\ncommand')
        err = self.code(lab.preflight, self.scenario(text=text), self.cards)
        self.assertEqual((err.code, err.cls), (1, "refused"))
        self.assertIn("lexical backstop", err.message)
        self.assertIn("rm", err.message)

    def test_claim_placeholder_without_value_fails_preflight(self):
        # LB3-2x: preflight renders, so a claim command with an unfilled
        # placeholder is a scenario bug before anything runs (previously the
        # runtime plan caught it).
        self.card()
        text = ("schema = 1\ncard = \"test-card\"\n"
                "[[target]]\nname = \"deb13\"\nfamily = \"debian\"\nrelease = \"debian13\"\n"
                "image = \"debian13-genericcloud\"\n"
                "[[claim]]\nstatement = \"x\"\ncommand = \"cat <F>\"\n"
                "targets = [\"deb13\"]\nkind = \"container\"\nchanges_state = false\n"
                "kernel_dependent = false\n")
        err = self.code(lab.preflight, self.scenario(text=text), self.cards)
        self.assertEqual((err.code, err.cls), (1, "scenario bug"))
        self.assertIn("placeholder", err.message)


class ResultTest(LabCase):
    def test_built_result_passes_schema(self):
        result = self.result()
        self.assertEqual(lab.check_result(result), [])
        self.assertRegex(result["run_id"], r"^20261206-[0-9a-f]{8}$")
        self.assertTrue(result["tag_eligible"])
        self.assertEqual(result["previous_tag"], "man")
        path = lab.write_result(result, self.results)
        self.assertEqual(lib.load_lab_result(result["run_id"], self.results), result)
        self.assertEqual(path.name, result["run_id"] + ".json")

    def test_firmware_field(self):
        # LB1b-8: optional (older results lack it); strict values; a
        # container (the helper's target kind) names no firmware.
        result = self.result()
        self.assertIn("firmware", result)
        self.assertIsNone(result["firmware"])
        del result["firmware"]
        self.assertEqual(lab.check_result(result), [])
        vm = self.result()
        vm["target"]["kind"] = "vm"
        for good in ("bios", "uefi:ovmf-x86_64-4m.bin", None):
            with self.subTest(good=good):
                vm["firmware"] = good
                self.assertEqual(lab.check_result(vm), [])
        for bad in ("BIOS", "uefi:", "uefi:a/b", "uefi:x\n", "bios\n", "uefi:" + "a" * 81, 1,
                    True, ["bios"]):
            with self.subTest(bad=bad):
                vm["firmware"] = bad
                self.assertTrue(any("firmware" in e for e in lab.check_result(vm)))
        result["firmware"] = "bios"
        self.assertIn("only a vm result names a firmware", lab.check_result(result))

    def test_run_id_deterministic(self):
        self.assertEqual(self.result()["run_id"], self.result()["run_id"])
        self.assertNotEqual(self.result()["run_id"],
                            self.result(started=T0 + datetime.timedelta(seconds=1))["run_id"])

    def test_run_id_differs_by_row_index(self):
        # N18-M1: two scenario rows of one fingerprint that start in the same
        # second differ only by their row index; they must keep distinct ids
        # (N17 lost three records to the collision this prevents).
        first, second = self.result(row_index=1), self.result(row_index=2)
        self.assertEqual(first["row"], second["row"])
        self.assertEqual(first["target"], second["target"])
        self.assertEqual((first["scenario"], first["started"]),
                         (second["scenario"], second["started"]))
        self.assertNotEqual(first["run_id"], second["run_id"])

    def test_run_id_stable_for_one_row_index(self):
        # the id stays a pure function of its inputs: the same full set
        # including the row index yields the same id, over and over.
        ids = {self.result(row_index=3)["run_id"] for _ in range(3)}
        self.assertEqual(len(ids), 1)

    def test_overwrite_refused(self):
        result = self.result()
        path = lab.write_result(result, self.results)
        before = path.read_bytes()
        err = self.code(lab.write_result, result, self.results)
        self.assertEqual(err.code, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_size_cap(self):
        result = self.result()
        result["checks"] = [dict(result["checks"][0], detail="x" * 500) for _ in range(40)]
        self.assertEqual(lab.check_result(result), [])
        err = self.code(lab.write_result, result, self.results)
        self.assertEqual(err.code, 3)
        self.assertFalse((self.results / f"{result['run_id']}.json").exists())

    def test_excerpt_cut_and_masked(self):
        step = lab.make_step(0, "command", 0, 1,
                             b"password=hunter2 token=abc\x1b[31m" + "\u00e9".encode() * 600)
        self.assertLessEqual(len(step["excerpt"].encode()), 512)
        self.assertNotIn("hunter2", step["excerpt"])
        self.assertNotIn("abc", step["excerpt"])
        self.assertNotIn("\x1b", step["excerpt"])
        big = lab.make_step(0, "command", 0, 1, b"a" * (70 * 1024))
        self.assertTrue(big["truncated"])
        self.assertEqual(big["stdout_bytes"], 64 * 1024)

    def test_schema_errors(self):
        result = self.result()
        for key, value in (("schema", 2), ("mode", "auto"), ("outcome", "ok"),
                           ("previous_tag", "x"), ("tag_eligible", "yes"),
                           ("started", "yesterday")):
            with self.subTest(key=key):
                bad = dict(result, **{key: value})
                self.assertTrue(lab.check_result(bad))
        bad = json.loads(json.dumps(result))
        bad["row"]["command"] = "rpm -qf /bin/bash"
        self.assertTrue(lab.check_result(bad))

    def test_load_lab_result_errors(self):
        self.results.mkdir()
        for run_id, content in (("20261206-00000001", None),
                                ("20261206-00000002", "{not json"),
                                ("20261206-00000003", json.dumps({"schema": 1}))):
            if content is not None:
                (self.results / f"{run_id}.json").write_text(content)
            with self.subTest(run_id=run_id):
                with self.assertRaises(lib.LabResultError) as ctx:
                    lib.load_lab_result(run_id, self.results)
                self.assertIn(run_id, str(ctx.exception))
        with self.assertRaises(lib.LabResultError):
            lib.load_lab_result("../etc/passwd", self.results)
        result = self.result()
        (self.results / "20261206-00000004.json").write_text(json.dumps(result))
        with self.assertRaises(lib.LabResultError) as ctx:
            lib.load_lab_result("20261206-00000004", self.results)
        self.assertIn("file name", str(ctx.exception))


class VerifyTest(LabCase):
    def verify(self, *argv):
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lab.main(["verify", "--results-dir", str(self.results),
                             "--cards-dir", str(self.cards), *argv])
        return code, out.getvalue() + err.getvalue()

    def test_good(self):
        result = self.result()
        lab.write_result(result, self.results)
        code, out = self.verify(result["run_id"])
        self.assertEqual(code, 0, out)
        code, out = self.verify("--all")
        self.assertEqual(code, 0, out)
        self.assertIn("1 result(s), 0 problem(s)", out)

    def test_older_result_without_firmware_verifies(self):
        result = self.result()
        del result["firmware"]
        lab.write_result(result, self.results)
        code, out = self.verify(result["run_id"])
        self.assertEqual(code, 0, out)
        self.assertNotIn("firmware", (self.results / f"{result['run_id']}.json").read_text())

    def test_must_fail_5_changed_command_cell(self):
        card = self.card()
        result = self.result(card=card)
        lab.write_result(result, self.results)
        text = card.path.read_text().replace("`rpm  -qf /bin/sh`", "`rpm -qf /bin/bash`")
        card.path.write_text(text)
        code, out = self.verify(result["run_id"])
        self.assertEqual(code, 1)
        self.assertIn("fingerprint", out)
        # Backticks and spacing alone do not change the fingerprint.
        text = text.replace("`rpm -qf /bin/bash`", "rpm -qf   `/bin/sh`")
        card.path.write_text(text)
        self.assertEqual(self.verify(result["run_id"])[0], 0)

    def test_name_and_size_problems(self):
        result = self.result()
        self.results.mkdir()
        (self.results / "20261206-00000000.json").write_bytes(lab.serialize(result))
        self.assertEqual(self.verify("20261206-00000000")[0], 1)
        big = self.results / "20261206-00000009.json"
        big.write_bytes(b" " * (16 * 1024 + 1))
        code, out = self.verify("20261206-00000009")
        self.assertEqual(code, 1)
        self.assertIn("cap", out)
        self.assertEqual(self.verify("20261206-0000000a")[0], 1)  # missing

    def test_stand_in_listed(self):
        card = self.card(tag3="lab")
        row = lab.card_rows(card)[2]
        result = self.result(card=card, card_row=row,
                             stdout=b"|/usr/lib/systemd/systemd-coredump\n",
                             checks=[{"form": "regex", "stream": "stdout",
                                      "pattern": "^[|]"}])
        lab.write_result(result, self.results)
        code, out = self.verify(result["run_id"])
        self.assertEqual(code, 0, out)
        self.assertIn("stand-in:", out)

    def test_usage(self):
        self.assertEqual(self.verify()[0], 2)
        self.assertEqual(self.verify("--bases")[0], 0)   # no protected.txt: nothing to check

    def test_no_process_or_socket(self):
        result = self.result()
        lab.write_result(result, self.results)
        self.card()
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen")), \
                mock.patch.object(socket, "socket", side_effect=AssertionError("socket")):
            self.assertEqual(self.verify("--all")[0], 0)
            lab.preflight(self.scenario(), self.cards)
            with contextlib.redirect_stderr(io.StringIO()), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(lab.main(["doctor"]), 0)


IMAGE_ROW = ("image | alma9-genericcloud | rhel | rhel9 | "
             "https://repo.example.org/alma/9/alma9.qcow2 | "
             "sums:https://repo.example.org/alma/9/CHECKSUM:alma9.qcow2 | "
             "3072 | yes | {approved}")
PACKAGE_ROW = "package | pciutils | rhel | - | distro | none:distro repository | 20 | no | {approved}"
GIB = 2 ** 30


class LabFilesCase(LabCase):
    def setUp(self):
        super().setUp()
        self.paths = lab.lab_paths(self.root)
        self.paths.lab.mkdir(parents=True)

    def write_sources(self, *rows, header="# test sources\n\n"):
        data = header + "".join(row + "\n" for row in rows)
        self.paths.sources.write_text(data, encoding="utf-8")

    def write_approvals(self, *lines):
        self.paths.approvals.write_text("".join(l + "\n" for l in lines), encoding="utf-8")

    def tree(self):
        out = {}
        for path in sorted(self.root.rglob("*")):
            key = path.relative_to(self.root).as_posix()
            out[key] = (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else None
        return out


class SourcesTest(LabFilesCase):
    def test_good_rows(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="no"),
                           "image | deb13-oci | debian | debian13 | "
                           "oci://docker.io/library/debian:13 | none:registry digest logged | "
                           "200 | no | no",
                           "image | sles16-registered | sles | sles16 | manual:sles16.qcow2 | "
                           "sha256:" + "a" * 64 + " | 4096 | no | yes")
        rows = lab.load_sources(self.paths.sources)
        self.assertEqual(sorted(rows), ["image:alma9-genericcloud", "image:deb13-oci",
                                        "image:sles16-registered", "package:rhel:pciutils"])
        alma = rows["image:alma9-genericcloud"]
        self.assertEqual((alma["max_mib"], alma["stand_in"], alma["approved"], alma["line"]),
                         (3072, True, True, 3))
        self.assertFalse(rows["package:rhel:pciutils"]["approved"])

    def test_missing_file_and_comments_only(self):
        self.assertEqual(lab.load_sources(self.paths.sources), {})
        self.write_sources(header="# only\n   # comments\n\n")
        self.assertEqual(lab.load_sources(self.paths.sources), {})

    def test_repo_sources_file_has_the_approved_rows(self):
        rows = lab.load_sources(HERE.parent / "dev" / "lab" / "sources.txt")
        self.assertEqual(len(rows), 34)
        self.assertEqual(set(rows), {
            "image:debian13-genericcloud", "image:alma9-genericcloud",
            "image:debian13-container", "image:alma9-container",
            "image:sles15sp7-devtools", "image:sles15sp7-lg",
            "image:sles16-minimal-cloud",
            "image:sles16-lg",
            "package:debian:gcc", "package:debian:libc6-dev", "package:debian:gdb", "package:debian:elfutils",
            "package:debian:strace", "package:debian:valgrind", "package:debian:binutils",
            "package:debian:psmisc", "package:debian:systemd-coredump",
            "package:rhel:gcc", "package:rhel:libasan", "package:rhel:gdb", "package:rhel:elfutils",
            "package:rhel:strace", "package:rhel:valgrind", "package:rhel:binutils",
            "package:rhel:psmisc",
            "package:sles:gcc", "package:sles:binutils", "package:sles:gdb", "package:sles:elfutils", "package:sles:strace",
            "package:sles:psmisc", "package:sles:valgrind",
            "package:sles:systemd-coredump", "package:sles:zypper-log",
        })
        for row in rows.values():
            self.assertTrue(row["approved"])

    def test_each_rule_names_file_and_line(self):
        img = IMAGE_ROW.format(approved="yes").split(" | ")
        pkg = PACKAGE_ROW.format(approved="yes").split(" | ")

        def swap(base, index, value):
            fields = list(base)
            fields[index] = value
            return " | ".join(fields)

        cases = [
            ("field count", " | ".join(img[:8])),
            ("kind", swap(img, 0, "disk")),
            ("image name", swap(img, 1, "Alma9")),
            ("image name", swap(img, 1, "-alma")),
            ("package name", swap(pkg, 1, "pci utils")),
            ("family", swap(img, 2, "ubuntu")),
            ("release unknown", swap(img, 3, "rhel7")),
            ("release of other family", swap(img, 3, "debian13")),
            ("package release", swap(pkg, 3, "rhel9")),
            ("package locator", swap(pkg, 4, "https://example.org/x.rpm")),
            ("image locator distro", swap(img, 4, "distro")),
            ("http", swap(img, 4, "http://example.org/a.qcow2")),
            ("credentials in url", swap(img, 4, "https://u:p@example.org/a.qcow2")),
            ("oci without tag", swap(img, 4, "oci://docker.io/library/debian")),
            ("manual path", swap(img, 4, "manual:../x.qcow2")),
            ("manual empty", swap(img, 4, "manual:")),
            ("sha256 short", swap(img, 5, "sha256:abc")),
            ("sha512 short", swap(img, 5, "sha512:" + "a" * 64)),
            ("sums http", swap(img, 5, "sums:http://example.org/SUMS:a.qcow2")),
            ("sums no file", swap(img, 5, "sums:https://example.org/SUMS")),
            ("none empty", swap(img, 5, "none:")),
            ("digest form", swap(img, 5, "md5:abc")),
            ("max_mib text", swap(img, 6, "big")),
            ("max_mib zero", swap(img, 6, "0")),
            ("stand_in", swap(img, 7, "maybe")),
            ("approved", swap(img, 8, "Yes")),
        ]
        for label, line in cases:
            with self.subTest(label=label):
                self.write_sources(line)
                err = self.code(lab.load_sources, self.paths.sources)
                self.assertEqual(err.code, 2)
                self.assertIn("sources.txt:3:", err.message)

    def test_duplicate_item(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="no"),
                           IMAGE_ROW.format(approved="no"))
        err = self.code(lab.load_sources, self.paths.sources)
        self.assertEqual(err.code, 2)
        self.assertIn("sources.txt:5:", err.message)
        self.assertIn("duplicate item image:alma9-genericcloud", err.message)
        # The same package name in another family is another item.
        self.write_sources(PACKAGE_ROW.format(approved="no"),
                           PACKAGE_ROW.format(approved="no").replace("| rhel |", "| sles |"))
        self.assertEqual(len(lab.load_sources(self.paths.sources)), 2)

    def test_crlf_and_utf8(self):
        self.paths.sources.write_bytes(b"# x\r\n")
        err = self.code(lab.load_sources, self.paths.sources)
        self.assertEqual(err.code, 2)
        self.assertIn("sources.txt:1:", err.message)
        self.paths.sources.write_bytes(b"# ok\n# \xff\n")
        err = self.code(lab.load_sources, self.paths.sources)
        self.assertIn("sources.txt:2:", err.message)


class ApprovalTest(LabFilesCase):
    ITEM = "image:alma9-genericcloud"
    SCEN = "dev/lab/scenarios/packages/test-card.toml"

    def allowed(self, approved, *answers):
        if approved is None:  # no row for the item
            self.write_sources(PACKAGE_ROW.format(approved="yes"))
        else:
            self.write_sources(IMAGE_ROW.format(approved=approved))
        rows = lab.load_sources(self.paths.sources)
        self.write_approvals(*answers)
        return lab.is_allowed(self.ITEM, rows, lab.load_approvals(self.paths.approvals))

    def test_truth_table(self):
        item = self.ITEM
        self.assertTrue(self.allowed("yes"))
        self.assertFalse(self.allowed("no"))
        self.assertFalse(self.allowed("yes", f"denied  {item}  2026-12-05"))
        self.assertTrue(self.allowed("no", f"approved  {item}  2026-12-05"))
        self.assertFalse(self.allowed(None, f"approved  {item}  2026-12-05"))  # no row
        # The latest line wins.
        self.assertTrue(self.allowed("yes", f"denied  {item}  2026-12-05",
                                     f"approved  {item}  2026-12-06"))
        self.assertFalse(self.allowed("no", f"approved  {item}  2026-12-05",
                                      f"denied  {item}  2026-12-06"))
        # An answer for another item does not count.
        self.assertFalse(self.allowed("no", "approved  image:other  2026-12-05"))

    def test_malformed_approvals(self):
        item = self.ITEM
        for line in (f"approved {item} 2026-12-05", f"approve  {item}  2026-12-05",
                     f"approved  {item}  2026-13-01", f"approved  {item}  05.12.2026",
                     "approved  alma9  2026-12-05", f"approved  {item}  2026-12-05 ",
                     f"approved  {item}"):
            with self.subTest(line=line):
                self.write_approvals("# answers", line)
                err = self.code(lab.load_approvals, self.paths.approvals)
                self.assertEqual(err.code, 2)
                self.assertIn("approvals.txt:2:", err.message)

    def test_allowed_item_writes_nothing(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"))
        before = self.tree()
        row = lab.require_item(self.ITEM, self.root / self.SCEN)
        self.assertEqual(row["item"], self.ITEM)
        self.assertEqual(self.tree(), before)

    def test_must_fail_3_unlisted_source(self):
        self.write_sources(PACKAGE_ROW.format(approved="yes"))
        sources_before = self.paths.sources.read_bytes()
        err = self.code(lab.require_item, "image:debian13-genericcloud", self.root / self.SCEN)
        self.assertEqual(err.code, 4)
        self.assertIsInstance(err, lab.ApprovalStop)
        lines = self.paths.requests.read_text().splitlines()
        self.assertEqual(lines, [f"request  image:debian13-genericcloud  2026-12-06  "
                                 f"{self.SCEN}  -  add a row with approved no"])
        self.assertEqual(self.paths.sources.read_bytes(), sources_before)
        self.assertFalse(self.paths.approvals.exists())
        self.assertEqual(self.url_stub.calls, [])

    def test_must_fail_7_approval_missing(self):
        self.write_sources(IMAGE_ROW.format(approved="no"))
        self.write_approvals("# human answers", "denied  package:rhel:pciutils  2026-12-01")
        approvals_before = self.paths.approvals.read_bytes()
        sources_before = self.paths.sources.read_bytes()
        err = self.code(lab.require_item, self.ITEM, self.SCEN)
        self.assertEqual(err.code, 4)
        self.assertEqual(err.message, f"STOP  {self.SCEN}  needs approval: {self.ITEM}")
        self.assertEqual(self.paths.approvals.read_bytes(), approvals_before)
        self.assertEqual(self.paths.sources.read_bytes(), sources_before)
        self.assertEqual(self.paths.requests.read_text(),
                         f"request  {self.ITEM}  2026-12-06  {self.SCEN}  "
                         "https://repo.example.org/alma/9/alma9.qcow2\n")

    def test_requests_append_only(self):
        self.paths.requests.write_bytes(b"request  image:x  2026-12-01  a.toml  -")
        for _ in range(2):
            self.code(lab.require_item, self.ITEM, self.SCEN)
        lines = self.paths.requests.read_text().split("\n")
        self.assertEqual(lines[0], "request  image:x  2026-12-01  a.toml  -")
        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[-1], "")

    def test_bad_item_or_scenario_is_exit_2(self):
        self.assertEqual(self.code(lab.require_item, "alma9", self.SCEN).code, 2)
        self.assertEqual(self.code(lab.require_item, self.ITEM, "a b.toml").code, 2)
        self.assertEqual(self.code(lab.require_item, self.ITEM, "a\n.toml").code, 2)
        self.assertFalse(self.paths.requests.exists())

    def test_main_returns_4_for_approval_stop(self):
        with mock.patch.object(lab, "cmd_doctor",
                               lambda args: lab.require_item(self.ITEM, self.SCEN)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(lab.main(["doctor"]), 4)
        self.assertIn("needs approval: " + self.ITEM, err.getvalue())


class CapTest(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(lab.CACHE_CAP_BYTES, 20 * GIB)
        self.assertEqual(lab.FREE_DISK_FLOOR_BYTES, 20 * GIB)
        self.assertEqual(lab.SCENARIO_MAX_S, 1800)
        self.assertEqual((lab.TIMEOUT_DEFAULT_S, lab.TIMEOUT_MAX_S), (60, 600))
        self.assertEqual(lab.RUN_MAX_HOURS_DEFAULT, 8)
        self.assertEqual(lab.OVERLAY_CAP_BYTES, 4 * GIB)
        self.assertEqual((lab.CONSOLE_LIVE_MAX_BYTES, lab.CONSOLE_KEEP_BYTES),
                         (16 * 2 ** 20, 256 * 1024))
        self.assertEqual(lab.STEP_READ_MAX_BYTES, 64 * 1024)
        self.assertEqual(lab.RESULT_MAX_BYTES, 16 * 1024)
        self.assertEqual(lab.IMAGE_MAX_MIB_DEFAULT, 3072)

    def test_scenario_time(self):
        self.assertFalse(lab.scenario_over_time(1800))
        self.assertTrue(lab.scenario_over_time(1801))
        self.assertEqual(lab.exceeded_cap(scenario_s=1801).name, "scenario time")

    def test_step_timeout_clamp(self):
        self.assertEqual(lab.clamp_timeout(), 60)
        self.assertEqual(lab.clamp_timeout(0), 1)
        self.assertEqual(lab.clamp_timeout(-5), 1)
        self.assertEqual(lab.clamp_timeout(900), 600)
        self.assertEqual(lab.clamp_timeout(120), 120)
        self.assertTrue(lab.step_over_time(61))
        self.assertFalse(lab.step_over_time(61, 120))
        self.assertTrue(lab.step_over_time(601, 9999))
        self.assertEqual(lab.exceeded_cap(step_s=61).name, "step timeout")

    def test_run_hours(self):
        self.assertFalse(lab.run_over_time(8 * 3600))
        self.assertTrue(lab.run_over_time(8 * 3600 + 1))
        self.assertFalse(lab.run_over_time(9 * 3600, max_hours=10))
        self.assertEqual(lab.exceeded_cap(run_s=3601, max_hours=1).scope, "run")

    def test_cache(self):
        self.assertFalse(lab.cache_over_cap(20 * GIB))
        self.assertTrue(lab.cache_over_cap(20 * GIB + 1))
        cap = lab.exceeded_cap(cache_bytes=21 * GIB)
        self.assertEqual((cap.name, cap.scope), ("cache", "run"))
        with self.assertRaises(lab.LabError) as ctx:
            lab.check_caps(cache_bytes=21 * GIB)
        self.assertEqual(ctx.exception.code, 3)
        self.assertIn("budget:", ctx.exception.message)

    def test_image(self):
        self.assertFalse(lab.image_over_cap(3072 * 2 ** 20))
        self.assertTrue(lab.image_over_cap(3072 * 2 ** 20 + 1))
        self.assertFalse(lab.image_over_cap(4000 * 2 ** 20, max_mib=4096))
        self.assertEqual(lab.exceeded_cap(image_bytes=11 * 2 ** 20, max_mib=10).name, "image")

    def test_overlay(self):
        self.assertFalse(lab.overlay_over_cap(4 * GIB))
        self.assertTrue(lab.overlay_over_cap(4 * GIB + 1))
        self.assertEqual(lab.exceeded_cap(overlay_bytes=5 * GIB).scope, "scenario")

    def test_check_caps_raises_the_stop_of_the_cap(self):
        with self.assertRaises(lab.BudgetStop) as ctx:
            lab.check_caps(free_bytes=GIB)
        self.assertEqual((ctx.exception.code, ctx.exception.cls), (3, "environment"))
        self.assertIn("budget: free disk", ctx.exception.message)
        with self.assertRaises(lab.OverlayCapStop) as ctx:
            lab.check_caps(overlay_bytes=5 * GIB)
        self.assertEqual((ctx.exception.code, ctx.exception.cls, ctx.exception.reason),
                         (1, "environment", "overlay cap"))
        with self.assertRaises(lab.LabError) as ctx:        # another scenario cap: as before
            lab.check_caps(scenario_s=1801)
        self.assertEqual(ctx.exception.code, 3)
        self.assertNotIsInstance(ctx.exception, (lab.BudgetStop, lab.OverlayCapStop))
        with self.assertRaises(lab.BudgetStop):             # whole-run caps come first
            lab.check_caps(free_bytes=GIB, overlay_bytes=5 * GIB)
        self.assertIsNone(lab.check_caps(free_bytes=50 * GIB, overlay_bytes=4 * GIB))

    def test_read_cap_constants(self):
        self.assertEqual((lab.STEP_READ_MAX_BYTES, lab.TOOL_READ_MAX_BYTES,
                          lab.RUN_CEILING_BYTES), (64 * 1024, 2 ** 20, 64 * 2 ** 20))

    def test_console(self):
        self.assertFalse(lab.console_over_cap(16 * 2 ** 20))
        self.assertTrue(lab.console_over_cap(16 * 2 ** 20 + 1))
        data = b"a" * 1000 + b"b" * (256 * 1024)
        self.assertEqual(lab.console_tail(data), b"b" * (256 * 1024))
        self.assertEqual(lab.console_tail(b"short"), b"short")

    def test_step_output_and_result(self):
        self.assertFalse(lab.result_over_cap(16 * 1024))
        self.assertTrue(lab.result_over_cap(16 * 1024 + 1))
        self.assertEqual(lab.exceeded_cap(result_bytes=20000).name, "result")
        step = lab.make_step(0, "command", 0, 1, b"x" * (64 * 1024 + 1))
        self.assertTrue(step["truncated"])

    def test_free_disk(self):
        self.assertFalse(lab.free_disk_low(20 * GIB))
        self.assertTrue(lab.free_disk_low(20 * GIB - 1))
        self.assertEqual(lab.exceeded_cap(free_bytes=GIB).name, "free disk")

    def test_none_and_order(self):
        self.assertIsNone(lab.exceeded_cap())
        self.assertIsNone(lab.exceeded_cap(free_bytes=50 * GIB, cache_bytes=GIB, run_s=10,
                                           scenario_s=10, step_s=10, overlay_bytes=GIB,
                                           result_bytes=100, image_bytes=2 ** 20))
        self.assertIsNone(lab.check_caps(free_bytes=50 * GIB))
        # Whole-run caps come before scenario caps.
        self.assertEqual(lab.exceeded_cap(free_bytes=GIB, overlay_bytes=5 * GIB).name,
                         "free disk")


class DoctorTest(LabFilesCase):
    def doctor(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lab.main(["doctor", *argv])
        return code, out.getvalue() + err.getvalue()

    def assert_writes_nothing(self, *argv):
        before = self.tree()
        result = self.doctor(*argv)
        self.assertEqual(self.tree(), before)
        return result

    def test_all_present(self):
        code, out = self.assert_writes_nothing()
        self.assertEqual(code, 0, out)
        for tool in lab.REQUIRED_TOOLS + ("podman",):
            self.assertIn(f"ok      tool {tool}", out)
        self.assertIn("not needed: libvirt, cloud-localds, genisoimage, "
                      "UEFI firmware for BIOS images", out)
        self.assertIn("0 required item(s) missing", out)
        self.assertEqual(self.which_calls, list(lab.REQUIRED_TOOLS) + ["podman"])

    def test_missing_tools(self):
        absent = {"qemu-img", "xorriso"}
        with mock.patch.object(lab, "WHICH",
                               lambda name: None if name in absent else "/usr/bin/" + name):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 1)
        self.assertIn("MISSING tool qemu-img not found", out)
        self.assertIn("MISSING tool xorriso not found", out)
        self.assertIn("2 required item(s) missing", out)

    def test_podman_only_for_containers(self):
        with mock.patch.object(lab, "WHICH",
                               lambda name: None if name == "podman" else "/usr/bin/" + name):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 0)
        self.assertIn("note    tool podman not found (needed only for container targets)", out)

    def test_kvm(self):
        seen = []

        def denied(path):
            seen.append(path)
            return False, "missing or not readable and writable by this user"
        with mock.patch.object(lab, "KVM_ACCESS", denied):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 1)
        self.assertEqual(seen, ["/dev/kvm"])
        self.assertIn("MISSING kvm: /dev/kvm missing or not readable", out)

    def test_python_version(self):
        with mock.patch.object(lab, "PYTHON_VERSION", (3, 10, 4)):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 1)
        self.assertIn("MISSING python 3.10.4 (needs 3.11 or newer)", out)

    def test_free_disk_and_cache(self):
        with mock.patch.object(lab, "FREE_BYTES", lambda path: 20 * GIB - 1):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 1)
        self.assertIn("MISSING free disk", out)
        seen = []
        with mock.patch.object(lab, "DIR_BYTES", lambda path: seen.append(path) or 21 * GIB):
            code, out = self.assert_writes_nothing()
        self.assertEqual(code, 1)
        self.assertIn("MISSING cache", out)
        self.assertEqual(seen, [self.root / "dev" / "cache" / "lab"])

    def test_free_bytes_asks_an_existing_folder(self):
        seen = []
        with mock.patch.object(lab, "FREE_BYTES", lambda path: seen.append(path) or 50 * GIB):
            self.doctor()
        self.assertTrue(seen[0].exists())
        self.assertTrue(lib.is_inside(self.root, seen[0]))

    def protect(self, kind="plain"):
        base = self.paths.cache / "bases" / "b.qcow2"
        base.parent.mkdir(parents=True, exist_ok=True)
        base.unlink(missing_ok=True)
        base.write_bytes(b"qcow2 data")
        base.chmod(0o444)
        info = base.stat()
        digest = lab.sha256_hex(b"qcow2 data")
        self.paths.protected.write_text(
            f"dev/cache/lab/bases/b.qcow2  {info.st_size}  {info.st_mtime_ns}  "
            f"{info.st_ino}  {digest}  {kind}\n")
        return base, info

    def rewrite(self, base, data, info=None):
        base.chmod(0o644)
        base.write_bytes(data)
        if info is not None:
            os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns))
        base.chmod(0o444)

    def test_protected_entries(self):
        base, info = self.protect()
        code, out = self.assert_writes_nothing("--deep")
        self.assertEqual(code, 0, out)
        self.assertIn("protected: 1 entry match (size, mtime, inode and sha256)", out)
        # Same size and mtime, other content: only --deep sees it.
        self.rewrite(base, b"QCOW2 DATA", info)
        self.assertEqual(self.doctor()[0], 0)
        code, out = self.assert_writes_nothing("--deep")
        self.assertEqual(code, 1)
        self.assertIn("sha256 differs", out)
        self.rewrite(base, b"longer qcow2 data")
        code, out = self.doctor()
        self.assertEqual(code, 1)
        self.assertIn("MISSING protected: dev/cache/lab/bases/b.qcow2: size", out)
        base.unlink()
        self.assertIn("b.qcow2: missing", self.doctor()[1])

    def test_protected_mtime_inode_mode_and_symlink(self):
        base, info = self.protect()
        os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns + 1))
        self.assertIn("mtime_ns", self.doctor()[1])
        os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns))
        self.assertEqual(self.doctor()[0], 0)
        # Same size, mtime and bytes but another inode: a copy put in its place.
        copy = base.with_name("copy")
        copy.write_bytes(b"qcow2 data")
        os.utime(copy, ns=(info.st_atime_ns, info.st_mtime_ns))
        os.replace(copy, base)
        code, out = self.doctor()
        self.assertEqual(code, 1)
        self.assertIn("inode", out)
        # A writable protected file is reported.
        base, info = self.protect()
        base.chmod(0o644)
        self.assertIn("write bit", self.doctor()[1])
        # A symbolic link in place of the file is not the file.
        other = base.with_name("other")
        other.write_bytes(b"qcow2 data")
        base.unlink()
        base.symlink_to(other)
        self.assertIn("symbolic link", self.doctor()[1])

    def test_protected_malformed(self):
        self.protect()
        self.paths.protected.write_text("b.qcow2  10  x  y  plain\n")
        code, out = self.doctor()
        self.assertEqual(code, 2)
        self.assertIn("protected.txt:1:", out)

    def test_protected_old_five_field_line_is_exit_2(self):
        self.protect()
        self.paths.protected.write_text(f"b.qcow2  10  20  {'a' * 64}  plain\n")
        code, out = self.doctor()
        self.assertEqual(code, 2)
        self.assertIn("protected.txt:1:", out)
        self.assertIn("<inode>", out)

    def test_uefi_sentence(self):
        self.paths.cache.mkdir(parents=True)
        self.paths.uefi.write_text("# images\nsles16-registered\n")
        code, out = self.assert_writes_nothing()
        self.assertEqual(code, 0)
        self.assertIn("UEFI firmware (edk2-ovmf) is required for image sles16-registered; "
                      "the human decides", out)

    def test_uefi_firmware_file_line(self):
        fw = lab.UEFI_FIRMWARE_CANDIDATES[0]
        for found, text in ((fw, f"note    UEFI firmware file: {fw}"),
                            (None, "note    UEFI firmware file: not found")):
            with self.subTest(found=found), \
                    mock.patch.object(lab, "FIND_UEFI_FIRMWARE", lambda found=found: found):
                code, out = self.assert_writes_nothing()
                self.assertEqual(code, 0, out)       # information only
                self.assertIn(text, out)

    def test_help(self):
        for argv in (["--help"], ["doctor", "--help"]):
            with self.subTest(argv=argv):
                out = io.StringIO()
                with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as ctx:
                    lab.main(argv)
                self.assertEqual(ctx.exception.code, 0)
                self.assertIn("usage:", out.getvalue())


DATA = b"qcow2 image bytes\n" * 100
DATA_SHA256 = lab.sha256_hex(DATA)
ALMA_URL = "https://repo.example.org/alma/9/alma9.qcow2"
SUMS_URL = "https://repo.example.org/alma/9/CHECKSUM"
DEB_URL = "https://cloud.example.org/debian/13/debian-13.qcow2"
OCI_REF = "docker.io/library/debian:13"
OCI_DIGEST = "sha256:" + "c" * 64


def https_row(name="alma9-genericcloud", url=ALMA_URL, digest="sha256:" + DATA_SHA256,
              max_mib=3072, approved="yes", family="rhel", release="rhel9"):
    return f"image | {name} | {family} | {release} | {url} | {digest} | {max_mib} | no | {approved}"


OCI_ROW = (f"image | deb13-oci | debian | debian13 | oci://{OCI_REF} | "
           "none:registry digest logged | 200 | no | yes")
MANUAL_ROW = ("image | sles16-registered | sles | sles16 | manual:sles16.qcow2 | "
              "sha256:" + DATA_SHA256 + " | 4096 | no | yes")


class FakeResponse:
    def __init__(self, chunks, url, length=None):
        self.chunks = list(chunks)
        self.url = url
        self.headers = {} if length is None else {"Content-Length": str(length)}
        self.closed = False

    def geturl(self):
        return self.url

    def read(self, size):
        return self.chunks.pop(0) if self.chunks else b""

    def close(self):
        self.closed = True


class UrlStub:
    """OPEN_URL stub: url -> list of chunks (or a FakeResponse); records calls."""

    def __init__(self):
        self.routes, self.calls, self.responses = {}, [], []

    def __call__(self, request, timeout=None):
        self.calls.append({"url": request.full_url, "timeout": timeout,
                           "agent": request.get_header("User-agent"),
                           "headers": dict(request.header_items()),
                           "method": request.get_method()})
        route = self.routes[request.full_url]
        response = route if isinstance(route, FakeResponse) else FakeResponse(route, request.full_url)
        self.responses.append(response)
        return response


class RunStub:
    """RUN stub: scripted (returncode, stdout, stderr); records every argv."""

    def __init__(self, *results):
        self.results, self.calls = list(results), []

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        self.calls.append({"argv": list(argv), "timeout": timeout, "input": input})
        code, out, err = self.results.pop(0)
        return subprocess.CompletedProcess(argv, code, out, err)


class FetchCase(LabFilesCase):
    def setUp(self):
        super().setUp()
        self.urls, self.podman = UrlStub(), RunStub()
        self.dir_bytes = []
        patches = [mock.patch.object(lab, "OPEN_URL", self.urls),
                   mock.patch.object(lab, "RUN", self.podman),
                   mock.patch.object(lab, "DIR_BYTES",
                                     lambda path: self.dir_bytes.append(path) or 0),
                   mock.patch.object(subprocess, "Popen",
                                     side_effect=AssertionError("Popen")),
                   mock.patch.object(socket, "socket", side_effect=AssertionError("socket")),
                   mock.patch.object(socket, "create_connection",
                                     side_effect=AssertionError("create_connection"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.write_approvals("# human answers")

    def fetch(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lab.main(["fetch", *argv])
        return code, out.getvalue() + err.getvalue()

    def downloads(self):
        folder = self.paths.downloads
        return sorted(p.name for p in folder.iterdir()) if folder.exists() else []

    def log_lines(self):
        if not self.paths.downloads_log.exists():
            return []
        return self.paths.downloads_log.read_text().splitlines()

    def requests(self):
        if not self.paths.requests.exists():
            return []
        return self.paths.requests.read_text().splitlines()


class FetchApprovalTest(FetchCase):
    def test_unlisted_item_exit_4_no_network(self):
        self.write_sources(OCI_ROW)
        code, out = self.fetch("debian13-genericcloud")
        self.assertEqual(code, 4, out)
        self.assertEqual(self.requests(), ["request  image:debian13-genericcloud  2026-12-06  "
                                           "fetch  -  add a row with approved no"])
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.podman.calls, [])
        self.assertIn("STOP  fetch  needs approval: image:debian13-genericcloud", out)

    def test_unapproved_row_exit_4_no_network(self):
        self.write_sources(https_row(approved="no"))
        self.write_approvals("denied  image:other  2026-12-01")
        approvals, sources = self.paths.approvals.read_bytes(), self.paths.sources.read_bytes()
        code, _out = self.fetch("image:alma9-genericcloud")
        self.assertEqual(code, 4)
        self.assertEqual(self.requests(), [f"request  image:alma9-genericcloud  2026-12-06  "
                                           f"fetch  {ALMA_URL}"])
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.paths.approvals.read_bytes(), approvals)
        self.assertEqual(self.paths.sources.read_bytes(), sources)

    def test_mix_allowed_and_unlisted(self):
        self.write_sources(https_row())
        self.urls.routes[ALMA_URL] = [DATA]
        approvals, sources = self.paths.approvals.read_bytes(), self.paths.sources.read_bytes()
        code, out = self.fetch("alma9-genericcloud", "rocky9")
        self.assertEqual(code, 4, out)
        self.assertEqual([c["url"] for c in self.urls.calls], [ALMA_URL])
        self.assertEqual(self.downloads(), ["alma9.qcow2"])
        self.assertEqual((self.paths.downloads / "alma9.qcow2").read_bytes(), DATA)
        self.assertEqual(len(self.requests()), 1)
        self.assertIn("image:rocky9", self.requests()[0])
        self.assertIn("fetched  image:alma9-genericcloud  alma9.qcow2", out)
        self.assertIn("STOP  fetch  needs approval: image:rocky9", out)
        self.assertEqual(self.paths.approvals.read_bytes(), approvals)
        self.assertEqual(self.paths.sources.read_bytes(), sources)

    def test_usage(self):
        self.write_sources(https_row())
        self.assertEqual(self.fetch()[0], 2)
        self.assertEqual(self.fetch("alma9-genericcloud", "--all-approved")[0], 2)
        self.assertEqual(self.fetch("package:rhel:pciutils")[0], 2)
        self.assertEqual(self.fetch("Bad Name")[0], 2)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.requests(), [])

    def test_all_approved(self):
        self.write_sources(https_row(), https_row(name="deb13", url=DEB_URL, approved="no",
                                                  family="debian", release="debian13"),
                           PACKAGE_ROW.format(approved="yes"))
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("--all-approved")
        self.assertEqual(code, 0, out)
        self.assertEqual([c["url"] for c in self.urls.calls], [ALMA_URL])
        self.assertEqual(self.requests(), [])

    def test_help(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as ctx:
            lab.main(["fetch", "--help"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn("--all-approved", out.getvalue())


class FetchHttpsTest(FetchCase):
    def test_download_log_and_agent(self):
        self.write_sources(https_row())
        self.paths.cache.mkdir(parents=True)
        self.paths.downloads_log.write_bytes(b"old line without newline")
        self.urls.routes[ALMA_URL] = [DATA[:700], DATA[700:]]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        call = self.urls.calls[0]
        self.assertEqual(call["agent"], "lab/1")
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["timeout"], lab.FETCH_TIMEOUT_S)
        self.assertEqual(set(call["headers"]), {"User-agent"})
        self.assertTrue(self.urls.responses[0].closed)
        self.assertEqual(self.log_lines(), [
            "old line without newline",
            f"2026-12-06T01:12:09Z  image:alma9-genericcloud  {ALMA_URL}  "
            f"{DATA_SHA256}  {len(DATA)}"])
        # Append-only: a second download adds one line and keeps the rest.
        (self.paths.downloads / "alma9.qcow2").unlink()
        self.urls.routes[ALMA_URL] = [DATA]
        self.assertEqual(self.fetch("alma9-genericcloud")[0], 0)
        lines = self.log_lines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1], lines[2])
        self.assertTrue(self.paths.downloads_log.read_bytes().endswith(b"\n"))

    def test_cached_item_skipped(self):
        self.write_sources(https_row())
        self.paths.downloads.mkdir(parents=True)
        (self.paths.downloads / "alma9.qcow2").write_bytes(DATA)
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        self.assertIn("cached  image:alma9-genericcloud  alma9.qcow2", out)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.log_lines(), [])

    def test_stale_file_replaced(self):
        self.write_sources(https_row())
        self.paths.downloads.mkdir(parents=True)
        (self.paths.downloads / "alma9.qcow2").write_bytes(b"old")
        self.urls.routes[ALMA_URL] = [DATA]
        self.assertEqual(self.fetch("alma9-genericcloud")[0], 0)
        self.assertEqual((self.paths.downloads / "alma9.qcow2").read_bytes(), DATA)

    def test_digest_mismatch_deletes_file(self):
        self.write_sources(https_row(digest="sha256:" + "0" * 64))
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1, out)
        self.assertIn("digest mismatch", out)
        self.assertEqual(self.downloads(), [])
        self.assertEqual(self.log_lines(), [])

    def test_sha512(self):
        import hashlib
        good = "sha512:" + hashlib.sha512(DATA).hexdigest()
        self.write_sources(https_row(digest=good))
        self.urls.routes[ALMA_URL] = [DATA]
        self.assertEqual(self.fetch("alma9-genericcloud")[0], 0)
        self.assertIn(DATA_SHA256, self.log_lines()[0])

    def test_size_cap_while_reading(self):
        self.write_sources(https_row(max_mib=1))
        chunk = b"x" * (512 * 1024)
        response = FakeResponse([chunk, chunk, chunk, chunk, chunk], ALMA_URL)
        self.urls.routes[ALMA_URL] = response
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 3, out)
        self.assertIn("while reading", out)
        self.assertEqual(len(response.chunks), 2)  # stopped at the third chunk
        self.assertTrue(response.closed)
        self.assertEqual(self.downloads(), [])
        self.assertEqual(self.log_lines(), [])

    def test_size_cap_from_content_length(self):
        self.write_sources(https_row(max_mib=1))
        response = FakeResponse([b"x"], ALMA_URL, length=2 * 2 ** 20)
        self.urls.routes[ALMA_URL] = response
        self.assertEqual(self.fetch("alma9-genericcloud")[0], 3)
        self.assertEqual(response.chunks, [b"x"])
        self.assertEqual(self.downloads(), [])

    def test_cap_never_above_table(self):
        self.assertEqual(lab.fetch_cap_bytes({"max_mib": 9999}), 3072 * 2 ** 20)
        self.assertEqual(lab.fetch_cap_bytes({"max_mib": 10}), 10 * 2 ** 20)

    def test_non_https_and_credentials_refused(self):
        self.write_sources(https_row())
        sources = lab.load_sources(self.paths.sources)
        base = sources["image:alma9-genericcloud"]
        for url in ("http://repo.example.org/alma9.qcow2",
                    "ftp://repo.example.org/alma9.qcow2",
                    "file:///etc/passwd",
                    "https://user:secret@repo.example.org/alma9.qcow2",
                    "https://token@repo.example.org/alma9.qcow2"):
            with self.subTest(url=url):
                row = dict(base, locator=url)
                err = self.code(lab.fetch_item, row, self.paths, sources)
                self.assertEqual(err.code, 1)
                self.assertIn("refused URL", err.message)
                err = self.code(lab.http_get, url, 100, lambda chunk: None)
                self.assertEqual(err.code, 1)
        self.assertEqual(self.urls.calls, [])

    def test_redirect_to_http_refused(self):
        self.write_sources(https_row())
        self.urls.routes[ALMA_URL] = FakeResponse([DATA], "http://mirror.example.org/a.qcow2")
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1, out)
        self.assertIn("refused redirect", out)
        self.assertEqual(self.downloads(), [])
        self.assertTrue(self.urls.responses[0].closed)

    def test_redirect_handler(self):
        handler = lab.HttpsOnlyRedirect()
        request = lab.urllib.request.Request(ALMA_URL, headers={"User-Agent": "lab/1"})
        for url in ("http://mirror.example.org/a", "https://u:p@mirror.example.org/a"):
            with self.subTest(url=url):
                with self.assertRaises(lab.urllib.error.HTTPError):
                    handler.redirect_request(request, None, 302, "Found", {}, url)
        new = handler.redirect_request(request, None, 302, "Found", {},
                                       "https://mirror.example.org/a.qcow2")
        self.assertEqual(new.full_url, "https://mirror.example.org/a.qcow2")

    def test_none_digest_warning_and_cache_by_log(self):
        self.write_sources(https_row(digest="none:publisher gives no checksum"))
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        self.assertIn("NOTE  image:alma9-genericcloud  no publisher digest: "
                      "publisher gives no checksum", out)
        self.assertEqual(len(self.log_lines()), 1)
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        self.assertIn("cached", out)
        self.assertIn("no publisher digest:", out)
        self.assertEqual(len(self.urls.calls), 1)

    def test_free_disk_refusal(self):
        self.write_sources(https_row(), https_row(name="deb13", url=DEB_URL,
                                                  family="debian", release="debian13"))
        with mock.patch.object(lab, "FREE_BYTES", lambda path: 20 * GIB - 1):
            code, out = self.fetch("alma9-genericcloud", "deb13")
        self.assertEqual(code, 3, out)
        self.assertIn("STOP budget: budget: free disk", out)
        self.assertIn("SKIP  image:deb13  not attempted", out)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.downloads(), [])

    def test_cache_cap_refusal(self):
        self.write_sources(https_row())
        with mock.patch.object(lab, "DIR_BYTES", lambda path: 20 * GIB + 1):
            code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 3, out)
        self.assertIn("over the cap", out)
        self.assertEqual(self.urls.calls, [])

    def test_budget_checks_the_cache_folder(self):
        self.write_sources(https_row())
        self.urls.routes[ALMA_URL] = [DATA]
        self.fetch("alma9-genericcloud")
        self.assertEqual(self.dir_bytes, [self.paths.cache])

    def test_failed_transfer_is_exit_1(self):
        self.write_sources(https_row())

        def broken(request, timeout=None):
            raise lab.urllib.error.URLError("name resolution failed")
        with mock.patch.object(lab, "OPEN_URL", broken):
            code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("download failed", out)
        self.assertEqual(self.downloads(), [])

    def test_exit_precedence(self):
        self.write_sources(https_row(digest="sha256:" + "0" * 64))
        self.urls.routes[ALMA_URL] = [DATA]
        code, _out = self.fetch("alma9-genericcloud", "rocky9")
        self.assertEqual(code, 4)  # approval before a failed digest


class FetchSumsTest(FetchCase):
    DIGEST = f"sums:{SUMS_URL}:alma9.qcow2"

    def test_good(self):
        self.write_sources(https_row(digest=self.DIGEST))
        sums = (f"{'1' * 64}  other.qcow2\n{DATA_SHA256} *alma9.qcow2\n").encode()
        self.urls.routes[SUMS_URL] = [sums]
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        self.assertEqual([c["url"] for c in self.urls.calls], [SUMS_URL, ALMA_URL])
        self.assertEqual(self.downloads(), ["alma9.qcow2"])  # the sums file is not kept
        self.assertEqual(self.log_lines(), [
            f"2026-12-06T01:12:09Z  image:alma9-genericcloud  {SUMS_URL}  "
            f"{lab.sha256_hex(sums)}  {len(sums)}",
            f"2026-12-06T01:12:09Z  image:alma9-genericcloud  {ALMA_URL}  "
            f"{DATA_SHA256}  {len(DATA)}"])
        # Cached: the sums file is fetched fresh, the image is not.
        self.urls.routes[SUMS_URL] = [sums]
        code, out = self.fetch("alma9-genericcloud")
        self.assertIn("cached", out)
        self.assertEqual([c["url"] for c in self.urls.calls], [SUMS_URL, ALMA_URL, SUMS_URL])

    def test_two_space_form_and_mismatch(self):
        self.write_sources(https_row(digest=self.DIGEST))
        self.urls.routes[SUMS_URL] = [f"{'2' * 64}  alma9.qcow2\n".encode()]
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1, out)
        self.assertIn("digest mismatch", out)
        self.assertEqual(self.downloads(), [])

    def test_file_name_missing(self):
        self.write_sources(https_row(digest=self.DIGEST))
        self.urls.routes[SUMS_URL] = [f"{DATA_SHA256}  alma9.qcow2.sig\n".encode()]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1, out)
        self.assertIn("names no line for alma9.qcow2", out)
        self.assertEqual([c["url"] for c in self.urls.calls], [SUMS_URL])

    def test_sums_over_1_mib(self):
        self.write_sources(https_row(digest=self.DIGEST))
        response = FakeResponse([b"#" * 2 ** 20, b"#"], SUMS_URL)
        self.urls.routes[SUMS_URL] = response
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 3, out)
        self.assertEqual([c["url"] for c in self.urls.calls], [SUMS_URL])
        self.assertEqual(self.downloads(), [])

    def test_parse_sums(self):
        hex512 = "a" * 128
        self.assertEqual(lab.parse_sums(f"{hex512}  f.qcow2\n", "f.qcow2"), ("sha512", hex512))
        self.assertEqual(lab.parse_sums(f"{'A' * 64} *f.qcow2", "f.qcow2"), ("sha256", "a" * 64))
        for text in (f"{'a' * 64}  f.qcow2\n{'b' * 64}  f.qcow2\n",
                     f"{'a' * 63}  f.qcow2\n", f"{'a' * 64} f.qcow2\n"):
            with self.subTest(text=text):
                self.assertEqual(self.code(lab.parse_sums, text, "f.qcow2").code, 1)


class FetchOciTest(FetchCase):
    def test_pull_argv_and_log(self):
        self.write_sources(OCI_ROW)
        self.podman.results = [(0, b"", b"pulling\n"), (0, (OCI_DIGEST + "\n").encode(), b"")]
        code, out = self.fetch("deb13-oci")
        self.assertEqual(code, 0, out)
        self.assertEqual([c["argv"] for c in self.podman.calls], [
            ["podman", "pull", OCI_REF],
            ["podman", "image", "inspect", "--format", "{{.Digest}}", OCI_REF]])
        self.assertTrue(all(c["timeout"] for c in self.podman.calls))
        self.assertEqual(self.log_lines(), [
            f"2026-12-06T01:12:09Z  image:deb13-oci  oci://{OCI_REF}  {OCI_DIGEST}  -"])
        self.assertIn(f"pulled  image:deb13-oci  {OCI_REF}  {OCI_DIGEST}", out)
        self.assertIn("no publisher digest: registry digest logged", out)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.downloads(), [])

    def test_pull_failure_and_digest_pin(self):
        self.write_sources(OCI_ROW)
        self.podman.results = [(125, b"", b"Error: manifest unknown\n")]
        code, out = self.fetch("deb13-oci")
        self.assertEqual(code, 1)
        self.assertIn("podman pull", out)
        self.assertEqual(len(self.podman.calls), 1)
        self.assertEqual(self.log_lines(), [])
        pinned = OCI_ROW.replace("none:registry digest logged", "sha256:" + "d" * 64)
        self.write_sources(pinned)
        self.podman.results = [(0, b"", b""), (0, OCI_DIGEST.encode(), b"")]
        code, out = self.fetch("deb13-oci")
        self.assertEqual(code, 1)
        self.assertIn("differs from the row", out)


class FetchManualTest(FetchCase):
    def test_missing_file(self):
        self.write_sources(MANUAL_ROW)
        code, out = self.fetch("sles16-registered")
        self.assertEqual(code, 1)
        self.assertIn("manual item: place the file in downloads/ yourself", out)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.podman.calls, [])

    def test_present_verified_and_mismatch_kept(self):
        self.write_sources(MANUAL_ROW)
        self.paths.downloads.mkdir(parents=True)
        path = self.paths.downloads / "sles16.qcow2"
        path.write_bytes(DATA)
        code, out = self.fetch("sles16-registered")
        self.assertEqual(code, 0, out)
        self.assertIn(f"present  image:sles16-registered  sles16.qcow2  sha256:{DATA_SHA256}", out)
        path.write_bytes(b"changed")
        code, out = self.fetch("sles16-registered")
        self.assertEqual(code, 1)
        self.assertIn("digest mismatch", out)
        self.assertEqual(path.read_bytes(), b"changed")
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.podman.calls, [])
        self.assertEqual(self.log_lines(), [])

    def test_manual_none_and_sums(self):
        self.write_sources(MANUAL_ROW.replace("sha256:" + DATA_SHA256, "none:human copy"))
        self.paths.downloads.mkdir(parents=True)
        (self.paths.downloads / "sles16.qcow2").write_bytes(DATA)
        code, out = self.fetch("sles16-registered")
        self.assertEqual(code, 0, out)
        self.assertIn("no publisher digest: human copy", out)
        self.write_sources(MANUAL_ROW.replace("sha256:" + DATA_SHA256,
                                              f"sums:{SUMS_URL}:sles16.qcow2"))
        self.assertEqual(self.fetch("sles16-registered")[0], 2)
        self.assertEqual(self.urls.calls, [])
        self.assertEqual(self.podman.calls, [])


def cov_result(release, family, started="2026-12-06T01:00:00Z", fp=None,
               outcome="pass", eligible=True, goal="command", card="test-card",
               run_id="20261206-00000001"):
    return {"run_id": run_id, "card": card, "goal": goal, "outcome": outcome,
            "tag_eligible": eligible, "started": started,
            "row": {"fingerprint": fp or lib.row_fingerprint("all", "rpm -qf /bin/sh")},
            "target": {"family": family, "release": release}}


class CoverageTest(unittest.TestCase):
    CMD = "rpm -qf /bin/sh"

    def cov(self, results, cell="all", releases=("all",), card_id="test-card"):
        command = self.CMD
        fixed = []
        for r in results:
            r = json.loads(json.dumps(r))
            r["row"]["fingerprint"] = r["row"].pop("fp_override", None) or \
                lib.row_fingerprint(cell, command)
            fixed.append(r)
        return lib.lab_coverage(list(releases), cell, command, fixed, card_id)

    def test_all_row_needs_three_families(self):
        two = [cov_result("rhel9", "rhel"), cov_result("debian13", "debian")]
        cov = self.cov(two)
        self.assertFalse(cov["covered"])
        self.assertEqual(cov["missing"], ["sles"])
        cov = self.cov(two + [cov_result("sles16", "sles")])
        self.assertTrue(cov["covered"])
        self.assertEqual(lib.LAB_RELEASES_PER_FAMILY, 1)

    def test_release_not_in_card_releases(self):
        cov = self.cov([cov_result("rhel9", "rhel")], cell="rhel",
                       releases=["rhel8", "debian12"])
        self.assertFalse(cov["covered"])
        cov = self.cov([cov_result("rhel8", "rhel")], cell="rhel",
                       releases=["rhel8", "debian12"])
        self.assertTrue(cov["covered"])

    def test_stand_in_release_only_for_its_release(self):
        alma9 = cov_result("rhel9", "rhel")
        self.assertTrue(self.cov([alma9], cell="rhel9")["covered"])
        self.assertFalse(self.cov([alma9], cell="rhel8")["covered"])
        self.assertTrue(self.cov([alma9], cell="rhel")["covered"])

    def test_newest_wins(self):
        old = cov_result("rhel8", "rhel", started="2026-12-01T00:00:00Z",
                         run_id="20261201-00000001")
        new = cov_result("rhel9", "rhel", started="2026-12-06T00:00:00Z",
                         run_id="20261206-00000002")
        cov = self.cov([new, old], cell="rhel")
        self.assertEqual(cov["newest"]["rhel"]["run_id"], "20261206-00000002")

    def test_non_counting_results(self):
        for bad in (cov_result("rhel9", "rhel", outcome="fail", eligible=False),
                    cov_result("rhel9", "rhel", eligible=False),
                    cov_result("rhel9", "rhel", goal="claim"),
                    cov_result("rhel9", "rhel", card="other-card")):
            with self.subTest(bad=bad):
                self.assertFalse(self.cov([bad], cell="rhel")["covered"])
        wrong_fp = cov_result("rhel9", "rhel")
        wrong_fp["row"]["fp_override"] = lib.row_fingerprint("rhel", "rpm -qf /bin/bash")
        self.assertFalse(self.cov([wrong_fp], cell="rhel")["covered"])

    def test_ubuntu_cell_and_debian(self):
        ubu = cov_result("ubuntu2404", "debian")
        self.assertTrue(self.cov([ubu], cell="ubuntu")["covered"])
        self.assertFalse(self.cov([ubu], cell="debian")["covered"])


# --- Slice LB1-3c: base protection, overlays, cleanup, destroy, list

BASE_DATA = b"registered sles qcow2 bytes " * 20
CONVERTED = b"converted qcow2 bytes " * 20
SLES_ROW = ("image | sles16-registered | sles | sles16 | manual:sles16.qcow2 | "
            "sha256:" + DATA_SHA256 + " | 4096 | no | yes")
DAY = 86400


def real(path):
    return os.path.realpath(path)


class QemuStub:
    """RUN stub for qemu-img: records every argv; `fail` is a list of exit
    codes taken per call (default 0); convert and create make their target;
    info answers `info_out` (a plain qcow2 image by default)."""

    INFO_QCOW2 = b'{"format": "qcow2", "virtual-size": 1048576, "filename": "x"}'

    def __init__(self, events=None):
        self.calls, self.fail = [], []
        self.events = events if events is not None else []
        self.info_out = self.INFO_QCOW2

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        self.calls.append({"argv": list(argv), "timeout": timeout})
        self.events.append(("run", list(argv)))
        code = self.fail.pop(0) if self.fail else 0
        if code == 0 and argv[:2] == ["qemu-img", "convert"]:
            Path(argv[-1]).write_bytes(CONVERTED)
        if code == 0 and argv[:2] == ["qemu-img", "create"]:
            Path(argv[-1]).write_bytes(b"overlay")
        out = self.info_out if code == 0 and argv[:2] == ["qemu-img", "info"] else b""
        return subprocess.CompletedProcess(argv, code, out, b"boom" if code else b"")

    def argvs(self):
        return [c["argv"] for c in self.calls]


class ProtCase(LabFilesCase):
    def setUp(self):
        super().setUp()
        self.qemu, self.urls = QemuStub(), UrlStub()
        patches = [mock.patch.object(lab, "OPEN_URL", self.urls),
                   mock.patch.object(lab, "RUN", self.qemu),
                   mock.patch.object(lab, "DIR_BYTES", self.apparent),
                   mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen")),
                   mock.patch.object(socket, "socket", side_effect=AssertionError("socket"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        for folder in (self.paths.bases, self.paths.vms, self.paths.downloads):
            folder.mkdir(parents=True)
        self.write_approvals("# human answers")

    def tearDown(self):
        self.assertEqual(self.urls.calls, [], "OPEN_URL was called")
        super().tearDown()

    @staticmethod
    def apparent(path):
        total = 0
        for folder, _dirs, files in os.walk(path):
            for name in files:
                total += os.lstat(os.path.join(folder, name)).st_size
        return total

    def protect_file(self, name="sles.qcow2", data=BASE_DATA, kind="plain",
                     folder=None, register=True, mode=0o444):
        path = (folder or self.paths.bases) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(mode)
        if register:
            info = path.stat()
            line = (f"{path.relative_to(self.root).as_posix()}  {info.st_size}  "
                    f"{info.st_mtime_ns}  {info.st_ino}  {lab.sha256_hex(data)}  {kind}\n")
            with open(self.paths.protected, "a") as handle:
                handle.write(line)
        return path

    def guard(self):
        return lab.open_guard(self.paths)

    def main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = lab.main(list(argv))
            except SystemExit as exc:       # argparse usage errors
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def vm(self, vm="vm1", files=("overlay.qcow2",)):
        folder = self.paths.vms / vm
        folder.mkdir(parents=True, exist_ok=True)
        for name in files:
            (folder / name).write_bytes(b"x" * 10)
        return folder

    def snapshot_of(self, *paths):
        return {str(p): (p.read_bytes(), p.stat().st_mtime_ns, p.stat().st_ino,
                         p.stat().st_mode) for p in paths}


class GuardedArgvTest(ProtCase):
    def setUp(self):
        super().setUp()
        self.base = self.protect_file("sles.qcow2", kind="registered")
        self.other = self.protect_file("deb.qcow2", data=b"other base data", kind="plain")
        self.download = self.paths.downloads / "alma9.qcow2"
        self.download.write_bytes(DATA)
        self.vm1 = self.vm("vm1", files=())
        self.overlay = self.vm1 / "overlay.qcow2"
        self.staging = self.paths.bases / "new.staging.qcow2"
        self.g = self.guard()

    def argv(self, items, tool="qemu-img"):
        return lab.guarded_argv(tool, items, self.g)

    def stop(self, items, sub, tool="qemu-img", path=None):
        with self.assertRaises(lab.ProtectedStop) as ctx:
            self.argv(items, tool)
        exc = ctx.exception
        self.assertEqual(exc.code, 1)
        self.assertEqual(exc.message, f"STOP protected: {path or real(self.base)} {sub}")
        return exc

    def test_each_forbidden_subcommand_stops_the_run(self):
        b = self.base
        cases = {
            "snapshot": ["snapshot", "-c", "x", lab.dst(b)],
            "commit": ["commit", lab.dst(b)],
            "convert": ["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.download),
                        lab.dst(b)],
            "resize": ["resize", lab.dst(b), "20G"],
            "rebase": ["rebase", "-b", "other.qcow2", lab.dst(b)],
            "amend": ["amend", "-o", "compat=0.10", lab.dst(b)],
            "check": ["check", "-r", "all", lab.src(b)],
            "bitmap": ["bitmap", "--add", lab.src(b), "bm"],
        }
        for sub, items in cases.items():
            with self.subTest(sub=sub):
                self.stop(items, sub)

    def test_convert_from_a_protected_source_and_snapshot_list_stop(self):
        self.stop(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.base),
                   lab.dst(self.staging)],
                  "convert")
        self.stop(["snapshot", "-l", lab.src(self.base)], "snapshot")

    def test_an_operand_naming_a_protected_file_stops(self):
        b = self.base
        for text in (str(b), f"json:{{\"file.filename\":\"{b}\"}}", "../bases/" + b.name,
                     os.path.relpath(b), f"file={b},format=qcow2"):
            with self.subTest(text=text):
                self.stop(["info", "--output=json", text], "info")

    def test_write_role_equal_to_protected_is_refused(self):
        b = self.base
        self.stop(["info", lab.dst(b)], "info")
        self.stop(["info", lab.drive(b)], "info")
        self.stop(["info", lab.backing(b)], "info")
        self.stop(["compare", lab.src(self.other), lab.dst(b)], "compare")
        self.stop(["create", "-f", "qcow2", "-b", lab.backing(self.other), "-F", "qcow2",
                   lab.dst(b)], "create", path=real(b))
        self.stop(["create", "-f", "qcow2", "-b", lab.src(b), "-F", "qcow2",
                   lab.dst(self.overlay)], "create")

    def test_create_with_other_flags_or_shape_stops(self):
        b = self.base
        for items in (
                ["create", "-f", "qcow2", "-b", lab.backing(b), lab.dst(self.overlay)],
                ["create", "-f", "qcow2", "-b", lab.backing(b), "-F", "qcow2", "-o",
                 "size=1G", lab.dst(self.overlay)],
                ["create", "-f", "qcow2", "-F", "qcow2", "-b", lab.backing(b),
                 lab.dst(self.overlay)],
                ["create", "-f", "raw", "-b", lab.backing(b), "-F", "qcow2",
                 lab.dst(self.overlay)]):
            with self.subTest(items=items):
                self.stop(items, "create")

    def test_readonly_subcommand_with_extra_flag_stops(self):
        self.stop(["info", "--force-share", "-o", "x", lab.src(self.base)], "info")
        self.stop(["map", "--repair", lab.src(self.base)], "map")
        self.stop(["compare", lab.src(self.base), lab.src(self.other), "--extra"], "compare")

    def test_symlink_hard_link_and_dotdot_to_a_protected_file(self):
        link = self.vm1 / "link.qcow2"
        link.symlink_to(self.base)
        self.stop(["resize", lab.dst(link), "20G"], "resize")
        self.stop(["snapshot", "-c", "n", lab.dst(link)], "snapshot")
        hard = self.vm("vm2", files=()) / "overlay.qcow2"
        os.link(self.base, hard)
        self.stop(["snapshot", "-c", "n", lab.dst(hard)], "snapshot")
        self.stop(["resize", lab.dst(hard), "20G"], "resize")
        dotted = self.paths.vms / "vm1" / ".." / ".." / "bases" / self.base.name
        self.stop(["resize", lab.dst(dotted), "20G"], "resize")
        rel = os.path.relpath(self.base)
        self.stop(["resize", lab.dst(rel), "20G"], "resize")
        # A symlink to a symlink to the base.
        second = self.vm1 / "second"
        second.symlink_to(link)
        self.stop(["commit", lab.dst(second)], "commit")
        # The report names the protected file, the detail names the way in.
        exc = self.stop(["resize", lab.dst(link), "20G"], "resize")
        self.assertIn("link.qcow2", exc.detail)

    def test_real_path_layer_alone_catches_a_dangling_link(self):
        # The protected file is gone, so no (device, inode) is known; a symbolic
        # link or `..` path to its place is still found by real path.
        self.base.chmod(0o644)
        self.base.unlink()
        g = lab.load_guard(self.paths)
        self.assertNotIn(real(self.base), [k for k in g.by_identity])
        link = self.vm1 / "dangling"
        link.symlink_to(self.base)
        dotted = self.paths.vms / "vm1" / ".." / ".." / "bases" / "sles.qcow2"
        for path in (link, dotted):
            with self.assertRaises(lab.ProtectedStop):
                lab.guarded_argv("qemu-img", ["resize", lab.dst(path), "20G"], g)

    def test_hard_link_to_the_pristine_copy_stops_too(self):
        pristine = self.protect_file("sles.pristine.qcow2", data=BASE_DATA, kind="pristine")
        alias = self.vm1 / "overlay.qcow2"
        os.link(pristine, alias)
        self.g = self.guard()
        self.stop(["snapshot", "-c", "n", lab.dst(alias)], "snapshot", path=real(pristine))

    def test_unknown_subcommand_refused_for_any_path(self):
        for items in (["frobnicate", lab.src(self.download)], ["-h"], [],
                      ["", lab.src(self.download)]):
            with self.subTest(items=items):
                with self.assertRaises(lab.LabError) as ctx:
                    self.argv(items)
                self.assertNotIsInstance(ctx.exception, lab.ProtectedStop)
                self.assertEqual(ctx.exception.code, 1)
                self.assertIn("unknown qemu-img subcommand", ctx.exception.message)
        # With a protected path the unknown subcommand is the same whole-run stop.
        self.stop(["frobnicate", lab.src(self.base)], "frobnicate")

    def test_known_but_unbuilt_subcommand_refused_on_unprotected_paths(self):
        for sub in ("commit", "rebase", "amend", "bitmap", "dd", "bench", "measure"):
            with self.subTest(sub=sub):
                with self.assertRaises(lab.LabError) as ctx:
                    self.argv([sub, lab.dst(self.overlay)])
                self.assertNotIsInstance(ctx.exception, lab.ProtectedStop)
                self.assertIn(f"qemu-img {sub} is not built", ctx.exception.message)

    def test_allowed_uses_pass_with_exact_argv(self):
        b, o = real(self.base), real(self.other)
        self.assertEqual(self.argv(["info", lab.src(self.base)]), ["qemu-img", "info", b])
        self.assertEqual(self.argv(["info", "--output=json", "--backing-chain",
                                    lab.src(self.base)]),
                         ["qemu-img", "info", "--output=json", "--backing-chain", b])
        self.assertEqual(self.argv(["check", lab.src(self.base)]), ["qemu-img", "check", b])
        self.assertEqual(self.argv(["compare", lab.src(self.base), lab.src(self.other)]),
                         ["qemu-img", "compare", b, o])
        self.assertEqual(self.argv(["map", "--output=json", lab.src(self.base)]),
                         ["qemu-img", "map", "--output=json", b])
        self.assertEqual(
            self.argv(["create", "-f", "qcow2", "-b", lab.backing(self.base), "-F", "qcow2",
                       lab.dst(self.overlay)]),
            ["qemu-img", "create", "-f", "qcow2", "-b", b, "-F", "qcow2",
             real(self.overlay)])

    def test_unprotected_golden_argv(self):
        self.assertEqual(
            self.argv(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.download),
                       lab.dst(self.staging)]),
            ["qemu-img", "convert", "-f", "qcow2", "-O", "qcow2", real(self.download), real(self.staging)])
        self.staging.write_bytes(b"x")
        self.assertEqual(self.argv(["resize", lab.dst(self.staging), "10G"]),
                         ["qemu-img", "resize", real(self.staging), "10G"])
        self.overlay.write_bytes(b"x")
        self.assertEqual(self.argv(["snapshot", "-c", "lab-base", lab.dst(self.overlay)]),
                         ["qemu-img", "snapshot", "-c", "lab-base", real(self.overlay)])
        self.assertEqual(self.argv(["snapshot", "-a", "pre-1", lab.dst(self.overlay)]),
                         ["qemu-img", "snapshot", "-a", "pre-1", real(self.overlay)])

    def test_argv_names_the_resolved_path(self):
        # A `..` path to an unprotected file is written resolved, so the program
        # opens exactly what was checked.
        odd = self.paths.downloads / ".." / "downloads" / "alma9.qcow2"
        argv = self.argv(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(odd),
                          lab.dst(self.staging)])
        self.assertEqual(argv[6], real(self.download))
        link = self.paths.downloads / "alias.qcow2"
        link.symlink_to(self.download)
        argv = self.argv(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(link),
                          lab.dst(self.staging)])
        self.assertEqual(argv[6], real(self.download))

    def test_target_policy(self):
        def refused(items, text):
            with self.assertRaises(lab.LabError) as ctx:
                self.argv(items)
            self.assertNotIsInstance(ctx.exception, lab.ProtectedStop)
            self.assertEqual(ctx.exception.code, 1)
            self.assertIn(text, ctx.exception.message)
        self.overlay.write_bytes(b"x")
        refused(["create", "-f", "qcow2", "-b", lab.backing(self.base), "-F", "qcow2",
                 lab.dst(self.overlay)], "exists already")   # never replace an overlay
        # A symbolic link as write target.
        victim = self.paths.cache / "victim"
        victim.write_bytes(b"v")
        link = self.vm("vm3", files=()) / "overlay.qcow2"
        link.symlink_to(victim)
        refused(["snapshot", "-c", "n", lab.dst(link)], "symbolic link")
        # A target outside dev/cache/lab/, a base other than staging, an overlay by
        # another name.
        outside = self.root / "outside.qcow2"
        refused(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.download),
                 lab.dst(outside)],
                "outside dev/cache/lab/")
        refused(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.download),
                 lab.dst(self.paths.bases / "plain.qcow2")], "the one base path the tool writes")
        refused(["snapshot", "-c", "n", lab.dst(self.vm1 / "other.qcow2")], "does not exist")
        (self.vm1 / "other.qcow2").write_bytes(b"x")
        refused(["snapshot", "-c", "n", lab.dst(self.vm1 / "other.qcow2")], "overlay.qcow2")
        refused(["snapshot", "-c", "n", lab.dst(self.paths.bases / "x.staging.qcow2")],
                "does not exist")
        # Convert reads only from downloads/.
        refused(["convert", "-f", "qcow2", "-O", "qcow2", lab.src(self.vm1 / "other.qcow2"),
                 lab.dst(self.staging)], "not in downloads/")
        # Sizes and names.
        self.staging.write_bytes(b"x")
        for size in ("10", "0G", "1T", "10g", "1000G", "-1G", "10G\n"):
            refused(["resize", lab.dst(self.staging), size], "qemu-img resize takes exactly")
        for name in ("", "-x", "a b", "a/b", "x" * 80):
            refused(["snapshot", "-c", name, lab.dst(self.overlay)], "qemu-img snapshot takes")
        refused(["snapshot", "-d", "n", lab.dst(self.overlay)], "qemu-img snapshot takes")

    def test_bad_input_is_exit_2(self):
        for tool, items in (("qemu-img-x", ["info"]), ("sh", ["-c", "x"])):
            with self.assertRaises(lab.LabError) as ctx:
                lab.guarded_argv(tool, items, self.g)
            self.assertEqual(ctx.exception.code, 2)
        for items in ([42], ["info", lab.Arg("write", self.base, "{}")],
                      ["info", lab.Arg(lab.SRC, self.base, "no braces")],
                      ["info", lab.Arg(lab.SRC, self.base, "{}{}")],
                      ["info", "a\0b"], ["info", lab.src("a\0b")],
                      ["info", lab.src(self.paths.downloads / "a,b")]):
            with self.subTest(items=items):
                with self.assertRaises(lab.LabError) as ctx:
                    self.argv(items)
                self.assertEqual(ctx.exception.code, 2)
        with self.assertRaises(lab.LabError) as ctx:
            lab.guarded_argv("qemu-img", ["info"], None)
        self.assertEqual(ctx.exception.code, 2)

    def test_qemu_system(self):
        self.overlay.write_bytes(b"x")
        seed = self.vm1 / "seed.iso"
        seed.write_bytes(b"iso")
        items = ["-machine", "q35,accel=kvm", "-display", "none", "-drive",
                 lab.drive(self.overlay, "file={},if=virtio,format=qcow2"), "-drive",
                 lab.src(seed) if False else lab.arg(lab.SRC, seed,
                                                    "file={},media=cdrom,readonly=on"),
                 "-pidfile", lab.dst(self.vm1 / "pid")]
        got = self.argv(items, "qemu-system-x86_64")
        self.assertEqual(got, [
            "qemu-system-x86_64", "-machine", "q35,accel=kvm", "-display", "none",
            "-drive", f"file={real(self.overlay)},if=virtio,format=qcow2", "-drive",
            f"file={real(seed)},media=cdrom,readonly=on", "-pidfile", real(self.vm1 / "pid")])

    def test_qemu_system_never_gets_a_protected_file(self):
        self.stop(["-drive", lab.drive(self.base, "file={}")], "-drive",
                  tool="qemu-system-x86_64")
        self.stop(["-cdrom", lab.src(self.base)], "qemu-system-x86_64",
                  tool="qemu-system-x86_64")
        self.stop(["-drive", f"file={self.base},if=virtio"], "qemu-system-x86_64",
                  tool="qemu-system-x86_64")
        hard = self.vm1 / "overlay.qcow2"
        os.link(self.base, hard)
        self.stop(["-drive", lab.drive(hard, "file={}")], "-drive", tool="qemu-system-x86_64")

    def test_qemu_system_policy(self):
        for items in ([lab.drive(self.download, "file={}")],     # a drive must be an overlay
                      [lab.drive(self.paths.bases / "x.qcow2", "file={}")],
                      [lab.backing(self.download)],
                      [lab.dst(self.root / "x")],
                      [lab.src(self.root / "x")]):
            with self.subTest(items=items):
                with self.assertRaises(lab.LabError) as ctx:
                    self.argv(items, "qemu-system-x86_64")
                self.assertEqual(ctx.exception.code, 1)
                self.assertNotIsInstance(ctx.exception, lab.ProtectedStop)

    def test_qemu_system_version_form(self):
        # LB1b-6: `qemu-system-x86_64 --version` alone, and only alone.
        self.assertEqual(self.argv(["--version"], "qemu-system-x86_64"),
                         ["qemu-system-x86_64", "--version"])
        self.assertEqual(lab.qemu_version_argv(self.g), ["qemu-system-x86_64", "--version"])
        self.overlay.write_bytes(b"x")
        for items in (["--version", "-drive", lab.drive(self.overlay, "file={}")],
                      ["--version", "-display", "none"],
                      ["-machine", "q35", "--version"],
                      ["--version", "--version"],
                      ["--version", lab.src(self.root / "x")]):
            with self.subTest(items=items):
                with self.assertRaises(lab.LabError) as ctx:
                    self.argv(items, "qemu-system-x86_64")
                self.assertEqual((ctx.exception.code, ctx.exception.cls), (1, "refused"))
        self.stop(["--version", "-drive", lab.drive(self.base, "file={}")], "-drive",
                  tool="qemu-system-x86_64")
        with self.assertRaises(lab.LabError):           # qemu-img gains no --version form
            self.argv(["--version"], "qemu-img")

    def test_main_prints_the_stop_line(self):
        # The report line is printed bare, the detail on a second line.
        link = self.vm1 / "overlay.qcow2"
        link.symlink_to(self.base)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with mock.patch.object(lab, "SHUTDOWN_HOOK", lambda d: None), \
                    mock.patch.object(lab, "BOOT_HOOK", lambda d: None):
                code = lab.main(["snapshot", "vm1", "n"])
        self.assertEqual(code, 1)
        lines = err.getvalue().splitlines()
        self.assertEqual(lines[0], f"STOP protected: {real(self.base)} snapshot")
        self.assertEqual(self.qemu.calls, [])


class StaticInvariantTest(unittest.TestCase):
    def test_every_run_call_takes_guarded_argv_or_a_podman_list(self):
        import ast
        tree = ast.parse((HERE / "lab").read_text())
        checked = 0
        for func in ast.walk(tree):
            if not isinstance(func, ast.FunctionDef):
                continue
            # guarded_argv builds every qemu argv; the LB1-4a1 builders below
            # build only ssh-keygen, xorriso and ssh argv (never qemu);
            # upload_argv and run_script_argv only wrap ssh_argv.
            # collect_argv builds only ssh argv with one checked guest path.
            # podman_argv builds every podman argv (LB1-4b1).
            # qemu_version_argv wraps guarded_argv (`qemu-system-x86_64 --version`).
            builders = ("guarded_argv", "keypair_argv", "seed_argv", "ssh_argv",
                        "upload_argv", "run_script_argv", "collect_argv", "podman_argv",
                        "qemu_version_argv")
            built = {t.id for node in ast.walk(func) if isinstance(node, ast.Assign)
                     and isinstance(node.value, ast.Call)
                     and isinstance(node.value.func, ast.Name)
                     and node.value.func.id in builders
                     for t in node.targets if isinstance(t, ast.Name)}
            for node in ast.walk(func):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id in ("run_checked", "RUN", "_run",
                                             "_quiet_podman")):
                    continue
                first, checked = node.args[0], checked + 1
                if func.name in ("run_checked", "_run", "_quiet_podman"):   # the executors
                    continue
                if isinstance(first, ast.Name):
                    ok = first.id in built
                elif isinstance(first, ast.Call):
                    ok = isinstance(first.func, ast.Name) and first.func.id in builders
                else:
                    ok = False
                self.assertTrue(ok, f"{func.name}: {ast.dump(first)}")
        self.assertGreaterEqual(checked, 12)

    def test_processes_and_signals_have_one_place_each(self):
        import ast
        tree = ast.parse((HERE / "lab").read_text())
        where = {"POPEN": set(), "KILLPG": set(), "Popen": set(), "run": set(),
                 "max_bytes": set()}
        for func in ast.walk(tree):
            if not isinstance(func, ast.FunctionDef):
                continue
            for node in ast.walk(func):
                if not isinstance(node, ast.Call):
                    continue
                name = (node.func.id if isinstance(node.func, ast.Name)
                        else node.func.attr if isinstance(node.func, ast.Attribute) else "")
                if name in ("POPEN", "KILLPG"):
                    where[name].add(func.name)
                if (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                        and node.func.value.id == "subprocess" and name in ("Popen", "run")):
                    where[name].add(func.name)
                if name == "RUN" and any(k.arg == "max_bytes" for k in node.keywords):
                    where["max_bytes"].add(func.name)
        self.assertEqual(where["POPEN"], {"_run"})
        self.assertEqual(where["KILLPG"], {"_kill_group"})
        self.assertEqual(where["Popen"], {"_popen", "_spawn", "_spawn_console"})
        self.assertEqual(where["run"], set())              # no subprocess.run, no unbounded capture
        # the call sites that read more than the 64 KiB default say so
        self.assertEqual(where["max_bytes"], {"run_checked", "collect_files"})

    def test_podman_lists_are_built_only_by_podman_argv(self):
        import ast
        tree = ast.parse((HERE / "lab").read_text())
        owner = {}
        for func in ast.walk(tree):
            if isinstance(func, ast.FunctionDef):
                for node in ast.walk(func):
                    owner.setdefault(id(node), func.name)
        found = 0
        for node in ast.walk(tree):
            # A one-item list (the doctor's CONTAINER_TOOLS) is no argv.
            if isinstance(node, (ast.List, ast.Tuple)) and len(node.elts) > 1:
                head = node.elts[0]
                if isinstance(head, ast.Constant) and head.value == "podman":
                    found += 1
                    self.assertEqual(owner.get(id(node)), "podman_argv", ast.dump(node))
        self.assertGreaterEqual(found, 9)

    def test_qemu_names_are_built_only_by_guarded_argv(self):
        import ast
        tree = ast.parse((HERE / "lab").read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.List, ast.Tuple)) and node.elts:
                head = node.elts[0]
                if isinstance(head, ast.Constant) and head.value in ("qemu-img",
                                                                      "qemu-system-x86_64"):
                    # Only the doctor's list of required tools may hold them.
                    self.assertGreater(len(node.elts), 3, ast.dump(node))
                    self.assertIn("xorriso", [e.value for e in node.elts
                                              if isinstance(e, ast.Constant)])


class RegistryTest(ProtCase):
    def test_reader_six_fields(self):
        base = self.protect_file(kind="registered")
        entries = lab.load_protected(self.paths.protected)
        self.assertEqual(len(entries), 1)
        info = base.stat()
        self.assertEqual({k: entries[0][k] for k in ("size", "mtime_ns", "inode", "kind")},
                         {"size": info.st_size, "mtime_ns": info.st_mtime_ns,
                          "inode": info.st_ino, "kind": "registered"})
        self.assertEqual(entries[0]["sha256"], lab.sha256_hex(BASE_DATA))
        self.assertEqual(entries[0]["path"], "dev/cache/lab/bases/sles.qcow2")

    def test_malformed_lines_name_file_and_line(self):
        sha = "a" * 64
        good = f"p.qcow2  1  2  3  {sha}  plain"
        bad = {
            "five fields": f"p.qcow2  1  2  {sha}  plain",
            "seven fields": f"x  p.qcow2  1  2  3  {sha}  plain",
            "inode not a number": f"p.qcow2  1  2  x  {sha}  plain",
            "size negative": f"p.qcow2  -1  2  3  {sha}  plain",
            "unicode digit": f"p.qcow2  1  2  ²  {sha}  plain",
            "short sha": f"p.qcow2  1  2  3  {'a' * 63}  plain",
            "upper sha": f"p.qcow2  1  2  3  {'A' * 64}  plain",
            "bad kind": f"p.qcow2  1  2  3  {sha}  other",
            "one space": f"p.qcow2 1 2 3 {sha} plain",
            "empty path": f"  1  2  3  {sha}  plain",
            "duplicate": good,
        }
        for label, line in bad.items():
            with self.subTest(label=label):
                self.paths.protected.write_text(f"# c\n{good}\n{line}\n")
                err = self.code(lab.load_protected, self.paths.protected)
                self.assertEqual(err.code, 2)
                self.assertIn("protected.txt:3:", err.message)
        self.paths.protected.write_text(good + "\n\n# fine\n")
        self.assertEqual(len(lab.load_protected(self.paths.protected)), 1)

    def test_symlinked_registry_refused(self):
        real_file = self.paths.cache / "elsewhere.txt"
        real_file.write_text("")
        self.paths.protected.symlink_to(real_file)
        self.assertEqual(self.code(lab.load_protected, self.paths.protected).code, 2)

    def test_missing_registry_has_no_entries(self):
        self.assertEqual(lab.load_protected(self.paths.protected), [])
        self.assertEqual(lab.open_guard(self.paths).entries, [])

    def test_pre_scenario_check_catches_size_mtime_inode(self):
        base = self.protect_file(kind="registered")
        lab.open_guard(self.paths)                      # untouched: passes
        info = base.stat()

        def stops(detail):
            with self.assertRaises(lab.ProtectedStop) as ctx:
                lab.open_guard(self.paths)
            self.assertEqual(ctx.exception.message,
                             f"STOP protected: {real(base)} registry")
            self.assertIn(detail, ctx.exception.detail)
            self.assertEqual(ctx.exception.code, 1)

        base.chmod(0o644)
        base.write_bytes(BASE_DATA + b"x")              # size
        os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns))
        stops("size")
        base.write_bytes(BASE_DATA)                     # back to the size
        os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns + 1000))
        stops("mtime_ns")
        os.utime(base, ns=(info.st_atime_ns, info.st_mtime_ns))
        lab.open_guard(self.paths)                      # same size, mtime, inode: passes
        copy = base.with_name("c")                      # a copy in its place: inode
        copy.write_bytes(BASE_DATA)
        os.utime(copy, ns=(info.st_atime_ns, info.st_mtime_ns))
        os.replace(copy, base)
        stops("inode")
        base.unlink()
        stops("missing")
        expected = real(base)
        base.symlink_to(self.paths.bases / "else")
        with self.assertRaises(lab.ProtectedStop) as ctx:
            lab.open_guard(self.paths)
        self.assertEqual(ctx.exception.path, str(base))
        self.assertIn("symbolic link", ctx.exception.detail)

    def test_verb_stops_before_it_does_anything(self):
        base = self.protect_file(kind="plain")
        base.chmod(0o644)
        base.write_bytes(BASE_DATA + b"!")
        self.vm()
        code, _out, err = self.main("snapshot", "vm1", "n")
        self.assertEqual(code, 1)
        self.assertIn(f"STOP protected: {real(base)} registry", err)
        self.assertEqual(self.qemu.calls, [])


class BaseProtectTest(ProtCase):
    def stage(self, name="sles", data=BASE_DATA):
        path = self.paths.bases / f"{name}.staging.qcow2"
        path.write_bytes(data)
        return path

    def test_protect_makes_0444_registry_and_pristine(self):
        staging = self.stage()
        code, out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 0, err)
        final = self.paths.bases / "sles.qcow2"
        pristine = self.paths.bases / "sles.pristine.qcow2"
        self.assertFalse(staging.exists())
        self.assertEqual(final.read_bytes(), BASE_DATA)
        self.assertEqual(pristine.read_bytes(), BASE_DATA)
        self.assertEqual(stat_mode(final), 0o444)
        self.assertEqual(stat_mode(pristine), 0o444)
        self.assertNotEqual(final.stat().st_ino, pristine.stat().st_ino)  # a copy
        self.assertEqual(self.qemu.calls, [])
        lines = self.paths.protected.read_text().splitlines()
        self.assertEqual(len(lines), 2)
        for line, path, kind in ((lines[0], final, "registered"), (lines[1], pristine, "pristine")):
            fields = line.split("  ")
            self.assertEqual(len(fields), 6, line)
            info = path.stat()
            self.assertEqual(fields, [f"dev/cache/lab/bases/{path.name}", str(info.st_size),
                                      str(info.st_mtime_ns), str(info.st_ino),
                                      lab.sha256_hex(BASE_DATA), kind])
        self.assertEqual(lab.protected_problems(lab.load_protected(self.paths.protected),
                                                self.root, deep=True, mode=True), [])
        self.assertIn("sha256:" + lab.sha256_hex(BASE_DATA), out)
        self.assertEqual(sorted(p.name for p in self.paths.bases.iterdir()),
                         ["sles.pristine.qcow2", "sles.qcow2"])    # no temp left behind

    def test_protect_a_placed_base_without_staging(self):
        path = self.paths.bases / "sles.qcow2"
        path.write_bytes(BASE_DATA)
        self.assertEqual(self.main("base", "sles", "--protect")[0], 0)
        self.assertEqual(stat_mode(path), 0o444)
        self.assertTrue((self.paths.bases / "sles.pristine.qcow2").exists())

    def test_second_pristine_is_refused_and_nothing_changes(self):
        self.stage()
        self.assertEqual(self.main("base", "sles", "--protect")[0], 0)
        files = [self.paths.bases / "sles.qcow2", self.paths.bases / "sles.pristine.qcow2",
                 self.paths.protected]
        before = self.snapshot_of(*files)
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertIn("pristine copy is made once", err)
        self.assertEqual(self.snapshot_of(*files), before)
        # Even with a new staging file, and with the registry line gone.
        self.stage(data=b"other")
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertEqual((self.paths.bases / "sles.staging.qcow2").read_bytes(), b"other")
        self.assertEqual(self.snapshot_of(*files), before)

    def test_lone_pristine_copy_refuses(self):
        self.stage()
        pristine = self.protect_file("sles.pristine.qcow2", kind="pristine", register=False)
        before = self.snapshot_of(pristine, self.paths.bases / "sles.staging.qcow2")
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertEqual(self.snapshot_of(pristine, self.paths.bases / "sles.staging.qcow2"),
                         before)
        self.assertFalse(self.paths.protected.exists())      # nothing was registered

    def test_already_protected_base_refuses(self):
        base = self.protect_file("sles.qcow2", kind="plain")
        before = self.snapshot_of(base, self.paths.protected)
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertIn("already protected", err)
        self.assertEqual(self.snapshot_of(base, self.paths.protected), before)

    def test_ambiguous_and_missing_files(self):
        self.stage()
        (self.paths.bases / "sles.qcow2").write_bytes(b"x")
        self.assertEqual(self.main("base", "sles", "--protect")[0], 1)
        (self.paths.bases / "sles.qcow2").unlink()
        (self.paths.bases / "sles.staging.qcow2").unlink()
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertIn("no ", err)

    def test_staging_symlink_is_refused(self):
        outside = self.root / "outside.qcow2"
        outside.write_bytes(BASE_DATA)
        (self.paths.bases / "sles.staging.qcow2").symlink_to(outside)
        code, _out, _err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertEqual(stat_mode(outside), 0o644)
        self.assertFalse(self.paths.protected.exists())

    def test_leftover_part_file_stops_the_pristine_copy(self):
        self.stage()
        stray = self.paths.bases / ".sles.pristine.part"
        stray.write_bytes(b"not ours")
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertEqual(stray.read_bytes(), b"not ours")
        self.assertFalse((self.paths.bases / "sles.pristine.qcow2").exists())
        # The base itself is already sealed and registered.
        self.assertEqual([e["kind"] for e in lab.load_protected(self.paths.protected)],
                         ["registered"])

    def test_pristine_is_never_replaced_by_the_link(self):
        # If a pristine file appears after the first check, os.link refuses.
        self.stage()
        digest = None
        orig = lab.make_pristine

        def racing(paths, base_file, dig):
            (paths.bases / "sles.pristine.qcow2").write_bytes(b"planted")
            return orig(paths, base_file, dig)
        with mock.patch.object(lab, "make_pristine", racing):
            code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 1)
        self.assertEqual((self.paths.bases / "sles.pristine.qcow2").read_bytes(), b"planted")

    def test_names(self):
        for name in ("../x", "A", "x.pristine", "x.staging", "x..y", "x/y", "x\n", "-x", ""):
            with self.subTest(name=name):
                err = self.code(lab.protect_base, name, self.root)
                self.assertEqual(err.code, 2)

    def test_mode_selection(self):
        for argv in (["base", "x"], ["base", "x", "--protect", "--register"],
                     ["base", "x", "--protect", "--image", "y"],
                     ["base", "x", "--protect", "--size", "10G"],
                     ["base", "x", "--register", "--image", "y"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.main(*argv)[0], 2)

    def test_not_enough_room_stops_before_any_change(self):
        staging = self.stage()
        with mock.patch.object(lab, "FREE_BYTES", lambda p: 20 * GIB + 10):
            code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 3, err)
        self.assertTrue(staging.exists())
        self.assertEqual(stat_mode(staging), 0o644)
        self.assertFalse(self.paths.protected.exists())


class ConsoleProcess:
    """The stub QEMU of `base --register`: writes its -pidfile when asked,
    `wait` raises KeyboardInterrupt once when asked, then `wait_error` or rc."""

    def __init__(self, argv, rc=0, interrupt=False, write_pid=True, remove_pid=False,
                 wait_error=None, pid=4242):
        self.pid, self.rc, self.interrupt = pid, rc, interrupt
        self.remove_pid, self.wait_error, self.waits = remove_pid, wait_error, 0
        self.pidfile = Path(argv[argv.index("-pidfile") + 1])
        if write_pid:
            self.pidfile.write_text(f"{pid}\n")

    def wait(self):
        self.waits += 1
        if self.interrupt:
            self.interrupt = False
            raise KeyboardInterrupt
        if self.wait_error is not None:
            raise self.wait_error
        if self.remove_pid:
            self.pidfile.unlink()
        return self.rc


class NoReadStdin:
    """A stdin that fails on every read: the tool never reads the console."""

    def _fail(self, *args, **kwargs):
        raise AssertionError("stdin was read")

    read = readline = readlines = fileno = __iter__ = __next__ = _fail


class BaseRegisterTest(ProtCase):
    """LB4-S2: `base NAME --register` (dev/lab/assessment/LB4-s1-register-design.md)."""

    QEMU_PID = 777

    def setUp(self):
        super().setUp()
        self.spawned, self.processes = [], []
        self.options = {}
        self.spawn_error = None
        self.tty = {"stdin": True, "stdout": True}
        self.cmdlines, self.alive = {}, set()
        self.run_rec, self.spawn_rec, self.signal_rec = Recorder(), Recorder(), Recorder()

        def spawn_console(*args, **kwargs):
            self.spawned.append((args, kwargs))
            if self.spawn_error is not None:
                raise self.spawn_error
            process = ConsoleProcess(args[0], **self.options)
            self.processes.append(process)
            return process

        def isatty(stream):
            return self.tty["stdin" if stream is sys.stdin else "stdout"]

        patches = [mock.patch.object(lab, "SPAWN_CONSOLE", spawn_console),
                   mock.patch.object(lab, "ISATTY", isatty),
                   mock.patch.object(lab, "PROC_CMDLINE", lambda pid: self.cmdlines.get(pid, b"")),
                   mock.patch.object(lab, "PID_ALIVE", lambda pid: pid in self.alive),
                   mock.patch.object(lab, "RUN", self.run_rec),
                   mock.patch.object(lab, "SPAWN", self.spawn_rec),
                   mock.patch.object(lab, "SIGNAL", self.signal_rec),
                   mock.patch.object(lab, "INPUT", side_effect=AssertionError("asked"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.pidfile = self.paths.cache / "register-sles.pid"

    def tearDown(self):
        self.assertEqual(self.run_rec.calls, [], "RUN was called")
        self.assertEqual(self.spawn_rec.calls, [], "SPAWN was called")
        self.assertEqual(self.signal_rec.calls, [], "SIGNAL was called")
        self.assertEqual(self.qemu.calls, [])
        super().tearDown()

    stage = BaseProtectTest.stage

    def staging_state(self, path):
        info = os.lstat(path)
        return path.read_bytes(), info.st_mtime_ns, info.st_ino, stat.S_IMODE(info.st_mode)

    def result_lines(self, staging):
        return [f"console ended  sles  {lab.display(staging)}",
                "next: `lab base sles --protect` once the guest is registered and powered off; "
                "run `--register` again to continue"]

    def register(self):
        with contextlib.redirect_stderr(io.StringIO()):
            return lab.register_base("sles", self.root)

    def live_console(self, staging, pid=QEMU_PID):
        self.pidfile.write_text(f"{pid}\n")
        self.alive.add(pid)
        self.cmdlines[pid] = (b"/usr/bin/qemu-system-x86_64\0-pidfile\0" + os.fsencode(self.pidfile)
                              + b"\0-drive\0file=" + os.fsencode(real(staging))
                              + b",if=virtio,format=qcow2\0")

    # (a)
    def test_refused_without_a_terminal(self):
        staging = self.stage()
        before = self.staging_state(staging)
        for stdin, stdout in ((False, True), (True, False), (False, False)):
            with self.subTest(stdin=stdin, stdout=stdout):
                self.tty.update(stdin=stdin, stdout=stdout)
                code, out, err = self.main("base", "sles", "--register")
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertEqual(err, "lab: base --register needs a person at a terminal "
                                      "(stdin and stdout); refused\n")
                self.assertEqual(self.spawned, [])
                self.assertEqual(self.staging_state(staging), before)
                self.assertFalse(self.pidfile.exists())

    def test_terminal_is_checked_before_any_file(self):
        self.tty["stdin"] = False
        code, _out, err = self.main("base", "sles", "--register")   # no staging file either
        self.assertEqual(code, 1)
        self.assertIn("needs a person at a terminal", err)
        code, _out, err = self.main("base", "../x", "--register")   # nor a bad name
        self.assertEqual(code, 1)
        self.assertIn("needs a person at a terminal", err)

    def test_bad_name_is_exit_2(self):
        for name in ("../x", "A", "x.staging", "x/y"):
            with self.subTest(name=name):
                self.assertEqual(self.code(lab.register_base, name, self.root).code, 2)
        self.assertEqual(self.spawned, [])

    # (b)
    def test_missing_or_linked_staging_is_refused(self):
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("is missing", err)
        self.assertIn("base sles --image", err)
        outside = self.root / "outside.qcow2"
        outside.write_bytes(BASE_DATA)
        (self.paths.bases / "sles.staging.qcow2").symlink_to(outside)
        code, _out, err = self.main("base", "sles", "--register")
        self.assertEqual(code, 1)
        self.assertIn("is not a regular file", err)
        self.assertEqual(outside.read_bytes(), BASE_DATA)
        self.assertEqual(stat_mode(outside), 0o644)
        self.assertEqual(self.spawned, [])

    # (c)
    def test_already_protected_is_refused(self):
        staging = self.stage()
        for name in ("sles.pristine.qcow2", "sles.qcow2"):
            with self.subTest(name=name):
                sealed = self.paths.bases / name
                sealed.write_bytes(b"sealed")
                code, _out, err = self.main("base", "sles", "--register")
                self.assertEqual(code, 1)
                self.assertIn(f"{lab.display(sealed)} exists; sles is already protected, "
                              "registration is done once", err)
                self.assertEqual(self.spawned, [])
                self.assertFalse(self.pidfile.exists())
                self.assertEqual(staging.read_bytes(), BASE_DATA)
                sealed.unlink()

    # (d)
    def test_argv_is_the_template(self):
        staging = self.stage()
        self.register()
        self.assertEqual(len(self.spawned), 1)
        args, kwargs = self.spawned[0]
        self.assertEqual(kwargs, {})                    # inherited descriptors, no options
        argv = args[0]
        self.assertEqual(len(args), 1)
        self.assertEqual(argv, [
            "qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", "2",
            "-m", "2048", "-display", "none", "-monitor", "none", "-no-reboot",
            "-serial", "stdio", "-pidfile", real(self.pidfile),
            "-drive", f"file={real(staging)},if=virtio,format=qcow2",
            "-nic", "user,model=virtio-net-pci"])
        for word in ("-netdev", "-net", "-cdrom", "-bios", "-device"):
            self.assertNotIn(word, argv)
        self.assertFalse(any("hostfwd" in a or "readonly" in a or "restrict" in a
                             for a in argv))
        self.assertEqual(argv.count("-drive"), 1)
        self.assertEqual(argv[argv.index("-serial") + 1], "stdio")
        self.assertTrue(argv[argv.index("-pidfile") + 1].endswith("/register-sles.pid"))
        self.assertEqual(argv[argv.index("-nic") + 1], "user,model=virtio-net-pci")

    # (e)
    def test_stdin_is_never_read_and_stdout_holds_only_the_result(self):
        staging = self.stage()
        with mock.patch.object(sys, "stdin", NoReadStdin()):
            code, out, err = self.main("base", "sles", "--register")
        self.assertEqual(code, 0, err)
        self.assertEqual(out.splitlines(), self.result_lines(staging))
        self.assertEqual(err, "lab: console of sles on this terminal; run `poweroff` in the "
                              "guest when done (Ctrl-C ends QEMU at once)\n")

    # (f)
    def test_pidfile_is_removed_in_every_end(self):
        self.stage()
        cases = ({}, {"write_pid": False}, {"remove_pid": True}, {"rc": 1},
                 {"wait_error": OSError(5, "boom")}, {"interrupt": True})
        for options in cases:
            with self.subTest(options=options):
                self.options = options
                code, _out, _err = self.main("base", "sles", "--register")
                self.assertEqual(code, 1 if "rc" in options or "wait_error" in options else 0)
                self.assertFalse(os.path.lexists(self.pidfile))
                self.assertEqual(sorted(p.name for p in self.paths.cache.iterdir()
                                        if p.name.startswith("register-")), [])

    def test_wait_error_propagates_after_cleanup(self):
        self.stage()
        self.options = {"wait_error": OSError(5, "boom")}
        with self.assertRaises(OSError):
            self.register()
        self.assertFalse(self.pidfile.exists())

    # (g)
    def test_exit_codes_and_interrupt(self):
        staging = self.stage()
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual(code, 0, err)
        self.assertEqual(out.splitlines(), self.result_lines(staging))
        self.options = {"rc": 1}
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("qemu exited with status 1", err)
        self.assertIn(f"{lab.display(staging)} is kept", err)
        self.assertEqual(staging.read_bytes(), BASE_DATA)
        self.options = {"interrupt": True}
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.processes[-1].waits, 2)
        self.assertEqual(out.splitlines(), self.result_lines(staging))

    # (h)
    def test_nothing_but_qemu_touches_the_staging_file(self):
        staging = self.stage()
        before = self.staging_state(staging)
        listing = sorted(p.name for p in self.paths.bases.iterdir())
        for options in ({}, {"rc": 1}):
            self.options = options
            self.main("base", "sles", "--register")
            self.assertEqual(self.staging_state(staging), before)
            self.assertFalse(self.paths.protected.exists())
            self.assertFalse(self.paths.registered_lock.exists())
            self.assertFalse((self.paths.bases / "sles.qcow2.from").exists())
            self.assertFalse((self.paths.bases / "sles.pristine.qcow2").exists())
            self.assertEqual(sorted(p.name for p in self.paths.bases.iterdir()), listing)
        self.assertEqual(self.run_rec.calls, [])

    # (i)
    def test_live_console_refuses_and_signals_nothing(self):
        staging = self.stage()
        self.live_console(staging)
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual((code, out), (1, ""))
        self.assertIn(f"a registration console for sles is already running "
                      f"(pid {self.QEMU_PID})", err)
        self.assertEqual(self.spawned, [])
        self.assertEqual(self.pidfile.read_text(), f"{self.QEMU_PID}\n")

    def test_dead_or_reused_pid_file_is_removed(self):
        staging = self.stage()
        seen = []
        for case in ("dead", "sleep", "other qemu"):
            with self.subTest(case=case):
                self.pidfile.write_text("778\n")
                self.alive.discard(778)
                if case == "sleep":
                    self.alive.add(778)
                    self.cmdlines[778] = b"sleep\0" + os.fsencode(real(staging)) + b"\0"
                elif case == "other qemu":
                    self.alive.add(778)
                    self.cmdlines[778] = (b"qemu-system-x86_64\0-drive\0file="
                                          + os.fsencode(real(staging)) + b"x,if=virtio\0")
                self.options = {"write_pid": False}
                orig = lab.SPAWN_CONSOLE

                def check(argv, orig=orig):
                    seen.append(self.pidfile.exists())
                    return orig(argv)
                with mock.patch.object(lab, "SPAWN_CONSOLE", check):
                    code, _out, err = self.main("base", "sles", "--register")
                self.assertEqual(code, 0, err)
                self.assertFalse(self.pidfile.exists())
        self.assertEqual(seen, [False, False, False])     # removed before the boot

    def test_protect_waits_for_the_console(self):
        staging = self.stage()
        self.live_console(staging)
        before = self.staging_state(staging)
        code, out, err = self.main("base", "sles", "--protect")
        self.assertEqual((code, out), (1, ""))
        self.assertIn(f"a registration console for sles is still running (pid {self.QEMU_PID}); "
                      "power the guest off before --protect", err)
        self.assertEqual(self.staging_state(staging), before)
        self.assertFalse(self.paths.protected.exists())
        self.alive.clear()                              # the console is gone: a dead pid file
        code, _out, err = self.main("base", "sles", "--protect")
        self.assertEqual(code, 0, err)
        self.assertFalse(self.pidfile.exists())
        self.assertTrue((self.paths.bases / "sles.pristine.qcow2").exists())
        self.assertEqual(self.spawned, [])

    # (j)
    def test_spawn_failure_and_protected_staging(self):
        self.stage()
        self.spawn_error = FileNotFoundError(2, "No such file or directory")
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("cannot start qemu-system-x86_64: No such file or directory", err)
        self.assertFalse(self.pidfile.exists())
        self.spawn_error = None
        (self.paths.bases / "sles.staging.qcow2").unlink()
        staging = self.protect_file("sles.staging.qcow2", kind="registered", mode=0o644)
        code, out, err = self.main("base", "sles", "--register")
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(err.splitlines()[0], f"STOP protected: {real(staging)} register")
        self.assertEqual(len(self.spawned), 1)          # only the failed spawn above

    # (k)
    def refused(self, items, tool="qemu-system-x86_64"):
        with self.assertRaises(lab.LabError) as ctx:
            lab.guarded_argv(tool, items, self.guard())
        self.assertNotIsInstance(ctx.exception, lab.ProtectedStop)
        self.assertEqual((ctx.exception.code, ctx.exception.cls), (1, "refused"))

    def console_items(self, staging, pid=None, extra=()):
        return ["-pidfile", lab.dst(pid or self.pidfile),
                "-drive", lab.arg(lab.STAGING, staging, "file={},if=virtio,format=qcow2"),
                *extra]

    def test_guard_staging_role(self):
        staging = self.stage()
        argv = lab.guarded_argv("qemu-system-x86_64", self.console_items(staging), self.guard())
        self.assertIn(f"file={real(staging)},if=virtio,format=qcow2", argv)
        overlay = self.vm("vm1") / "overlay.qcow2"
        other = self.paths.downloads / "x.staging.qcow2"
        other.write_bytes(b"x")
        plain = self.paths.bases / "x.qcow2"
        plain.write_bytes(b"x")
        link = self.paths.bases / "l.staging.qcow2"
        link.symlink_to(staging)
        cases = {
            "missing": self.console_items(self.paths.bases / "gone.staging.qcow2",
                                          self.paths.cache / "register-gone.pid"),
            "not bases": self.console_items(other, self.paths.cache / "register-x.pid"),
            "not staging": [lab.dst(self.pidfile), lab.arg(lab.STAGING, plain)],
            "symlink": self.console_items(link, self.paths.cache / "register-l.pid"),
            "two": self.console_items(staging, extra=[lab.arg(lab.STAGING, staging)]),
            "drive": self.console_items(staging, extra=["-drive", lab.drive(overlay)]),
            "src": self.console_items(staging, extra=[lab.src(self.paths.downloads / "x")]),
            "netdev": self.console_items(staging, extra=["-netdev", "user,id=n0"]),
            "net": self.console_items(staging, extra=["-net", "user"]),
            "hostfwd": self.console_items(staging, extra=[
                "-nic", "user,hostfwd=tcp:127.0.0.1:2222-:22"]),
            "vm pid": self.console_items(staging, self.paths.vms / "vm1" / "pid"),
            "other pid": self.console_items(staging, self.paths.cache / "register-x.pid"),
            "two dst": self.console_items(staging, extra=[lab.dst(self.paths.cache / "y")]),
            "no dst": ["-drive", lab.arg(lab.STAGING, staging)],
        }
        for case, items in cases.items():
            with self.subTest(case=case):
                self.refused(items)

    def test_guard_staging_role_never_in_qemu_img(self):
        staging = self.stage()
        for items in (["info", lab.arg(lab.STAGING, staging)],
                      ["check", lab.arg(lab.STAGING, staging)],
                      ["resize", lab.arg(lab.STAGING, staging), "10G"],
                      ["snapshot", "-c", "x", lab.arg(lab.STAGING, staging)]):
            with self.subTest(items=items):
                self.refused(items, tool="qemu-img")

    def test_guard_overlay_argv_still_needs_vms(self):
        overlay = self.vm("vm1") / "overlay.qcow2"
        self.refused(["-drive", lab.drive(overlay), "-pidfile", lab.dst(self.pidfile)])
        argv = lab.guarded_argv("qemu-system-x86_64",
                                ["-drive", lab.drive(overlay),
                                 "-pidfile", lab.dst(self.paths.vms / "vm1" / "pid")],
                                self.guard())
        self.assertEqual(argv[-1], real(self.paths.vms / "vm1" / "pid"))

    # (l)
    def test_base_does_not_handle_signals(self):
        self.assertEqual(lab.INTERRUPT_VERBS, ("run", "up"))
        self.stage()
        self.assertEqual(self.main("base", "sles", "--register")[0], 0)
        self.assertEqual(self.set_signal_calls, [])


def stat_mode(path):
    return os.stat(path).st_mode & 0o777


class BaseImageTest(ProtCase):
    def setUp(self):
        super().setUp()
        self.write_sources(https_row(), SLES_ROW, OCI_ROW,
                           https_row(name="denied-one", url=DEB_URL, approved="no",
                                     family="debian", release="debian13"))
        self.download = self.paths.downloads / "alma9.qcow2"
        self.download.write_bytes(DATA)
        self.staging = self.paths.bases / "alma9.staging.qcow2"
        self.final = self.paths.bases / "alma9.qcow2"

    def test_conversion_argv_staging_and_seal(self):
        code, out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.qemu.argvs(), [
            ["qemu-img", "info", "--output=json", real(self.download)],
            ["qemu-img", "convert", "-f", "qcow2", "-O", "qcow2", real(self.download),
             real(self.staging)]])
        self.assertTrue(all(c["timeout"] for c in self.qemu.calls))
        self.assertFalse(self.staging.exists())
        self.assertEqual(self.final.read_bytes(), CONVERTED)
        self.assertEqual(stat_mode(self.final), 0o444)
        entries = lab.load_protected(self.paths.protected)
        self.assertEqual([(e["path"], e["kind"]) for e in entries],
                         [("dev/cache/lab/bases/alma9.qcow2", "plain")])
        self.assertEqual(lab.protected_problems(entries, self.root, deep=True, mode=True), [])
        self.assertEqual((self.paths.bases / "alma9.qcow2.from").read_text(), "alma9.qcow2\n")
        self.assertEqual(self.download.read_bytes(), DATA)       # the source is untouched
        self.assertEqual(self.urls.calls, [])

    def test_resize_runs_only_on_the_staging_file_and_only_when_asked(self):
        code, _out, err = self.main("base", "alma9", "--image", "image:alma9-genericcloud",
                                    "--size", "10G")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.qemu.argvs(), [
            ["qemu-img", "info", "--output=json", real(self.download)],
            ["qemu-img", "convert", "-f", "qcow2", "-O", "qcow2", real(self.download),
             real(self.staging)],
            ["qemu-img", "resize", real(self.staging), "10G"]])

    def test_the_staging_file_is_the_only_base_path_written(self):
        self.main("base", "alma9", "--image", "alma9-genericcloud", "--size", "20G")
        written = []
        for argv in self.qemu.argvs():
            if argv[1] == "convert":
                written.append(argv[-1])
            if argv[1] == "resize":
                written.append(argv[2])
        self.assertEqual(set(written), {real(self.staging)})

    def test_refusals_leave_everything_as_it_was(self):
        self.final.write_bytes(b"existing base")
        before = self.snapshot_of(self.final, self.download)
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("never overwritten", err)
        self.assertEqual(self.snapshot_of(self.final, self.download), before)
        self.final.unlink()
        self.staging.write_bytes(b"human registration work")
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertEqual(self.staging.read_bytes(), b"human registration work")
        self.staging.unlink()
        (self.paths.bases / "alma9.pristine.qcow2").write_bytes(b"p")
        self.assertEqual(self.main("base", "alma9", "--image", "alma9-genericcloud")[0], 1)
        self.assertEqual(self.qemu.calls, [])

    def test_unapproved_and_unlisted_are_exit_4(self):
        code, _out, _err = self.main("base", "x", "--image", "denied-one")
        self.assertEqual(code, 4)
        code, _out, _err = self.main("base", "x", "--image", "nope")
        self.assertEqual(code, 4)
        lines = self.paths.requests.read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("request  image:denied-one  2026-12-06  base  "))
        self.assertEqual(self.qemu.calls, [])

    def test_missing_download_and_wrong_row(self):
        self.download.unlink()
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("run `lab fetch` first", err)
        self.assertEqual(self.main("base", "deb", "--image", "deb13-oci")[0], 2)
        self.assertEqual(self.main("base", "deb", "--image", "package:rhel:pciutils")[0], 2)
        self.assertEqual(self.qemu.calls, [])

    def test_changed_download_is_not_converted(self):
        self.download.write_bytes(b"tampered")
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("does not match", err)
        self.assertEqual(self.qemu.calls, [])

    def test_unpinned_download_is_compared_with_the_fetch_log(self):
        self.write_sources(https_row(digest="none:no checksum published"))
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("run fetch first", err)
        self.paths.downloads_log.write_text(
            f"2026-12-06T01:12:09Z  image:alma9-genericcloud  {ALMA_URL}  {'0' * 64}  1\n")
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("differs from the sha256 that fetch logged", err)
        self.paths.downloads_log.write_text(
            f"2026-12-06T01:12:09Z  image:alma9-genericcloud  {ALMA_URL}  {DATA_SHA256}  1\n")
        self.assertEqual(self.main("base", "alma9", "--image", "alma9-genericcloud")[0], 0)

    def test_bad_size(self):
        for size in ("1T", "0G", "abc", "10", "1000G", "200G", "-5G"):
            with self.subTest(size=size):
                self.assertEqual(self.main("base", "alma9", "--image", "alma9-genericcloud",
                                           "--size", size)[0], 2)
        self.assertEqual(self.qemu.calls, [])

    def test_failed_conversion_removes_only_its_staging_file(self):
        self.qemu.fail = [0, 1]
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("qemu-img convert", err)
        self.assertEqual(sorted(p.name for p in self.paths.bases.iterdir()), [])
        self.assertFalse(self.paths.protected.exists())

    def test_failed_resize_removes_the_staging_file(self):
        self.qemu.fail = [0, 0, 1]
        code, _out, _err = self.main("base", "alma9", "--image", "alma9-genericcloud",
                                     "--size", "10G")
        self.assertEqual(code, 1)
        self.assertEqual(list(self.paths.bases.iterdir()), [])

    def test_over_the_cache_cap_after_conversion_is_exit_3(self):
        with mock.patch.object(lab, "CACHE_CAP_BYTES", len(DATA) + 10):
            code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 3, err)
        self.assertIn("after cleanup", err)
        self.assertEqual(list(self.paths.bases.iterdir()), [])     # staging removed
        self.assertFalse(self.paths.protected.exists())
        self.assertEqual(self.download.read_bytes(), DATA)

    def test_low_disk_stops_before_converting(self):
        with mock.patch.object(lab, "FREE_BYTES", lambda p: 5 * GIB):
            code, _out, _err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 3)
        self.assertEqual(self.qemu.calls, [])

    def test_a_download_that_is_a_protected_file_stops_the_run(self):
        protected = self.protect_file("other.qcow2", data=DATA, kind="plain")
        self.download.unlink()
        self.download.symlink_to(protected)
        code, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn(f"STOP protected: {real(protected)} convert", err)
        # Only the read-only info call ran (info may name a protected file).
        self.assertEqual(self.qemu.argvs(), [["qemu-img", "info", "--output=json",
                                              real(protected)]])
        self.assertEqual(protected.read_bytes(), DATA)

    def refused_image(self, info_out, text, code=1):
        self.qemu.info_out = info_out
        rc, _out, err = self.main("base", "alma9", "--image", "alma9-genericcloud")
        self.assertEqual(rc, code, err)
        self.assertIn(text, err)
        self.assertEqual(self.qemu.argvs(), [["qemu-img", "info", "--output=json",
                                              real(self.download)]])    # no convert
        self.assertEqual(list(self.paths.bases.iterdir()), [])
        self.assertFalse(self.paths.protected.exists())
        return err

    def test_a_backing_file_in_the_image_is_refused_before_convert(self):
        for key in ("backing-filename", "full-backing-filename"):
            with self.subTest(key=key):
                self.qemu.calls.clear()
                info = json.dumps({"format": "qcow2", key: "/etc/shadow"}).encode()
                err = self.refused_image(info, "refused: image has a backing file")
                self.assertNotIn("/etc/shadow", err)

    def test_a_raw_image_is_refused(self):
        self.refused_image(b'{"format": "raw", "virtual-size": 1}', "refused: image format")
        self.qemu.calls.clear()
        self.refused_image(b'{"virtual-size": 1}', "refused: image format")

    def test_info_output_that_is_not_a_json_object_is_exit_1(self):
        for out in (b"not json", b"", b"[1, 2]", b'"qcow2"'):
            with self.subTest(out=out):
                self.qemu.calls.clear()
                self.refused_image(out, "not a JSON object")

    def test_refused_image_error_class(self):
        self.qemu.info_out = b'{"format": "qcow2", "backing-filename": "x"}'
        guard = lab.open_guard(self.paths)
        with self.assertRaises(lab.LabError) as ctx:
            lab._check_download_image(self.download, guard)
        self.assertEqual((ctx.exception.code, ctx.exception.cls), (1, "refused"))

    def test_registered_sles_row_stays_staged_then_protect_seals_it(self):
        (self.paths.downloads / "sles16.qcow2").write_bytes(DATA)
        code, out, err = self.main("base", "sles16", "--image", "sles16-registered")
        self.assertEqual(code, 0, err)
        staging = self.paths.bases / "sles16.staging.qcow2"
        self.assertEqual(self.qemu.argvs()[1][:4], ["qemu-img", "convert", "-f", "qcow2"])
        self.assertTrue(staging.exists())
        self.assertEqual(stat_mode(staging), 0o644)             # writable: the human registers in it
        self.assertFalse(self.paths.protected.exists())         # not sealed, not registered
        self.assertIn("--register", out)
        self.assertEqual((self.paths.bases / "sles16.qcow2.from").read_text(), "sles16.qcow2\n")
        # The human has registered and powered off: now protect.
        staging.write_bytes(b"registered sles state")
        code, out, err = self.main("base", "sles16", "--protect")
        self.assertEqual(code, 0, err)
        entries = lab.load_protected(self.paths.protected)
        self.assertEqual([(Path(e["path"]).name, e["kind"]) for e in entries],
                         [("sles16.qcow2", "registered"), ("sles16.pristine.qcow2", "pristine")])
        self.assertEqual((self.paths.bases / "sles16.pristine.qcow2").read_bytes(),
                         b"registered sles state")
        self.assertEqual(len(self.qemu.calls), 2)               # protect runs no qemu-img


class OverlayTest(ProtCase):
    def setUp(self):
        super().setUp()
        self.base = self.protect_file("sles.qcow2", kind="registered")
        self.events = self.qemu.events
        self.hooks = []
        patches = [mock.patch.object(lab, "SHUTDOWN_HOOK",
                                     lambda d: self.events.append(("shutdown", Path(d)))),
                   mock.patch.object(lab, "BOOT_HOOK",
                                     lambda d: self.events.append(("boot", Path(d))))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def test_overlay_argv_golden(self):
        overlay = lab.create_overlay("vm1", "sles", self.root)
        self.assertEqual(overlay, self.paths.vms / "vm1" / "overlay.qcow2")
        self.assertEqual(self.qemu.argvs(), [
            ["qemu-img", "create", "-f", "qcow2", "-b", real(self.base), "-F", "qcow2",
             real(overlay)]])
        self.assertEqual(stat_mode(overlay.parent), 0o700)
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_overlay_refusals(self):
        # An unprotected base, a pristine copy, an existing overlay, a bad id.
        (self.paths.bases / "loose.qcow2").write_bytes(b"x")
        self.assertEqual(self.code(lab.create_overlay, "vm1", "loose", self.root).code, 1)
        self.protect_file("sles.pristine.qcow2", kind="pristine")
        self.assertEqual(self.code(lab.create_overlay, "vm1", "sles.pristine", self.root).code, 2)
        self.assertEqual(self.code(lab.create_overlay, "vm1", "absent", self.root).code, 1)
        self.assertEqual(self.code(lab.create_overlay, "../x", "sles", self.root).code, 2)
        self.assertEqual(self.code(lab.create_overlay, "VM", "sles", self.root).code, 2)
        self.assertEqual(self.qemu.calls, [])
        lab.create_overlay("vm2", "sles", self.root)
        err = self.code(lab.create_overlay, "vm2", "sles", self.root)
        self.assertEqual(err.code, 1)
        self.assertIn("never replaced", err.message)
        self.assertEqual(len(self.qemu.calls), 1)

    def test_a_pristine_kind_base_never_backs_an_overlay(self):
        self.protect_file("odd.qcow2", kind="pristine")
        err = self.code(lab.create_overlay, "vm1", "odd", self.root)
        self.assertEqual(err.code, 1)
        self.assertIn("not a protected plain or registered base", err.message)
        err = self.code(lab.start_vm, self.root, "vm1", "odd", "t", "steps", True)
        self.assertEqual(err.code, 1)
        self.assertEqual(self.qemu.calls, [])
        self.assertFalse((self.paths.vms / "vm1").exists())
        self.assertFalse(self.paths.registered_lock.exists())

    def test_overlay_of_a_changed_base_stops(self):
        self.base.chmod(0o644)
        self.base.write_bytes(BASE_DATA + b"x")
        err = self.code(lab.create_overlay, "vm1", "sles", self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertEqual(self.qemu.calls, [])

    def test_failed_create_removes_the_dir_it_made(self):
        self.qemu.fail = [1]
        self.assertEqual(self.code(lab.create_overlay, "vm1", "sles", self.root).code, 1)
        self.assertFalse((self.paths.vms / "vm1").exists())

    def test_snapshot_and_revert_argv_and_order(self):
        folder = self.vm("vm1")
        overlay = folder / "overlay.qcow2"
        for verb, flag in (("snapshot", "-c"), ("revert", "-a")):
            self.events.clear()
            code, out, err = self.main(verb, "vm1", "lab-base")
            self.assertEqual(code, 0, err)
            self.assertEqual(self.events, [
                ("shutdown", folder),
                ("run", ["qemu-img", "snapshot", flag, "lab-base", real(overlay)]),
                ("boot", folder)])
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_boot_hook_runs_even_when_qemu_img_fails(self):
        folder = self.vm("vm1")
        self.qemu.fail = [1]
        code, _out, err = self.main("snapshot", "vm1", "pre-1")
        self.assertEqual(code, 1)
        self.assertEqual([e[0] for e in self.events], ["shutdown", "run", "boot"])

    def test_default_hooks_refuse_before_qemu_img_runs(self):
        self.vm("vm1")
        with mock.patch.object(lab, "SHUTDOWN_HOOK", lab._no_hook), \
                mock.patch.object(lab, "BOOT_HOOK", lab._no_hook):
            code, _out, err = self.main("snapshot", "vm1", "n")
        self.assertEqual(code, 2)
        self.assertIn("not implemented in this slice", err)
        self.assertEqual(self.qemu.calls, [])

    def test_snapshots_only_target_an_overlay_never_a_base(self):
        folder = self.vm("vm1", files=())
        (folder / "overlay.qcow2").symlink_to(self.base)
        code, _out, err = self.main("snapshot", "vm1", "n")
        self.assertEqual(code, 1)
        self.assertIn(f"STOP protected: {real(self.base)} snapshot", err)
        folder2 = self.vm("vm2", files=())
        os.link(self.base, folder2 / "overlay.qcow2")
        code, _out, err = self.main("revert", "vm2", "n")
        self.assertEqual(code, 1)
        self.assertIn("STOP protected:", err)
        self.assertEqual(self.events, [])                        # no hook, no qemu-img
        # A vm id cannot point at a base: the id has no slash and no dot.
        for vm in ("../bases", "bases/x", "sles.qcow2", "."):
            self.assertEqual(self.main("snapshot", vm, "n")[0], 2)
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_missing_overlay_bad_name_and_args(self):
        self.assertEqual(self.main("snapshot", "ghost", "n")[0], 1)
        self.vm("vm1")
        for name in ("", "-d", "a b", "a/b", "n" * 70):
            self.assertEqual(self.main("snapshot", "vm1", name)[0], 2, name)
        self.assertEqual(self.events, [])


class CleanupTest(ProtCase):
    def setUp(self):
        super().setUp()
        self.clock = time.time()
        patch = mock.patch.object(
            lab, "NOW", lambda: datetime.datetime.fromtimestamp(self.clock, datetime.timezone.utc))
        patch.start()
        self.addCleanup(patch.stop)
        write_sources = self.write_sources
        write_sources(SLES_ROW, https_row())
        self.paths.logs.mkdir()

    def put(self, path, size, age_days=0.0, data=None):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if data is not None else b"x" * size)
        stamp = self.clock - age_days * DAY
        os.utime(path, (stamp, stamp))
        return path

    def build(self):
        c, t = self.paths.cache, {}
        t["temp1"] = self.put(self.paths.downloads / ".x.abc.part", 100, 1)
        t["temp2"] = self.put(self.paths.bases / ".y.pristine.part", 100, 1)
        t["fresh"] = self.put(self.paths.downloads / ".z.fresh.part", 100, 0)
        t["done"] = self.put(self.paths.vms / "done" / "overlay.qcow2", 1000)
        self.put(self.paths.vms / "done" / "seed.iso", 7)
        t["live"] = self.put(self.paths.vms / "live" / "overlay.qcow2", 1000)
        self.put(self.paths.vms / "live" / "owner.pid", 5)
        t["kept"] = self.put(self.paths.vms / "kept" / "overlay.qcow2", 1000)
        self.put(self.paths.vms / "kept" / "keep", 1)
        t["log1"] = self.put(self.paths.logs / "run1" / "console.log", 500, 3)
        t["log2"] = self.put(self.paths.logs / "run2" / "console.log", 500, 2)
        t["alma_dl"] = self.put(self.paths.downloads / "alma9.qcow2", 2000, 5)
        t["sles_dl"] = self.put(self.paths.downloads / "sles16.qcow2", 2000, 9)
        t["other_dl"] = self.put(self.paths.downloads / "other.qcow2", 2000, 9)
        t["plain"] = self.protect_file("alma9.qcow2", data=b"p" * 3000, kind="plain")
        self.put(self.paths.bases / "alma9.qcow2.from", 0, data=b"alma9.qcow2\n")
        t["registered"] = self.protect_file("sles16.qcow2", data=b"r" * 3000, kind="registered")
        self.put(self.paths.bases / "sles16.qcow2.from", 0, data=b"sles16.qcow2\n")
        t["pristine"] = self.protect_file("sles16.pristine.qcow2", data=b"r" * 3000,
                                          kind="pristine")
        t["staging"] = self.put(self.paths.bases / "zz.staging.qcow2", 100, 40)
        t["old"] = self.put(self.paths.bases / "old.qcow2", 3000, 40)
        t["old_used"] = self.put(self.paths.bases / "old.qcow2.used", 1, 20)
        t["old_from"] = self.put(self.paths.bases / "old.qcow2.from", 0, data=b"gone.qcow2\n")
        t["recent"] = self.put(self.paths.bases / "recent.qcow2", 3000, 40)
        t["recent_used"] = self.put(self.paths.bases / "recent.qcow2.used", 1, 1)
        t["ro"] = self.put(self.paths.bases / "ro.qcow2", 3000, 40)
        t["ro_used"] = self.put(self.paths.bases / "ro.qcow2.used", 1, 40)
        t["ro"].chmod(0o444)
        t["lock"] = self.put(self.paths.registered_lock, 5)
        t["dlog"] = self.put(self.paths.downloads_log, 5)
        results = self.root / "dev" / "lab" / "results"
        t["result"] = self.put(results / "20261206-3fa9c1d2.json", 50)
        self.clock_base = self.clock
        return t

    def cap(self, value):
        patch = mock.patch.object(lab, "CACHE_CAP_BYTES", value)
        patch.start()
        self.addCleanup(patch.stop)

    def total(self):
        return self.apparent(self.paths.cache)

    def spy(self):
        seen = []
        names = ("unlink", "remove", "rmdir", "rename", "replace", "truncate")
        originals = {n: getattr(os, n) for n in names}
        for name in names:
            def make(n):
                def wrapper(path, *a, **k):
                    seen.append((n, os.fspath(path)))
                    return originals[n](path, *a, **k)
                return wrapper
            patch = mock.patch.object(os, name, make(name))
            patch.start()
            self.addCleanup(patch.stop)
        return seen

    PROTECTED_KEYS = ("plain", "registered", "pristine", "staging", "result", "lock",
                      "dlog", "ro", "recent", "recent_used", "ro_used", "live", "kept",
                      "sles_dl", "other_dl", "fresh")

    def test_end_of_run_removes_temp_files_and_finished_overlays_in_order(self):
        t = self.build()
        self.cap(10 ** 9)
        seen = self.spy()
        result = lab.cleanup(self.root, at_end=True)
        self.assertEqual(result.removed, [
            ("temp files", "downloads/.x.abc.part"),
            ("temp files", "bases/.y.pristine.part"),
            ("finished overlays", "vms/done/overlay.qcow2")])
        self.assertFalse(result.over)
        self.assertEqual([p for n, p in seen if n == "unlink"],
                         [str(t["temp1"]), str(t["temp2"]), str(t["done"])])
        for key in ("fresh", "live", "kept", "log1", "alma_dl", "old"):
            self.assertTrue(t[key].exists(), key)
        self.assertTrue((self.paths.vms / "done" / "seed.iso").exists())

    def test_nothing_is_removed_under_the_cap_unless_at_end(self):
        t = self.build()
        self.cap(10 ** 9)
        before = self.tree()
        result = lab.cleanup(self.root)
        self.assertEqual(result.removed, [])
        self.assertEqual(self.tree(), before)

    def test_cap_cleanup_order_from_recorded_removals(self):
        t = self.build()
        survivors = [t[k] for k in ("temp1", "temp2", "done", "log1", "log2", "alma_dl",
                                    "old", "old_used", "old_from") if False]
        removable = ("temp1", "temp2", "done", "log1", "log2", "alma_dl", "old", "old_used",
                     "old_from")
        keep_total = self.total() - sum(t[k].stat().st_size for k in removable)
        self.cap(keep_total)
        seen = self.spy()
        result = lab.cleanup(self.root)
        self.assertEqual(result.removed, [
            ("temp files", "downloads/.x.abc.part"),
            ("temp files", "bases/.y.pristine.part"),
            ("finished overlays", "vms/done/overlay.qcow2"),
            ("logs", "logs/run1/console.log"),
            ("logs", "logs/run2/console.log"),
            ("downloads turned into bases", "downloads/alma9.qcow2"),
            ("unused bases", "bases/old.qcow2"),
            ("unused bases", "bases/old.qcow2.used"),
            ("unused bases", "bases/old.qcow2.from")])
        self.assertFalse(result.over)
        # The same order in the actual deletions.
        self.assertEqual([p for n, p in seen if n == "unlink"],
                         [str(t[k]) for k in removable])
        steps = [s for s, _p in result.removed]
        self.assertEqual(steps, sorted(steps, key=CLEANUP_ORDER.index))
        # Empty run folders of logs/ are swept; nothing protected was touched.
        self.assertEqual(sorted(p.name for p in self.paths.logs.iterdir()), [])
        for key in self.PROTECTED_KEYS:
            self.assertTrue(t[key].exists(), key)
        # Only deletions: unlink of files, rmdir of the two empty log folders.
        self.assertEqual(sorted(n for n, _p in seen), ["rmdir", "rmdir"] + ["unlink"] * 9)

    def test_cleanup_stops_as_soon_as_the_cache_is_under_its_cap(self):
        t = self.build()
        first_four = ("temp1", "temp2", "done", "log1")
        self.cap(self.total() - sum(t[k].stat().st_size for k in first_four))
        result = lab.cleanup(self.root)
        self.assertEqual([p for _s, p in result.removed], [
            "downloads/.x.abc.part", "bases/.y.pristine.part", "vms/done/overlay.qcow2",
            "logs/run1/console.log"])
        self.assertFalse(result.over)
        self.assertTrue(t["log2"].exists() and t["alma_dl"].exists() and t["old"].exists())

    def test_still_over_after_cleanup_is_exit_3_and_protected_files_stay(self):
        t = self.build()
        before = self.snapshot_of(*(t[k] for k in ("plain", "registered", "pristine")))
        self.cap(100)
        result = lab.cleanup(self.root)
        self.assertTrue(result.over)
        err = self.code(lab.enforce_cache_cap, self.root)
        self.assertEqual(err.code, 3)
        self.assertIn("after cleanup", err.message)
        self.assertEqual(self.snapshot_of(*(t[k] for k in ("plain", "registered", "pristine"))),
                         before)
        # Through the CLI-level budget function the exit is 3 as well.
        for key in self.PROTECTED_KEYS:
            self.assertTrue(t[key].exists(), key)

    def test_unused_base_age_uses_marker_then_ctime(self):
        t = self.build()
        self.cap(0)
        # Without a marker the ctime counts: the file is new, so it stays at first...
        loose = self.put(self.paths.bases / "loose.qcow2", 100)
        lab.cleanup(self.root)
        self.assertTrue(loose.exists())
        # ...and goes once 15 days have passed.
        self.clock += 15 * DAY
        result = lab.cleanup(self.root)
        self.assertIn(("unused bases", "bases/loose.qcow2"), result.removed)
        # A recent marker keeps an old file; the recent marker here is 1 day old at
        # the build clock and is now 16 days old, so it goes with its base.
        self.assertIn(("unused bases", "bases/recent.qcow2"), result.removed)
        self.assertFalse(t["old"].exists())

    def test_marker_keeps_a_base(self):
        t = self.build()
        self.cap(0)
        lab.cleanup(self.root)
        self.assertTrue(t["recent"].exists() and t["recent_used"].exists())
        self.assertTrue(t["ro"].exists())            # no write bit: looks protected

    def test_manual_downloads_and_missing_sources_are_kept(self):
        t = self.build()
        self.cap(0)
        lab.cleanup(self.root)
        self.assertTrue(t["sles_dl"].exists())       # a manual: row's file
        self.assertFalse(t["alma_dl"].exists())
        t2 = self.put(self.paths.downloads / "alma9.qcow2", 100, 5)
        self.paths.sources.unlink()
        lab.cleanup(self.root)
        self.assertTrue(t2.exists())                 # sources.txt unknown: step skipped

    def test_cleanup_never_follows_a_link_to_a_protected_file(self):
        t = self.build()
        self.cap(0)
        link = self.paths.logs / "run1" / "evil.log"
        link.symlink_to(t["registered"])
        self.put(self.paths.logs / "run1" / "a.log", 10, 9)
        err = self.code(lab.cleanup, self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertEqual(t["registered"].read_bytes(), b"r" * 3000)
        hard = self.paths.logs / "run2" / "hard.log"
        link.unlink()
        os.link(t["registered"], hard)
        err = self.code(lab.cleanup, self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertEqual(t["registered"].read_bytes(), b"r" * 3000)

    def test_delete_file_refusals(self):
        t = self.build()
        guard = lab.load_guard(self.paths)
        outside = self.root / "outside.txt"
        outside.write_text("x")
        for victim in (outside, self.paths.cache, self.paths.cache / ".." / "outside.txt",
                       self.paths.protected, self.paths.registered_lock, self.paths.downloads_log):
            with self.subTest(victim=str(victim)):
                with self.assertRaises(lab.LabError):
                    lab.delete_file(self.paths, guard, victim)
        for victim in (t["plain"], t["registered"], t["pristine"]):
            with self.subTest(victim=str(victim)):
                self.assertIsInstance(self.code(lab.delete_file, self.paths, guard, victim),
                                      lab.ProtectedStop)
        # A pristine-named file is refused even without a registry line.
        lone = self.put(self.paths.bases / "lone.pristine.qcow2", 10)
        self.assertIsInstance(self.code(lab.delete_file, self.paths, guard, lone),
                              lab.ProtectedStop)
        self.assertTrue(lone.exists() and outside.exists() and self.paths.protected.exists())
        # A link in the cache is removed, never its target.
        target = self.put(self.root / "target.txt", 5)
        link = self.paths.logs / "l"
        link.symlink_to(target)
        lab.delete_file(self.paths, guard, link)
        self.assertFalse(os.path.lexists(link))
        self.assertTrue(target.exists())

    def test_nothing_outside_the_cache_is_removed(self):
        t = self.build()
        self.cap(0)
        outside = self.put(self.root / "dev" / "lab" / "scenarios" / "x.toml", 5)
        seen = self.spy()
        lab.cleanup(self.root, at_end=True)
        cache = str(self.paths.cache)
        for _name, path in seen:
            self.assertTrue(path.startswith(cache + "/"), path)
        self.assertTrue(outside.exists() and t["result"].exists())


CLEANUP_ORDER = list(lab.CLEANUP_STEPS)


class DestroyTest(ProtCase):
    def setUp(self):
        super().setUp()
        self.base = self.protect_file("sles.qcow2", kind="registered")
        self.pristine = self.protect_file("sles.pristine.qcow2", kind="pristine")

    def full_vm(self, vm="vm1"):
        return self.vm(vm, files=("overlay.qcow2", "seed.iso", "key", "key.pub",
                                  "console.log", "meta.json"))

    def test_destroy_removes_files_and_dir(self):
        folder = self.full_vm()
        before = self.snapshot_of(self.base, self.pristine)
        code, out, err = self.main("destroy", "vm1")
        self.assertEqual(code, 0, err)
        self.assertFalse(folder.exists())
        self.assertIn("destroyed  vm1", out)
        self.assertIn("removed  ", out)
        self.assertEqual(self.snapshot_of(self.base, self.pristine), before)
        self.assertEqual(self.qemu.calls, [])
        other = self.full_vm("vm2")
        self.assertTrue(other.exists())

    def test_refuses_paths_outside_vms(self):
        self.full_vm()
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "f").write_text("x")
        (self.paths.vms / "link").symlink_to(self.paths.bases)
        before = self.tree()
        for victim in ("../bases", "..", ".", "", "/", str(self.paths.bases),
                       str(outside), str(self.paths.vms), "vms/vm1/..",
                       str(self.paths.vms / ".." / "bases"), "link", "VM1", "a b"):
            with self.subTest(victim=victim):
                err = self.code(lab.destroy_vm, victim, self.root)
                self.assertEqual(err.code, 1)
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_accepts_the_absolute_path_of_a_vm_dir(self):
        folder = self.full_vm()
        lab.destroy_vm(str(folder), self.root)
        self.assertFalse(folder.exists())

    def test_protected_entries_stop_and_nothing_is_removed(self):
        folder = self.full_vm()
        (folder / "overlay.qcow2").unlink()
        os.link(self.base, folder / "overlay.qcow2")            # hard link to the base
        before = self.tree()
        err = self.code(lab.destroy_vm, "vm1", self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertEqual(err.message, f"STOP protected: {real(self.base)} destroy")
        self.assertEqual(self.tree(), before)                   # no partial deletion
        (folder / "overlay.qcow2").unlink()
        (folder / "overlay.qcow2").symlink_to(self.pristine)    # symlink to the pristine copy
        err = self.code(lab.destroy_vm, "vm1", self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertEqual(err.path, real(self.pristine))
        self.assertTrue((folder / "seed.iso").exists())
        self.assertEqual(self.pristine.read_bytes(), BASE_DATA)

    def test_pristine_named_file_in_a_vm_dir_is_never_deleted(self):
        folder = self.full_vm()
        lone = folder / "x.pristine.qcow2"
        lone.write_bytes(b"x")
        err = self.code(lab.destroy_vm, "vm1", self.root)
        self.assertIsInstance(err, lab.ProtectedStop)
        self.assertTrue(lone.exists() and (folder / "seed.iso").exists())

    def test_refuses_a_vm_that_may_be_running_and_surprises(self):
        folder = self.full_vm()
        alive = {123}
        # LB1b-10: argv[0] must be qemu-system-x86_64 (was `qemu`).
        cmd = {123: f"qemu-system-x86_64\0file:{real(folder)}/console.log\0".encode()}
        with mock.patch.object(lab, "PID_ALIVE", lambda pid: pid in alive), \
                mock.patch.object(lab, "PROC_CMDLINE", lambda pid: cmd.get(pid, b"")), \
                mock.patch.object(lab, "SIGNAL", Recorder()) as sig:
            (folder / "pid").write_text("123")
            err = self.code(lab.destroy_vm, "vm1", self.root)
            self.assertEqual(err.code, 1)
            self.assertIn("qemu pid 123 is running", err.message)
            self.assertIn("destroy --stale", err.message)
            (folder / "pid").unlink()
            (folder / "owner.pid").write_text("123")
            err = self.code(lab.destroy_vm, "vm1", self.root)
            self.assertEqual(err.code, 1)
            self.assertIn("owner pid 123 is alive", err.message)
            code, _out, err = self.main("destroy", "vm1")
            self.assertEqual(code, 1)
            self.assertIn("owner pid 123 is alive", err)
            self.assertEqual(sig.calls, [])
        (folder / "owner.pid").unlink()
        (folder / "sub").mkdir()
        self.assertEqual(self.code(lab.destroy_vm, "vm1", self.root).code, 1)
        self.assertTrue((folder / "overlay.qcow2").exists())
        self.assertEqual(self.code(lab.destroy_vm, "ghost", self.root).code, 1)

    def test_usage(self):
        self.assertEqual(self.main("destroy")[0], 2)
        self.assertEqual(self.main("destroy", "vm1", "--stale")[0], 2)
        code, out, _err = self.main("destroy", "--stale")
        self.assertEqual((code, out), (0, "no stale vm dirs\n"))

    def test_dead_owner_and_dead_or_foreign_qemu_are_removed(self):
        with mock.patch.object(lab, "PID_ALIVE", lambda pid: pid == 77), \
                mock.patch.object(lab, "PROC_CMDLINE", lambda pid: b"/usr/bin/other\0"):
            folder = self.full_vm()
            (folder / "owner.pid").write_text("123\n")      # dead owner
            (folder / "pid").write_text("77\n")             # alive, not a lab qemu
            lab.destroy_vm("vm1", self.root)
            self.assertFalse(folder.exists())

    def test_a_symlinked_vm_dir_is_not_followed(self):
        target = self.root / "elsewhere"
        target.mkdir()
        (target / "overlay.qcow2").write_text("x")
        (self.paths.vms / "vm9").symlink_to(target)
        self.assertEqual(self.code(lab.destroy_vm, "vm9", self.root).code, 1)
        self.assertTrue((target / "overlay.qcow2").exists())


class StaleTest(ProtCase):
    """LB1-4b2: stale_vms and destroy_stale with stubs only: PID_ALIVE,
    PROC_CMDLINE, SIGNAL, SLEEP and NOW; no process, no signal."""

    def setUp(self):
        super().setUp()
        self.alive, self.signals, self.sleeps = set(), [], []
        self.clock = [T0]
        self.cmdlines = {}              # pid -> bytes
        self.dies_on = {}               # pid -> signal that ends it

        def send(pid, sig):
            self.signals.append((pid, sig, self.clock[0]))
            if self.dies_on.get(pid) == sig:
                self.alive.discard(pid)

        def sleep(seconds):
            self.sleeps.append(seconds)
            self.clock[0] += datetime.timedelta(seconds=seconds)

        patches = [mock.patch.object(lab, "PID_ALIVE", lambda pid: pid in self.alive),
                   mock.patch.object(lab, "PROC_CMDLINE",
                                     lambda pid: self.cmdlines.get(pid, b"")),
                   mock.patch.object(lab, "SIGNAL", send),
                   mock.patch.object(lab, "SLEEP", sleep),
                   mock.patch.object(lab, "NOW", lambda: self.clock[0])]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def tearDown(self):
        for argv in self.qemu.argvs():
            self.assertIn(argv[0], ALLOWED_TOOLS + ("podman",))
        super().tearDown()

    def make(self, name, owner=None, pid=None, keep=False):
        folder = self.vm(name, files=("overlay.qcow2", "seed.iso", "key", "meta.json"))
        if owner is not None:
            (folder / "owner.pid").write_text(f"{owner}\n")
        if pid is not None:
            (folder / "pid").write_text(f"{pid}\n")
        if keep:
            (folder / "keep").write_text("keep\n")
        return folder

    def qemu_of(self, folder, pid):
        self.alive.add(pid)
        self.cmdlines[pid] = (b"qemu-system-x86_64\0-serial\0file:"
                              + os.fsencode(real(folder)) + b"/console.log\0")

    def test_stale_detection(self):
        self.make("dead", owner=111)
        self.make("alive", owner=222)
        self.make("kept", owner=111, keep=True)
        self.make("noowner")
        self.make("garbage", owner="12ab")
        self.make("ct-0123abcd")
        self.make("ct-89abcdef", owner=222)
        self.make("Bad_Name")
        (self.paths.vms / "file-entry").write_text("x")
        target = self.root / "elsewhere"
        target.mkdir()
        (self.paths.vms / "linked").symlink_to(target)
        self.alive.add(222)
        scan = lab.stale_vms(self.root)
        self.assertEqual(scan.stale, ["ct-0123abcd", "dead", "garbage", "noowner"])
        self.assertEqual(scan.skipped, ["linked"])

    def test_no_vms_dir(self):
        self.paths.vms.rmdir()
        self.assertEqual(lab.stale_vms(self.root), ([], []))
        self.assertEqual(lab.destroy_stale(self.root), (["no stale vm dirs"], False))

    def test_destroy_stale_removes_dead_dirs_only(self):
        dead = self.make("dead", owner=111)
        alive = self.make("alive", owner=222)
        kept = self.make("kept", keep=True)
        target = self.root / "elsewhere"
        target.mkdir()
        (target / "overlay.qcow2").write_text("x")
        (self.paths.vms / "linked").symlink_to(target)
        self.alive.add(222)
        code, out, err = self.main("destroy", "--stale")
        self.assertEqual(code, 0, err)
        self.assertFalse(dead.exists())
        self.assertTrue(alive.exists() and kept.exists())
        self.assertTrue((target / "overlay.qcow2").exists())
        self.assertIn("skipped: linked is a symbolic link", out)
        self.assertIn("destroyed  dead", out)
        self.assertEqual(self.signals, [])
        self.assertEqual(self.qemu.calls, [])

    def test_sigterm_ends_the_qemu(self):
        folder = self.make("vm1", owner=111, pid=4321)
        self.qemu_of(folder, 4321)
        self.dies_on[4321] = signal.SIGTERM
        result = lab.destroy_stale(self.root)
        self.assertFalse(result.failed)
        self.assertEqual([(p, s) for p, s, _w in self.signals], [(4321, signal.SIGTERM)])
        self.assertIn("vm1: SIGTERM pid 4321", result.lines)
        self.assertFalse(folder.exists())

    def test_sigkill_30_s_after_sigterm_then_removed(self):
        folder = self.make("vm1", owner=111, pid=4321)
        self.qemu_of(folder, 4321)
        self.dies_on[4321] = signal.SIGKILL
        begin = self.clock[0]
        result = lab.destroy_stale(self.root)
        self.assertEqual([(p, s) for p, s, _w in self.signals],
                         [(4321, signal.SIGTERM), (4321, signal.SIGKILL)])
        self.assertEqual(self.signals[0][2], begin)
        waited = (self.signals[1][2] - self.signals[0][2]).total_seconds()
        self.assertGreaterEqual(waited, 30)
        self.assertLess(waited, 32)
        self.assertFalse(result.failed)
        self.assertFalse(folder.exists())

    def test_qemu_that_survives_sigkill_keeps_the_dir(self):
        folder = self.make("vm1", owner=111, pid=4321)
        self.qemu_of(folder, 4321)
        code, out, _err = self.main("destroy", "--stale")
        self.assertEqual(code, 1)
        self.assertEqual([s for _p, s, _w in self.signals], [signal.SIGTERM, signal.SIGKILL])
        waited = (self.clock[0] - T0).total_seconds()
        self.assertGreaterEqual(waited, 40)
        self.assertLess(waited, 43)
        self.assertIn("vm1: not removed:", out)
        self.assertTrue((folder / "overlay.qcow2").exists())

    def test_a_reused_pid_is_never_signalled(self):
        folder = self.make("vm1", owner=111, pid=4321)
        other = self.make("vm10", owner=222)          # a prefix of the dir name
        self.alive.update({4321, 222})
        self.cmdlines[4321] = (b"qemu-system-x86_64\0file:" + os.fsencode(real(other))
                               + b"/console.log\0")
        result = lab.destroy_stale(self.root)
        self.assertEqual(self.signals, [])
        self.assertIn("vm1: skipped: pid 4321 is not a lab qemu", result.lines)
        self.assertFalse(folder.exists())              # the pid file was stale
        self.assertTrue(other.exists())
        self.cmdlines[4321] = b"/usr/bin/sshd\0" + os.fsencode(real(self.paths.vms))
        folder = self.make("vm2", owner=111, pid=4321)
        lab.destroy_stale(self.root)
        self.assertEqual(self.signals, [])

    def test_only_the_pid_of_the_own_pid_file_is_signalled(self):
        folder = self.make("vm1", owner=222, pid=4321)   # live owner: not stale
        self.qemu_of(folder, 4321)
        self.alive.add(222)
        dead = self.make("vm2", owner=111, pid=9999)    # its qemu is dead
        self.qemu_of(folder, 5555)                       # an unrelated live lab qemu
        result = lab.destroy_stale(self.root)
        self.assertEqual(self.signals, [])
        self.assertTrue(folder.exists())
        self.assertFalse(dead.exists())
        self.assertFalse(result.failed)

    # LB1b-10, finding 7: the identity of a qemu
    def cmd(self, argv0, *args):
        return b"\0".join(os.fsencode(a) for a in (argv0, *args)) + b"\0"

    def stale_with_cmdline(self, raw, name="vm1", pid=4321, dies=True):
        folder = self.make(name, owner=111, pid=pid)
        self.alive.add(pid)
        self.cmdlines[pid] = raw
        if dies:
            self.dies_on[pid] = signal.SIGTERM
        return folder

    def test_a_process_with_the_dir_but_another_argv0_is_never_signalled(self):
        folder = self.make("vm1", owner=111, pid=4321)
        vdir = real(folder)
        for argv0 in ("sleep", "bash", "/bin/sh", "qemu", "qemu-system-aarch64",
                      "qemu-system-x86_64-static", "xqemu-system-x86_64",
                      "/usr/bin/qemu-system-x86_64.sh", ""):
            with self.subTest(argv0=argv0):
                self.alive.add(4321)
                self.cmdlines[4321] = self.cmd(argv0, "-pidfile", f"{vdir}/pid",
                                               f"file:{vdir}/console.log")
                self.assertFalse(lab._is_lab_qemu(folder, 4321))
                self.assertIsNone(lab.lab_qemu_pid(folder))
                lines = []
                lab._kill_stale_qemu(folder, "vm1", lines)
                self.assertEqual(self.signals, [])
                self.assertEqual(lines, ["vm1: skipped: pid 4321 is not a lab qemu"])
        # a shell that runs qemu as a string: argv[0] is the shell
        self.cmdlines[4321] = self.cmd("bash", "-c", f"qemu-system-x86_64 -pidfile {vdir}/pid")
        self.assertFalse(lab._is_lab_qemu(folder, 4321))
        result = lab.destroy_stale(self.root)
        self.assertEqual(self.signals, [])
        self.assertFalse(folder.exists())               # the dir goes, the process is left

    def test_an_argv0_with_a_directory_prefix_passes(self):
        folder = self.make("vm1", owner=111, pid=4321)
        vdir = real(folder)
        for argv0 in ("qemu-system-x86_64", "/usr/bin/qemu-system-x86_64",
                      "./qemu-system-x86_64", "/opt/qemu 9/bin/qemu-system-x86_64"):
            with self.subTest(argv0=argv0):
                self.alive.add(4321)
                self.cmdlines[4321] = self.cmd(argv0, "-serial", f"file:{vdir}/console.log")
                self.assertTrue(lab._is_lab_qemu(folder, 4321))
                self.assertEqual(lab.lab_qemu_pid(folder), 4321)
        self.dies_on[4321] = signal.SIGTERM
        lab.destroy_stale(self.root)
        self.assertEqual([(p, s) for p, s, _w in self.signals], [(4321, signal.SIGTERM)])

    def test_the_dir_must_stand_in_an_argument_as_a_path(self):
        folder = self.make("vm1", owner=111, pid=4321)
        vdir = real(folder)
        self.alive.add(4321)
        good = (f"file:{vdir}/console.log", f"{vdir}/pid",
                f"file={vdir}/overlay.qcow2,if=virtio,format=qcow2",
                f"a=1,b={vdir}/x")
        bad = (f"/backup{vdir}/console.log",         # a longer path that ends like ours
               f"x{vdir}/pid", f"file:/mnt{vdir}/x", f"{vdir}",   # no trailing slash
               f"{vdir}-other/pid", f"--name vm1 {vdir}/",     # a path inside a word
               f"# {vdir}/", "")
        for arg in good:
            with self.subTest(good=arg):
                self.cmdlines[4321] = self.cmd("qemu-system-x86_64", "-x", arg)
                self.assertTrue(lab._is_lab_qemu(folder, 4321))
        for arg in bad:
            with self.subTest(bad=arg):
                self.cmdlines[4321] = self.cmd("qemu-system-x86_64", "-x", arg)
                self.assertFalse(lab._is_lab_qemu(folder, 4321))
        # the dir only in argv[0], or only split over two arguments: no
        self.cmdlines[4321] = self.cmd(f"{vdir}/qemu-system-x86_64", "-x")
        self.assertFalse(lab._is_lab_qemu(folder, 4321))
        self.cmdlines[4321] = self.cmd("qemu-system-x86_64", vdir, "/pid")
        self.assertFalse(lab._is_lab_qemu(folder, 4321))
        self.cmdlines[4321] = b""
        self.assertFalse(lab._is_lab_qemu(folder, 4321))
        self.assertEqual(self.signals, [])

    def test_the_pid_file_must_hold_the_pid(self):
        folder = self.make("vm1", owner=111, pid=4321)
        self.qemu_of(folder, 4322)                      # a lab-looking qemu, other pid
        self.assertFalse(lab._is_lab_qemu(folder, 4322))
        self.qemu_of(folder, 4321)
        self.assertTrue(lab._is_lab_qemu(folder, 4321))
        (folder / "pid").unlink()
        self.assertFalse(lab._is_lab_qemu(folder, 4321))        # no file, no identity
        (folder / "pid").write_text("garbage\n")
        self.assertFalse(lab._is_lab_qemu(folder, 4321))

    def test_a_pid_file_that_is_a_link_gives_no_identity(self):
        folder = self.make("vm1", owner=111)
        (self.root / "pidfile").write_text("4321\n")
        (folder / "pid").symlink_to(self.root / "pidfile")
        self.qemu_of(folder, 4321)
        self.assertFalse(lab._is_lab_qemu(folder, 4321))
        self.assertIsNone(lab.lab_qemu_pid(folder))

    def test_ct_dir_runs_podman_rm_and_is_removed(self):
        folder = self.paths.vms / "ct-0123abcd"
        folder.mkdir()
        (folder / "step.sh").write_text("x")
        (folder / "step.sh").chmod(0o400)
        (folder / "owner.pid").write_text("111\n")
        result = lab.destroy_stale(self.root)
        self.assertEqual(self.qemu.argvs(), [["podman", "rm", "-f", "lab-ct-0123abcd"]])
        self.assertIn("ct-0123abcd: podman rm -f lab-ct-0123abcd done", result.lines)
        self.assertFalse(folder.exists())
        self.assertEqual(self.signals, [])
        folder.mkdir()
        self.qemu.fail = [1]
        result = lab.destroy_stale(self.root)
        self.assertIn("ct-0123abcd: podman rm -f lab-ct-0123abcd failed (ignored)",
                      result.lines)
        self.assertFalse(folder.exists())

    def test_protected_entry_stops(self):
        base = self.protect_file("sles.qcow2", kind="registered")
        folder = self.make("vm1", owner=111)
        (folder / "overlay.qcow2").unlink()
        os.link(base, folder / "overlay.qcow2")
        with self.assertRaises(lab.ProtectedStop):
            lab.destroy_stale(self.root)
        self.assertTrue((folder / "seed.iso").exists())
        self.assertEqual(base.read_bytes(), BASE_DATA)

    def test_registered_lock_released_for_that_vm_only(self):
        self.make("vm1", owner=111)
        self.paths.registered_lock.write_text("vm1 111\n")
        result = lab.destroy_stale(self.root)
        self.assertIn("vm1: released registered.lock", result.lines)
        self.assertFalse(self.paths.registered_lock.exists())
        self.make("vm2", owner=111)
        self.paths.registered_lock.write_text("vm3 111\n")
        lab.destroy_stale(self.root)
        self.assertEqual(self.paths.registered_lock.read_text(), "vm3 111\n")

    def test_single_destroy_releases_the_lock(self):
        self.make("vm1")
        self.paths.registered_lock.write_text("vm1 111\n")
        code, out, err = self.main("destroy", "vm1")
        self.assertEqual(code, 0, err)
        self.assertFalse(self.paths.registered_lock.exists())


class RegisteredLockTest(ProtCase):
    """LB1-4b2: registered.lock with a PID_ALIVE stub."""

    def setUp(self):
        super().setUp()
        self.alive = {os.getpid()}
        patch = mock.patch.object(lab, "PID_ALIVE", lambda pid: pid in self.alive)
        patch.start()
        self.addCleanup(patch.stop)
        self.lock = self.paths.registered_lock

    def test_first_acquire_creates_0600(self):
        self.assertEqual(lab.acquire_registered_lock(self.root, "vm1"), self.lock)
        self.assertEqual(self.lock.read_text(), f"vm1 {os.getpid()}\n")
        self.assertEqual(stat.S_IMODE(self.lock.stat().st_mode), 0o600)

    def test_live_owner_refuses(self):
        lab.acquire_registered_lock(self.root, "vm1")
        err = self.code(lab.acquire_registered_lock, self.root, "vm2")
        self.assertEqual(err.code, 1)
        self.assertIn("vm vm1", err.message)
        self.assertEqual(self.lock.read_text(), f"vm1 {os.getpid()}\n")

    def test_dead_owner_or_garbage_is_replaced(self):
        for old in ("vm1 99999\n", "garbage\n", ""):
            with self.subTest(old=old):
                self.lock.write_text(old)
                lab.acquire_registered_lock(self.root, "vm2")
                self.assertEqual(self.lock.read_text(), f"vm2 {os.getpid()}\n")
                self.assertEqual(stat.S_IMODE(self.lock.stat().st_mode), 0o600)
                self.assertEqual([n for n in os.listdir(self.paths.cache)
                                  if n.startswith(".registered.lock")], [])
                self.lock.unlink()

    def test_release_only_for_the_matching_vm(self):
        lab.acquire_registered_lock(self.root, "vm1")
        self.assertFalse(lab.release_registered_lock(self.root, "vm2"))
        self.assertTrue(self.lock.exists())
        self.assertTrue(lab.release_registered_lock(self.root, "vm1"))
        self.assertFalse(self.lock.exists())
        self.assertFalse(lab.release_registered_lock(self.root, "vm1"))

    def test_symlink_is_never_followed(self):
        victim = self.root / "victim"
        victim.write_text("vm1 1\n")
        self.lock.symlink_to(victim)
        err = self.code(lab.acquire_registered_lock, self.root, "vm1")
        self.assertEqual(err.code, 1)
        self.assertFalse(lab.release_registered_lock(self.root, "vm1"))
        self.assertTrue(self.lock.is_symlink())
        self.assertEqual(victim.read_text(), "vm1 1\n")
        self.lock.unlink()
        dangling = self.root / "nowhere"
        self.lock.symlink_to(dangling)
        self.assertEqual(self.code(lab.acquire_registered_lock, self.root, "vm1").code, 1)
        self.assertFalse(dangling.exists())

    def test_bad_vm_id(self):
        self.assertEqual(self.code(lab.acquire_registered_lock, self.root, "../x").code, 2)
        self.assertFalse(self.lock.exists())

    def test_dead_owner_with_vm_dir_left_refuses(self):
        """LB1-5a: at most one overlay of the registered base (ADR decision 8):
        a lock whose owner is dead still holds while its vm dir exists."""
        self.lock.write_text("vm1 99999\n")
        self.vm("vm1", files=("overlay.qcow2", "keep"))
        err = self.code(lab.acquire_registered_lock, self.root, "vm2")
        self.assertEqual((err.code, err.cls), (1, "environment"))
        self.assertIn("vm1", err.message)
        self.assertEqual(self.lock.read_text(), "vm1 99999\n")
        self.assertEqual([n for n in os.listdir(self.paths.cache)
                          if n.startswith(".registered.lock.")], [])
        shutil.rmtree(self.paths.vms / "vm1")
        lab.acquire_registered_lock(self.root, "vm2")
        self.assertEqual(self.lock.read_text(), f"vm2 {os.getpid()}\n")


class NoDeletePathTest(CleanupTest):
    """No code path deletes or overwrites a registered or pristine file."""

    def test_every_path_leaves_registered_and_pristine_files_alone(self):
        t = self.build()
        keys = ("plain", "registered", "pristine")
        before = self.snapshot_of(*(t[k] for k in keys))
        protected_paths = {str(t[k]) for k in keys}
        seen = self.spy()
        vm = self.vm("vm1", files=("overlay.qcow2", "seed.iso"))
        # cleanup at a cap that forces every step, and at the end of a run
        self.cap(0)
        lab.cleanup(self.root)
        lab.cleanup(self.root, at_end=True)
        # destroy of an ordinary vm, and of one that holds a link to a registered file
        lab.destroy_vm("vm1", self.root)
        bad = self.vm("vm2", files=("seed.iso",))
        os.link(t["registered"], bad / "overlay.qcow2")
        self.assertIsInstance(self.code(lab.destroy_vm, "vm2", self.root), lab.ProtectedStop)
        # base reruns: --protect over a protected base and over a pristine copy,
        # --image over an existing base
        self.assertEqual(self.main("base", "sles16", "--protect")[0], 1)
        self.assertEqual(self.main("base", "alma9", "--protect")[0], 1)
        self.assertEqual(self.main("base", "alma9", "--image", "alma9-genericcloud")[0], 1)
        # overlay creation and snapshot only ever write overlays
        lab.create_overlay("vm3", "sles16", self.root)
        for name, path in seen:
            self.assertNotIn(path, protected_paths, (name, path))
        self.assertEqual(self.snapshot_of(*(t[k] for k in keys)), before)
        for argv in self.qemu.argvs():
            if argv[1] in ("convert", "resize", "snapshot"):
                self.assertNotIn(argv[-1], {real(t[k]) for k in keys})


class ListTest(ProtCase):
    def test_list_is_read_only(self):
        base = self.protect_file("sles.qcow2", kind="registered")
        self.protect_file("sles.pristine.qcow2", kind="pristine")
        (self.paths.bases / "loose.qcow2").write_bytes(b"x")
        (self.paths.bases / "n.staging.qcow2").write_bytes(b"y")
        (self.paths.bases / "note.txt").write_text("ignored")
        self.vm("vm1")
        (self.paths.vms / "vm1" / "owner.pid").write_text("1")
        self.write_sources(https_row(), SLES_ROW, OCI_ROW,
                           https_row(name="denied-one", url=DEB_URL, approved="no",
                                     family="debian", release="debian13"), PACKAGE_ROW.format(approved="yes"))
        (self.paths.downloads / "alma9.qcow2").write_bytes(DATA)
        self.results.mkdir()
        (self.results / "20261206-3fa9c1d2.json").write_text("{}")
        before = self.tree()
        code, out, err = self.main("list")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.qemu.calls, [])
        lines = out.splitlines()
        self.assertEqual(lines[0], "vms:")
        self.assertIn("  vm1  overlay 10  owner.pid yes", lines)
        self.assertIn("  sles.qcow2  %d  registered" % base.stat().st_size, lines)
        self.assertIn("  sles.pristine.qcow2  %d  pristine" % len(BASE_DATA), lines)
        self.assertIn("  loose.qcow2  1  unprotected", lines)
        self.assertIn("  n.staging.qcow2  1  staging", lines)
        self.assertNotIn("note.txt", out)
        self.assertIn("  image:alma9-genericcloud  rhel rhel9  allowed  alma9.qcow2 present", lines)
        self.assertIn("  image:sles16-registered  sles sles16  allowed  sles16.qcow2 missing", lines)
        self.assertIn("  image:deb13-oci  debian debian13  allowed  podman storage", lines)
        self.assertIn("  image:denied-one  debian debian13  needs approval  "
                      "debian-13.qcow2 missing", lines)
        self.assertNotIn("pciutils", out)
        self.assertIn("results:", lines)
        self.assertIn("  20261206-3fa9c1d2", lines)

    def test_one_section_and_empty(self):
        code, out, _err = self.main("list", "vms")
        self.assertEqual((code, out), (0, "vms:\n  (none)\n"))
        code, out, _err = self.main("list", "bases")
        self.assertEqual(out, "bases:\n  (none)\n")
        self.assertEqual(self.main("list", "nonsense")[0], 2)

    def test_names_are_data(self):
        (self.paths.bases / "evil\x1b[31m.qcow2").write_bytes(b"x")
        code, out, _err = self.main("list", "bases")
        self.assertNotIn("\x1b", out)


class AppendLineSecurityTest(ProtCase):
    def test_symlink_and_hard_link_are_refused(self):
        base = self.protect_file(kind="registered")
        before = self.snapshot_of(base)
        log = self.paths.downloads_log
        log.symlink_to(base)
        err = self.code(lab.append_line, log, "line")
        self.assertEqual(err.code, 1)
        self.assertEqual(self.snapshot_of(base), before)
        log.unlink()
        os.link(base, log)
        err = self.code(lab.append_line, log, "line")
        self.assertEqual(err.code, 1)
        self.assertEqual(self.snapshot_of(base), before)

    def test_symlink_and_hard_link_to_a_writable_file_are_refused_too(self):
        # Not only the 0444 permission protects: the open itself refuses the link.
        victim = self.paths.cache / "victim.txt"
        victim.write_bytes(b"keep\n")
        log = self.paths.downloads_log
        log.symlink_to(victim)
        self.assertEqual(self.code(lab.append_line, log, "line").code, 1)
        self.assertEqual(victim.read_bytes(), b"keep\n")
        log.unlink()
        os.link(victim, log)
        self.assertEqual(self.code(lab.append_line, log, "line").code, 1)
        self.assertEqual(victim.read_bytes(), b"keep\n")

    def test_requests_file_symlink_to_a_protected_file(self):
        base = self.protect_file(kind="registered")
        before = self.snapshot_of(base)
        self.paths.requests.symlink_to(base)
        code, _out, err = self.main("fetch", "unlisted-image")
        self.assertEqual(code, 1)
        self.assertEqual(self.snapshot_of(base), before)

    def test_appends_and_adds_a_missing_final_newline(self):
        path = self.paths.cache / "a.log"
        lab.append_line(path, "one")
        path.write_bytes(path.read_bytes() + b"two")
        lab.append_line(path, "three")
        self.assertEqual(path.read_bytes(), b"one\ntwo\nthree\n")

    def test_not_a_regular_file(self):
        folder = self.paths.cache / "dir.log"
        folder.mkdir()
        self.assertEqual(self.code(lab.append_line, folder, "x").code, 1)


class AnchorTest(ProtCase):
    def test_a_trailing_newline_is_not_part_of_an_item_name(self):
        for text in ("image:alma9\n", "package:rhel:pciutils\n", "image:x\nrequest  y"):
            with self.subTest(text=text):
                err = self.code(lab.require_item, text, "fetch", self.root)
                self.assertEqual(err.code, 2)
        self.assertFalse(self.paths.requests.exists())
        self.assertEqual(self.code(lab.fetch_items, ["alma9\n"]).code, 2)
        self.assertEqual(self.main("fetch", "alma9\n")[0], 2)
        self.assertFalse(self.paths.requests.exists())

    def test_regexes_reject_a_trailing_newline(self):
        for regex in (lab.IMAGE_NAME_RE, lab.FILE_NAME_RE, lab.PACKAGE_NAME_RE, lab.ITEM_RE,
                      lab.DATE_RE, lab.HEX64_RE, lab.ISO_RE, lab.PLACEHOLDER_VALUE_RE):
            self.assertIsNone(regex.match("a1\n"), regex.pattern)
        self.assertIsNone(lab.HEX64_RE.match("a" * 64 + "\n"))
        self.assertIsNone(lab.OCI_RE.match("oci://docker.io/library/debian:13\n"))
        self.assertIsNone(lab.HTTPS_RE.match("https://example.org/a\n"))

    def test_an_oci_registry_cannot_start_like_an_option(self):
        for locator in ("oci://-x.io/library/debian:13", "oci://--tls-verify/a:b",
                        "oci://.x.io/a:b"):
            row = f"image | deb13-oci | debian | debian13 | {locator} | none:x | 200 | no | yes"
            err = self.code(lab.parse_source_line, row, "sources.txt:1")
            self.assertEqual(err.code, 2)
        ok = "image | deb13-oci | debian | debian13 | oci://docker.io/library/debian:13 | none:x | 200 | no | yes"
        self.assertEqual(lab.parse_source_line(ok, "x")["name"], "deb13-oci")


class PipeChild:
    """A fake child for the POPEN seam: the three streams are os.pipe ends in
    this process, so no program runs. The test writes the child's output into
    `out_w` / `err_w` (and closes them for EOF) and reads what the tool sent
    on stdin from `in_r`. wait() answers `returncode` (None: still running)."""

    def __init__(self, argv, kwargs, pid=7777):
        self.argv, self.kwargs, self.pid = list(argv), kwargs, pid
        out_r, self.out_w = os.pipe()
        err_r, self.err_w = os.pipe()
        self.stdout = os.fdopen(out_r, "rb", buffering=0)
        self.stderr = os.fdopen(err_r, "rb", buffering=0)
        self.stdin = self.in_r = None
        if kwargs.get("stdin") == subprocess.PIPE:
            self.in_r, in_w = os.pipe()
            self.stdin = os.fdopen(in_w, "wb", buffering=0)
        self.returncode = None
        self.threads = []

    def finish(self, out=b"", err=b"", code=0):
        """Set the exit code, then write the output (pipes hold 64 KiB: more
        goes through a thread) and close the write ends. The code comes first:
        wait() does not block, so a reader that sees both EOFs before the code
        is set would take the child for a timeout (F-1)."""
        self.returncode = code
        for fd, data in ((self.out_w, out), (self.err_w, err)):
            self.feed(fd, data, close=True)

    def feed(self, fd, data, close=False):
        def work():
            try:
                view = memoryview(data)
                while len(view):
                    view = view[os.write(fd, view[:4096]):]
            except OSError:
                pass
            finally:
                if close:
                    os.close(fd)
        if len(data) < 32 * 1024:
            work()
        else:
            thread = threading.Thread(target=work, daemon=True)
            thread.start()
            self.threads.append(thread)

    def wait(self, timeout=None):
        if self.returncode is None:
            raise subprocess.TimeoutExpired(self.argv, timeout)
        return self.returncode

    def kill(self):
        raise AssertionError("kill: _run must kill the group")

    def cleanup(self):
        for thread in self.threads:
            thread.join(5)
        for stream in (self.stdout, self.stderr, self.stdin):
            if stream is not None:
                with contextlib.suppress(OSError):
                    stream.close()
        for fd in (self.out_w, self.err_w, self.in_r):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


class PipeChildTest(unittest.TestCase):
    def test_finish_sets_the_exit_code_before_it_closes_a_pipe(self):
        # F-1: wait() answers at once, so the code must be there before an EOF.
        child = PipeChild(["tool"], {})
        self.addCleanup(child.cleanup)
        seen, real_close = [], os.close

        def close(fd):
            seen.append(child.returncode)
            real_close(fd)
        with mock.patch.object(os, "close", close):
            child.finish(b"out", b"err", 3)
        self.assertEqual(seen, [3, 3])
        self.assertEqual(child.wait(), 3)


class StreamingRunTest(unittest.TestCase):
    """The real `_run`, driven through the POPEN and KILLPG seams: a fake
    child on os.pipe ends; no subprocess, no signal."""

    def setUp(self):
        lab.interrupt_reset()           # LB1b-10: no record of an earlier test
        self.addCleanup(lab.interrupt_reset)
        self.children, self.killed = [], []
        self.script = lambda child: child.finish(b"", b"", 0)

        def popen(argv, **kwargs):
            child = PipeChild(argv, kwargs)
            self.children.append(child)
            self.script(child)
            return child

        def killpg(pgid, sig):
            self.killed.append((pgid, sig))
            for child in self.children:
                if child.pid == pgid:
                    child.returncode = -sig
        patches = [mock.patch.object(lab, "POPEN", popen),
                   mock.patch.object(lab, "KILLPG", killpg),
                   mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(lambda: [c.cleanup() for c in self.children])

    def test_normal_run_returns_exact_output_and_code(self):
        self.script = lambda child: child.finish(b"out\n\x00\xff", b"err\n", 3)
        done = lab._run(["tool", "a b", "-x"], timeout=5)
        self.assertEqual((done.returncode, done.stdout, done.stderr),
                         (3, b"out\n\x00\xff", b"err\n"))
        self.assertEqual((done.stdout_truncated, done.stderr_truncated, done.killed),
                         (False, False, None))
        self.assertEqual(done.read_bytes, 10)
        self.assertEqual(self.killed, [])

    def test_popen_arguments_no_shell_own_session_no_terminal(self):
        lab._run(["qemu-img", "info", "/x"], timeout=5, env={"PATH": "/usr/bin"})
        child = self.children[0]
        self.assertEqual(child.argv, ["qemu-img", "info", "/x"])
        kwargs = child.kwargs
        self.assertIs(kwargs["stdin"], subprocess.DEVNULL)
        self.assertEqual((kwargs["stdout"], kwargs["stderr"]),
                         (subprocess.PIPE, subprocess.PIPE))
        self.assertIs(kwargs["start_new_session"], True)
        self.assertEqual(kwargs["env"], {"PATH": "/usr/bin"})
        self.assertNotIn("shell", kwargs)

    def test_keeps_at_most_the_cap_and_counts_the_rest(self):
        self.script = lambda child: child.finish(b"a" * 5000, b"b" * 300, 0)
        done = lab._run(["tool"], timeout=5, max_bytes=100)
        self.assertEqual((done.stdout, done.stderr), (b"a" * 100, b"b" * 100))
        self.assertEqual((done.stdout_truncated, done.stderr_truncated), (True, True))
        self.assertTrue(done.truncated)
        self.assertEqual(done.read_bytes, 5300)
        self.assertIsNone(done.killed)
        self.assertEqual(self.killed, [])

    def test_exactly_the_cap_is_not_truncated(self):
        self.script = lambda child: child.finish(b"a" * 100, b"", 0)
        done = lab._run(["tool"], timeout=5, max_bytes=100)
        self.assertEqual((len(done.stdout), done.stdout_truncated), (100, False))

    def test_default_cap_is_64_kib_and_big_output_is_discarded(self):
        self.script = lambda child: child.finish(b"x" * (300 * 1024), b"", 0)
        done = lab._run(["tool"], timeout=10)
        self.assertEqual(lab.STEP_READ_MAX_BYTES, 64 * 1024)
        self.assertEqual(len(done.stdout), 64 * 1024)
        self.assertTrue(done.stdout_truncated)
        self.assertEqual(done.read_bytes, 300 * 1024)
        self.assertIsNone(done.killed)

    def test_tool_cap_is_one_mib_and_the_ceiling_64_mib(self):
        self.assertEqual(lab.TOOL_READ_MAX_BYTES, 1024 * 1024)
        self.assertEqual(lab.RUN_CEILING_BYTES, 64 * 1024 * 1024)
        self.assertEqual(lab.OUTPUT_CAP_REASON, "output cap")

    def test_past_the_ceiling_kills_the_process_group(self):
        def script(child):                  # output, but the child never ends
            child.feed(child.out_w, b"o" * 6000)
            child.feed(child.err_w, b"e" * 100)
        self.script = script
        done = lab._run(["tool"], timeout=30, max_bytes=50, ceiling=1000)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])
        self.assertEqual(done.killed, "output cap")
        self.assertEqual(done.returncode, -signal.SIGKILL)
        self.assertLessEqual(len(done.stdout), 50)
        self.assertTrue(done.stdout_truncated)
        self.assertGreater(done.read_bytes, 1000)
        self.assertLessEqual(done.read_bytes, 1000 + lab.RUN_CHUNK_BYTES)

    def test_a_read_never_asks_for_more_than_one_chunk(self):
        sizes = []
        real = os.read

        def spy(fd, size):
            sizes.append(size)
            return real(fd, size)
        self.script = lambda child: child.finish(b"x" * (200 * 1024), b"", 0)
        with mock.patch.object(os, "read", spy):
            lab._run(["tool"], timeout=10, max_bytes=10)
        self.assertTrue(sizes)
        self.assertLessEqual(max(sizes), lab.RUN_CHUNK_BYTES)

    def test_timeout_kills_the_group_and_keeps_the_partial_output(self):
        def script(child):                  # output so far, then silence
            child.feed(child.out_w, b"part")
            child.feed(child.err_w, b"warn")
        self.script = script
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired) as ctx:
            lab._run(["tool"], timeout=0.2)
        self.assertLess(time.monotonic() - start, 5)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])
        self.assertEqual((ctx.exception.output, ctx.exception.stderr), (b"part", b"warn"))
        self.assertEqual(ctx.exception.timeout, 0.2)

    def test_timeout_counts_wall_clock_even_when_the_pipes_stay_open(self):
        # A noisy child must not stretch the deadline: data keeps arriving.
        def script(child):
            child.feed(child.out_w, b"x" * 1000)
            child.stop = threading.Event()

            def spam():
                while not child.stop.wait(0.005):
                    try:
                        os.write(child.out_w, b"y" * 100)
                    except OSError:
                        return
            thread = threading.Thread(target=spam, daemon=True)
            thread.start()
            child.threads.append(thread)
        self.script = script
        with self.assertRaises(subprocess.TimeoutExpired):
            lab._run(["tool"], timeout=0.3, max_bytes=50, ceiling=10 ** 9)
        self.children[0].stop.set()
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])

    def test_exit_with_the_pipes_open_waits_only_until_the_deadline(self):
        def script(child):                  # the pipes stay open (a grandchild holds them)
            child.returncode = 0
        self.script = script
        with self.assertRaises(subprocess.TimeoutExpired):
            lab._run(["tool"], timeout=0.2)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])

    def test_stdin_larger_than_a_pipe_buffer_does_not_deadlock(self):
        data = bytes(range(256)) * 4096          # 1 MiB, far over the 64 KiB pipe
        received = bytearray()

        def script(child):
            self.assertIs(child.kwargs["stdin"], subprocess.PIPE)

            def drain():                          # the child reads all, then answers
                while len(received) < len(data):
                    chunk = os.read(child.in_r, 8192)
                    if not chunk:
                        break
                    received.extend(chunk)
                child.finish(b"read %d" % len(received), b"", 0)
            thread = threading.Thread(target=drain, daemon=True)
            thread.start()
            child.threads.append(thread)
        self.script = script
        done = lab._run(["ssh", "x"], timeout=20, input=data)
        self.assertEqual(bytes(received), data)
        self.assertEqual((done.returncode, done.stdout), (0, b"read 1048576"))
        self.assertEqual(self.killed, [])

    def test_stdin_nobody_reads_ends_at_the_timeout(self):
        # No reader on stdin: a blocking writer would hang for ever.
        self.script = lambda child: None
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            lab._run(["ssh", "x"], timeout=0.3, input=b"z" * (1024 * 1024))
        self.assertLess(time.monotonic() - start, 5)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])

    def test_child_that_closes_stdin_early_is_not_an_error(self):
        def script(child):
            os.close(child.in_r)
            child.in_r = None
            child.finish(b"done", b"", 0)
        self.script = script
        done = lab._run(["ssh", "x"], timeout=5, input=b"q" * 100000)
        self.assertEqual((done.returncode, done.stdout), (0, b"done"))

    def test_empty_input_closes_stdin(self):
        self.script = lambda child: child.finish(b"", b"", 0)
        lab._run(["ssh", "x"], timeout=5, input=b"")
        self.assertIs(self.children[0].kwargs["stdin"], subprocess.PIPE)
        self.assertEqual(os.read(self.children[0].in_r, 10), b"")     # EOF

    def test_popen_failure_propagates_as_oserror(self):
        with mock.patch.object(lab, "POPEN", side_effect=FileNotFoundError(2, "no tool")):
            with self.assertRaises(OSError):
                lab._run(["nope"], timeout=5)

    def test_an_exception_while_reading_kills_the_group(self):
        self.script = lambda child: child.feed(child.out_w, b"x")
        with mock.patch.object(os, "read", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                lab._run(["tool"], timeout=5)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])

    # LB1b-10: the read loop is a safe point
    def test_a_stop_signal_kills_the_group_and_raises_interrupted(self):
        self.script = lambda child: child.feed(child.out_w, b"partial")   # never ends
        lab.request_interrupt(signal.SIGTERM)
        with self.assertRaises(lab.Interrupted) as ctx:
            lab._run(["tool"], timeout=30)
        self.assertEqual(ctx.exception.signal_name, "SIGTERM")
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])

    def test_the_read_loop_wakes_at_least_every_second(self):
        import selectors
        waits, real = [], selectors.DefaultSelector.select

        def select(selector, timeout=None):
            waits.append(timeout)
            result = real(selector, timeout)
            if len(waits) == 2:
                lab.request_interrupt(signal.SIGHUP)    # the handler ran during select
            return result

        self.script = lambda child: None                # silent child, no deadline
        with mock.patch.object(selectors.DefaultSelector, "select", select):
            with self.assertRaises(lab.Interrupted) as ctx:
                lab._run(["tool"], timeout=None)
        self.assertEqual(ctx.exception.signal_name, "SIGHUP")
        self.assertEqual(waits, [lab.INTERRUPT_POLL_S] * 2)
        self.assertEqual(self.killed, [(7777, signal.SIGKILL)])
        waits.clear()
        self.script = lambda child: child.finish(b"ok", b"", 0)
        lab.interrupt_reset()
        with mock.patch.object(selectors.DefaultSelector, "select", select):
            lab._run(["tool"], timeout=0.4)
        self.assertTrue(waits and all(w <= lab.INTERRUPT_POLL_S for w in waits))

    def test_no_signal_means_no_change_for_a_normal_run(self):
        self.script = lambda child: child.finish(b"out", b"", 0)
        self.assertEqual(lab._run(["tool"], timeout=5).stdout, b"out")
        self.assertEqual(self.killed, [])

    def test_kill_group_ignores_a_gone_group_and_never_signals_pid_1(self):
        def gone(pgid, sig):
            raise ProcessLookupError(3, "No such process")
        with mock.patch.object(lab, "KILLPG", gone):
            lab._kill_group(types.SimpleNamespace(pid=4321))
        for pid in (0, 1, -5, None):
            lab._kill_group(types.SimpleNamespace(pid=pid))
        self.assertEqual(self.killed, [])

    def test_seams_default_to_the_real_functions(self):
        with mock.patch.object(subprocess, "Popen") as popen:
            lab._popen(["x"], stdin=1)
        popen.assert_called_once_with(["x"], stdin=1)


class MainErrorTest(ProtCase):
    def test_an_oserror_is_exit_1_not_a_traceback(self):
        with mock.patch.object(lab, "list_lines", side_effect=OSError("disk gone")):
            code, _out, err = self.main("list")
        self.assertEqual(code, 1)
        self.assertIn("disk gone", err)


class BsdSumsTest(FetchCase):
    BSD = (f"# alma9.qcow2: 1234 bytes\nSHA256 (alma9.qcow2) = {DATA_SHA256.upper()}\n"
           f"SHA256 (alma9.qcow2.sig) = {'1' * 64}\n").encode()

    def test_parse(self):
        self.assertEqual(lab.parse_sums(self.BSD.decode(), "alma9.qcow2"),
                         ("sha256", DATA_SHA256))
        hex512 = "b" * 128
        self.assertEqual(lab.parse_sums(f"SHA512 (f.qcow2) = {hex512}\n", "f.qcow2"),
                         ("sha512", hex512))
        mixed = f"{'a' * 64}  f.qcow2\nSHA256 (f.qcow2) = {'a' * 64}\n"
        self.assertEqual(lab.parse_sums(mixed, "f.qcow2"), ("sha256", "a" * 64))
        for text in (f"SHA256 (f.qcow2) = {'a' * 63}\n",          # wrong length
                     f"SHA256 (f.qcow2) = {'a' * 128}\n",         # tag and length disagree
                     f"SHA512 (f.qcow2) = {'a' * 64}\n",
                     f"MD5 (f.qcow2) = {'a' * 32}\n",
                     f"SHA256 (other.qcow2) = {'a' * 64}\n",
                     f"SHA256 f.qcow2 = {'a' * 64}\n",
                     f"{'a' * 64}  f.qcow2\nSHA256 (f.qcow2) = {'b' * 64}\n"):
            with self.subTest(text=text):
                self.assertEqual(self.code(lab.parse_sums, text, "f.qcow2").code, 1)

    def test_fetch_with_a_bsd_checksum_file(self):
        self.write_sources(https_row(digest=f"sums:{SUMS_URL}:alma9.qcow2"))
        self.urls.routes[SUMS_URL] = [self.BSD]
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.downloads(), ["alma9.qcow2"])
        self.urls.routes[SUMS_URL] = [self.BSD.replace(DATA_SHA256.upper().encode(), b"2" * 64)]
        (self.paths.downloads / "alma9.qcow2").unlink()
        self.urls.routes[ALMA_URL] = [DATA]
        code, out = self.fetch("alma9-genericcloud")
        self.assertEqual(code, 1)
        self.assertIn("digest mismatch", out)
        self.assertEqual(self.downloads(), [])


PUBKEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIB7xq0Yh3k9t2mJ8bW1cQ4vP6sN0aZ5rL2eD7fG9hK1m lab-vm1"
CARD_COMMAND = "sysctl -w vm.swappiness=10"


class VmBuilderTest(ProtCase):
    """LB1-4a1: pure VM builders. No process, no socket; RUN stays unused."""

    def setUp(self):
        super().setUp()
        self.base = self.protect_file("sles.qcow2", kind="registered")
        self.vdir = self.vm("vm1", files=())
        self.rd = Path(real(self.vdir))
        self.g = self.guard()

    def tearDown(self):
        self.assertEqual(self.qemu.calls, [], "a builder called RUN")
        super().tearDown()

    def refused(self, func, *args, code=None):
        exc = self.code(func, *args)
        self.assertNotIsInstance(exc, lab.ProtectedStop)
        if code is not None:
            self.assertEqual(exc.code, code)
        return exc

    def qemu_golden(self, port, restrict):
        net = f"user,id=n0,hostfwd=tcp:127.0.0.1:{port}-:22" + (",restrict=on" if restrict else "")
        return ["qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host",
                "-smp", "2", "-m", "2048", "-display", "none", "-no-reboot",
                "-serial", f"file:{self.rd / 'console.log'}",
                "-pidfile", str(self.rd / "pid"),
                "-drive", f"file={self.rd / 'overlay.qcow2'},if=virtio,format=qcow2",
                "-drive", f"file={self.rd / 'seed.iso'},media=cdrom,readonly=on,format=raw",
                "-netdev", net, "-device", "virtio-net-pci,netdev=n0"]

    # vm_paths
    def test_vm_paths(self):
        vp = lab.vm_paths(self.root, "vm1")
        d = self.paths.vms / "vm1"
        self.assertEqual(vp.dir, d)
        self.assertEqual(vp.vm, "vm1")
        got = {k: getattr(vp, k) for k in ("overlay", "seed", "key", "key_pub", "console",
                                           "pid", "owner_pid", "meta")}
        self.assertEqual(got, {"overlay": d / "overlay.qcow2", "seed": d / "seed.iso",
                               "key": d / "key", "key_pub": d / "key.pub",
                               "console": d / "console.log", "pid": d / "pid",
                               "owner_pid": d / "owner.pid", "meta": d / "meta.json"})

    def test_vm_id_regex_rejects_escapes(self):
        for bad in ("..", ".", "a/b", "../vm1", "vm1\n", "", "/vm1", "VM1", "-vm", None, 7):
            with self.subTest(bad=bad):
                self.refused(lab.vm_paths, self.root, bad, code=2)

    def test_vm_paths_refuses_a_linked_vm_dir(self):
        outside = self.root / "elsewhere"
        outside.mkdir()
        (self.paths.vms / "vm2").symlink_to(outside)
        self.refused(lab.vm_paths, self.root, "vm2", code=1)
        self.refused(lab.keypair_argv, self.paths.vms / "vm2", code=1)

    def test_vm_dir_outside_vms_is_refused(self):
        for bad in (self.root / "vm1", self.paths.bases / "vm1", self.paths.vms,
                    self.paths.vms / "vm1" / "x", self.paths.vms / "a..b" / ".."):
            with self.subTest(bad=bad):
                self.refused(lab.seed_argv, bad, code=1)

    # key pair
    def test_keypair_argv(self):
        self.assertEqual(lab.keypair_argv(self.vdir), [
            "ssh-keygen", "-t", "ed25519", "-N", "", "-f", str(self.paths.vms / "vm1" / "key"),
            "-C", "lab-vm1"])

    def test_secure_key_modes(self):
        for name in ("key", "key.pub"):
            (self.vdir / name).write_text("k")
            (self.vdir / name).chmod(0o644)
        lab.secure_key_modes(self.vdir)
        for name in ("key", "key.pub"):
            self.assertEqual(stat_mode(self.vdir / name), 0o600)

    def test_secure_key_modes_follows_no_link(self):
        victim = self.root / "victim"
        victim.write_text("v")
        victim.chmod(0o644)
        (self.vdir / "key").symlink_to(victim)
        (self.vdir / "key.pub").write_text("k")
        self.refused(lab.secure_key_modes, self.vdir, code=1)
        self.assertEqual(stat_mode(victim), 0o644)

    # seed
    def test_seed_files_exact(self):
        user_data, meta_data = lab.seed_files(PUBKEY, "vm1")
        self.assertEqual(user_data, (
            "#cloud-config\n"
            "users:\n"
            "  - name: lab\n"
            "    sudo: ALL=(ALL) NOPASSWD:ALL\n"
            "    lock_passwd: true\n"
            "    ssh_authorized_keys:\n"
            f"      - {PUBKEY}\n"
            "ssh_pwauth: false\n"))
        self.assertEqual(meta_data, "instance-id: lab-vm1\nlocal-hostname: lab-vm1\n")
        low = user_data.lower()
        self.assertEqual([l for l in low.splitlines() if "passw" in l],
                         ["    sudo: all=(all) nopasswd:all", "    lock_passwd: true"])
        for word in ("password:", "chpasswd", "plain_text", "hashed", "token",
                     "secret", "packages", "runcmd", "write_files"):
            self.assertNotIn(word, low)

    def test_seed_hostname_stays_a_label(self):
        vm = "a" * 59 + "-bcd"
        _user, meta = lab.seed_files(PUBKEY, vm)
        host = meta.splitlines()[1].split(": ")[1]
        self.assertLessEqual(len(host), 63)
        self.assertFalse(host.endswith("-"))
        self.assertEqual(meta.splitlines()[0], f"instance-id: lab-{vm}")

    def test_seed_refuses_a_bad_public_key(self):
        for bad in ("", "ssh-rsa AAAA x", PUBKEY + "\nruncmd: [x]", "ssh-ed25519 AA'A x",
                    "ssh-ed25519 AAAA a b", None):
            with self.subTest(bad=bad):
                self.refused(lab.seed_files, bad, "vm1", code=2)

    def test_write_seed_files(self):
        written = lab.write_seed_files(self.vdir, PUBKEY)
        self.assertEqual([p.name for p in written], ["user-data", "meta-data"])
        user_data, meta_data = lab.seed_files(PUBKEY, "vm1")
        self.assertEqual((self.vdir / "user-data").read_text(), user_data)
        self.assertEqual((self.vdir / "meta-data").read_text(), meta_data)
        for name in ("user-data", "meta-data"):
            self.assertEqual(stat_mode(self.vdir / name), 0o600)
        before = self.snapshot_of(self.vdir / "user-data")
        self.refused(lab.write_seed_files, self.vdir, PUBKEY, code=1)
        self.assertEqual(self.snapshot_of(self.vdir / "user-data"), before)

    def test_write_seed_files_follows_no_link(self):
        victim = self.root / "victim"
        victim.write_text("v")
        (self.vdir / "user-data").symlink_to(victim)
        self.refused(lab.write_seed_files, self.vdir, PUBKEY, code=1)
        self.assertEqual(victim.read_text(), "v")
        dangling = self.vm("vm3", files=())
        (dangling / "user-data").symlink_to(self.root / "made-by-link")
        self.refused(lab.write_seed_files, dangling, PUBKEY, code=1)
        self.assertFalse((self.root / "made-by-link").exists())

    def test_seed_argv(self):
        d = self.paths.vms / "vm1"
        self.assertEqual(lab.seed_argv(self.vdir), [
            "xorriso", "-as", "mkisofs", "-o", str(d / "seed.iso"), "-V", "cidata", "-J", "-r",
            str(d / "user-data"), str(d / "meta-data")])

    # qemu
    def test_qemu_argv_phase_1_and_2(self):
        one = lab.qemu_argv(self.vdir, 2222, False, self.g)
        two = lab.qemu_argv(self.vdir, 2222, True, self.g)
        self.assertEqual(one, self.qemu_golden(2222, False))
        self.assertEqual(two, self.qemu_golden(2222, True))
        diff = [(a, b) for a, b in zip(one, two) if a != b]
        self.assertEqual(len(one), len(two))
        self.assertEqual(diff, [(one[one.index("-netdev") + 1],
                                 one[one.index("-netdev") + 1] + ",restrict=on")])
        self.assertNotIn("restrict", " ".join(one))

    def test_qemu_argv_default_guard(self):
        self.assertEqual(lab.qemu_argv(self.vdir, 40000, True), self.qemu_golden(40000, True))

    def test_qemu_argv_holds_nothing_else(self):
        argv = lab.qemu_argv(self.vdir, 2222, True, self.g)
        text = " ".join(argv)
        self.assertEqual(argv.count("-netdev"), 1)
        self.assertEqual(argv.count("-device"), 1)
        self.assertEqual(text.count("hostfwd"), 1)
        for word in ("-snapshot", "-virtfs", "-fsdev", "-usb", "usb-host", "vfio",
                     "guestfwd", "smb=", "tftp=", "-chardev", "-monitor", "-qmp"):
            self.assertNotIn(word, text)
        self.assertNotIn(CARD_COMMAND, text)
        self.assertFalse(any(part in argv for part in CARD_COMMAND.split()))

    # LB1b-8: UEFI firmware
    def test_qemu_argv_with_firmware_golden(self):
        fw = lab.UEFI_FIRMWARE_CANDIDATES[0]
        self.assertEqual(lab.qemu_argv(self.vdir, 2222, False, self.g, None),
                         self.qemu_golden(2222, False))
        golden = self.qemu_golden(2222, True)
        at = golden.index("-no-reboot") + 1
        golden[at:at] = ["-bios", fw]
        self.assertEqual(lab.qemu_argv(self.vdir, 2222, True, self.g, firmware=fw), golden)
        self.assertEqual(golden.count("-bios"), 1)

    def test_guard_accepts_only_a_candidate_firmware_path(self):
        fw = lab.UEFI_FIRMWARE_CANDIDATES[0]
        base = ["-machine", "q35,accel=kvm", "-display", "none"]
        got = lab.guarded_argv("qemu-system-x86_64", base + ["-bios", fw], self.g)
        self.assertEqual(got, ["qemu-system-x86_64", *base, "-bios", fw])
        inside = self.paths.cache / "ovmf.bin"
        inside.write_bytes(b"fw")
        repo_file = str(lab.ROOT / "tools" / "lab")
        for items in (["-bios", "/tmp/evil.bin"], ["-bios", str(inside)], ["-bios", repo_file],
                      ["-bios", fw + "/../ovmf-x86_64-4m.bin"], ["-bios", lab.src(inside)],
                      ["-bios", fw, "-bios", fw], ["-bios"]):
            with self.subTest(items=items):
                exc = self.refused(lab.guarded_argv, "qemu-system-x86_64", base + items, self.g)
                self.assertEqual((exc.code, exc.cls), (1, "refused"))
        for bad in ("/tmp/evil.bin", str(inside)):
            with self.subTest(firmware=bad):
                self.refused(lab.qemu_argv, self.vdir, 2222, True, self.g, bad, code=1)
        # Even a listed candidate is refused when it resolves into the cache.
        with mock.patch.object(lab, "UEFI_FIRMWARE_CANDIDATES", (str(inside),)):
            exc = self.refused(lab.guarded_argv, "qemu-system-x86_64",
                               base + ["-bios", str(inside)], self.g)
            self.assertIn("resolves into", exc.message)

    def test_find_uefi_firmware_takes_the_first_existing_candidate(self):
        two = ("/usr/share/qemu/a.bin", "/usr/share/qemu/b.bin")
        with mock.patch.object(lab, "UEFI_FIRMWARE_CANDIDATES", two):
            self.assertEqual(lab.find_uefi_firmware(lambda p: True), two[0])
            self.assertEqual(lab.find_uefi_firmware(lambda p: p == two[1]), two[1])
            self.assertIsNone(lab.find_uefi_firmware(lambda p: False))
        self.assertEqual(lab.firmware_label(None), "bios")
        self.assertEqual(lab.firmware_label(lab.UEFI_FIRMWARE_CANDIDATES[0]),
                         "uefi:ovmf-x86_64-4m.bin")

    def test_qemu_argv_refuses_bad_ports(self):
        for bad in (0, 22, 1023, 65536, -1, "2222", 2222.0, True, None):
            with self.subTest(bad=bad):
                self.refused(lab.qemu_argv, self.vdir, bad, False, self.g, code=2)
        for bad in (1, 0, None, "on"):
            with self.subTest(restrict=bad):
                self.refused(lab.qemu_argv, self.vdir, 2222, bad, self.g, code=2)
        self.assertEqual(lab.qemu_argv(self.vdir, 1024, False, self.g)[-3],
                         "user,id=n0,hostfwd=tcp:127.0.0.1:1024-:22")
        self.assertEqual(lab.qemu_argv(self.vdir, 65535, False, self.g)[-3],
                         "user,id=n0,hostfwd=tcp:127.0.0.1:65535-:22")

    def test_qemu_argv_with_a_protected_base_only_as_backing(self):
        # A real overlay whose backing file is the protected base: allowed.
        (self.vdir / "overlay.qcow2").write_bytes(b"overlay")
        self.assertEqual(lab.qemu_argv(self.vdir, 2222, False, self.g)[0],
                         "qemu-system-x86_64")
        # The base itself behind the overlay name or the seed name: stop.
        (self.vdir / "overlay.qcow2").unlink()
        os.link(self.base, self.vdir / "overlay.qcow2")
        with self.assertRaises(lab.ProtectedStop) as ctx:
            lab.qemu_argv(self.vdir, 2222, False, self.g)
        self.assertEqual(ctx.exception.message, f"STOP protected: {real(self.base)} -drive")
        (self.vdir / "overlay.qcow2").unlink()
        (self.vdir / "seed.iso").symlink_to(self.base)
        with self.assertRaises(lab.ProtectedStop):
            lab.qemu_argv(self.vdir, 2222, False, self.g)

    # ssh
    def test_ssh_argv_golden(self):
        key = str(self.paths.vms / "vm1" / "key")
        head = ["ssh", "-F", "/dev/null", "-i", key, "-p", "2222",
                "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
                "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
                "-o", "ConnectTimeout=5",
                "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes",
                "-o", "IdentityAgent=none", "-o", "ControlMaster=no",
                "-o", "ControlPath=none", "-o", "LogLevel=ERROR",
                "-o", "GSSAPIAuthentication=no", "-o", "PasswordAuthentication=no",
                "-o", "PubkeyAuthentication=yes", "-o", "ServerAliveInterval=15",
                "-o", "ServerAliveCountMax=4", "lab@127.0.0.1"]
        self.assertEqual(lab.ssh_argv(self.vdir, 2222, ["true"]), head + ["true"])
        self.assertEqual(lab.upload_argv(self.vdir, 2222),
                         head + ["cat > /tmp/lab-step.sh && chmod 0700 /tmp/lab-step.sh"])
        self.assertEqual(lab.run_script_argv(self.vdir, 2222),
                         head + ["sudo -n bash /tmp/lab-step.sh </dev/null"])

    def all_ssh_argvs(self):
        argvs = [lab.ssh_argv(self.vdir, 2222, [remote]) for remote in lab.REMOTE_COMMANDS]
        argvs += [lab.upload_argv(self.vdir, 2222), lab.run_script_argv(self.vdir, 2222),
                  lab.collect_argv(self.vdir, 2222, "/var/log/messages")]
        return argvs

    def test_every_ssh_argv_reads_no_config_and_forwards_nothing(self):
        for argv in self.all_ssh_argvs():
            with self.subTest(argv=argv[-1]):
                self.assertEqual(argv[:3], ["ssh", "-F", "/dev/null"])
                pairs = list(zip(argv, argv[1:]))
                for option in ("ForwardAgent=no", "ClearAllForwardings=yes",
                               "IdentityAgent=none", "ControlPath=none", "LogLevel=ERROR"):
                    self.assertIn(("-o", option), pairs)

    def test_ssh_argv_is_built_in_one_place(self):
        # Every ssh argv comes from _ssh_head, so none can lack `-F /dev/null`.
        source = Path(lab.__file__).read_text()
        self.assertEqual(source.count('["ssh",'), 1)
        self.assertIn('return ["ssh", *SSH_CONFIG,', source)

    def test_ssh_env_drops_the_agent(self):
        fake = {"PATH": "/usr/bin", "HOME": "/home/x", "SSH_AUTH_SOCK": "/tmp/agent.1",
                "SSH_AGENT_PID": "77", "SSH_ASKPASS": "/usr/bin/askpass"}
        with mock.patch.dict(os.environ, fake, clear=True):
            self.assertEqual(lab.ssh_env(), {"PATH": "/usr/bin", "HOME": "/home/x"})
            self.assertEqual(os.environ["SSH_AUTH_SOCK"], "/tmp/agent.1")   # untouched

    def test_run_seam_passes_env_to_the_child(self):
        # POPEN is replaced: no process starts.
        children = []

        def popen(argv, **kwargs):
            child = PipeChild(argv, kwargs)
            child.finish(b"", b"", 0)
            children.append(child)
            return child
        with mock.patch.object(lab, "POPEN", popen):
            lab._run(["ssh", "x"], timeout=5, input=None, env={"PATH": "/usr/bin"})
            lab._run(["qemu-img", "info"], timeout=5)
        self.assertEqual(children[0].kwargs["env"], {"PATH": "/usr/bin"})
        self.assertIsNone(children[1].kwargs["env"])

    def test_remote_commands_are_constants(self):
        self.assertEqual(lab.REMOTE_UPLOAD,
                         "cat > /tmp/lab-step.sh && chmod 0700 /tmp/lab-step.sh")
        self.assertEqual(lab.REMOTE_RUN, "sudo -n bash /tmp/lab-step.sh </dev/null")
        import inspect
        for func in (lab.upload_argv, lab.run_script_argv):
            self.assertEqual(list(inspect.signature(func).parameters), ["vm_dir", "port"])

    def test_ssh_refuses_card_text_and_bad_ports(self):
        for remote in ([CARD_COMMAND], CARD_COMMAND.split(), ["true; " + CARD_COMMAND],
                       "true", [lab.REMOTE_RUN, "x"]):
            with self.subTest(remote=remote):
                self.refused(lab.ssh_argv, self.vdir, 2222, remote, code=2)
        for bad in (0, 1023, 65536, "22", True):
            with self.subTest(port=bad):
                self.refused(lab.ssh_argv, self.vdir, bad, ["true"], code=2)

    def test_no_argv_holds_card_text(self):
        argvs = [lab.keypair_argv(self.vdir), lab.seed_argv(self.vdir),
                 lab.qemu_argv(self.vdir, 2222, True, self.g),
                 lab.upload_argv(self.vdir, 2222), lab.run_script_argv(self.vdir, 2222)]
        for argv in argvs:
            self.assertFalse(any(CARD_COMMAND in a for a in argv), argv)
            for part in CARD_COMMAND.split():
                self.assertNotIn(part, argv)
            self.assertFalse(any("swappiness" in a for a in argv), argv)

    def test_script_text(self):
        self.assertEqual(lab.script_text(CARD_COMMAND), "#!/bin/bash\n" + CARD_COMMAND + "\n")
        odd = "echo 'a  b' \"$x\" | tee /tmp/y\n"
        self.assertEqual(lab.script_text(odd), "#!/bin/bash\n" + odd + "\n")
        self.refused(lab.script_text, "a\0b", code=2)
        self.refused(lab.script_text, b"x", code=2)

    # meta
    def test_meta_json(self):
        text = lab.meta_json("vm1", "deb13", "debian13-genericcloud", "steps", 2222, T0)
        self.assertEqual(json.loads(text), {
            "schema": 1, "vm": "vm1", "target": "deb13", "base": "debian13-genericcloud",
            "phase": "steps", "port": 2222, "started": "2026-12-06T01:12:09Z"})
        self.assertTrue(text.endswith("}\n"))
        for args in (("vm/1", "t", "b", "setup", 2222, T0), ("vm1", "", "b", "setup", 2222, T0),
                     ("vm1", "t", "../b", "setup", 2222, T0), ("vm1", "t", "b", "boot", 2222, T0),
                     ("vm1", "t", "b", "setup", 80, T0),
                     ("vm1", "t", "b", "setup", 2222, "2026-12-06T01:12:09Z"),
                     ("vm1", "t", "b", "setup", 2222, datetime.datetime(2026, 1, 1))):
            with self.subTest(args=args):
                self.refused(lab.meta_json, *args, code=2)

    def test_write_meta(self):
        one = lab.meta_json("vm1", "deb13", "deb", "setup", 2222, T0)
        two = lab.meta_json("vm1", "deb13", "deb", "steps", 2223, T0)
        path = lab.write_meta(self.vdir, one)
        self.assertEqual(path.read_text(), one)
        self.assertEqual(stat_mode(path), 0o600)
        lab.write_meta(self.vdir, two)
        self.assertEqual((self.vdir / "meta.json").read_text(), two)
        self.assertFalse((self.vdir / "meta.json.tmp").exists())

    def test_write_meta_follows_no_link(self):
        victim = self.root / "victim"
        victim.write_text("v")
        (self.vdir / "meta.json").symlink_to(victim)
        self.refused(lab.write_meta, self.vdir, "{}\n", code=1)
        self.assertEqual(victim.read_text(), "v")
        self.assertTrue((self.vdir / "meta.json").is_symlink())


ALLOWED_TOOLS = ("qemu-system-x86_64", "qemu-img", "xorriso", "ssh", "ssh-keygen")


class VmRunStub(QemuStub):
    """RUN stub for the boot tools: ssh-keygen makes key and key.pub, xorriso
    makes seed.iso, qemu-img create makes the overlay; ssh answers from
    `ssh_results` (an int exit code or an exception to raise)."""

    def __init__(self, events, ssh_results=()):
        super().__init__(events)
        self.ssh_results = list(ssh_results)

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        if argv[0] == "ssh":
            self.calls.append({"argv": list(argv), "timeout": timeout, "env": env})
            self.events.append(("run", list(argv)))
            result = self.ssh_results.pop(0)
            if isinstance(result, BaseException):
                raise result
            return subprocess.CompletedProcess(argv, result, b"", b"")
        if argv[0] == "ssh-keygen":
            key = Path(argv[argv.index("-f") + 1])
            key.write_text("private\n")
            key.with_name("key.pub").write_text(PUBKEY + "\n")
        if argv[0] == "xorriso":
            Path(argv[argv.index("-o") + 1]).write_bytes(b"iso")
        return super().__call__(argv, timeout, input)


class FakeProcess:
    def __init__(self, pid=4242, exits_at=None):
        self.pid, self.polls, self.exits_at = pid, 0, exits_at

    def poll(self):
        self.polls += 1
        if self.exits_at is not None and self.polls >= self.exits_at:
            return 1
        return None

    def terminate(self):
        raise AssertionError("terminate")

    def kill(self):
        raise AssertionError("kill")


class VmStartTest(ProtCase):
    """LB1-4a2-i: start_vm and wait_ready with stubs only: no process, no
    socket, no real lab tree."""

    def setUp(self):
        super().setUp()
        self.base = self.protect_file("sles.qcow2", kind="registered")
        self.events = []
        self.qemu = VmRunStub(self.events)
        self.spawned, self.ports, self.alive = [], [], set()
        self.clock = [T0]
        self.sleeps = []

        def spawn(argv):
            self.events.append(("spawn", list(argv)))
            self.spawned.append(list(argv))
            return FakeProcess()

        def port_free(port):
            self.ports.append(port)
            return port != lab.VM_PORT_FIRST       # the first port is taken

        def sleep(seconds):
            self.sleeps.append(seconds)
            self.clock[0] += datetime.timedelta(seconds=seconds)

        real_open_guard = lab.open_guard

        def open_guard(*args, **kwargs):
            self.events.append(("guard",))
            return real_open_guard(*args, **kwargs)

        patches = [mock.patch.object(lab, "RUN", self.qemu),
                   mock.patch.object(lab, "SPAWN", spawn),
                   mock.patch.object(lab, "PORT_FREE", port_free),
                   mock.patch.object(lab, "PID_ALIVE", lambda pid: pid in self.alive),
                   mock.patch.object(lab, "SLEEP", sleep),
                   mock.patch.object(lab, "NOW", lambda: self.clock[0]),
                   mock.patch.object(lab, "open_guard", open_guard)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def tearDown(self):
        for argv in self.qemu.argvs():
            self.assertIn(argv[0], ALLOWED_TOOLS)
        for argv in self.spawned:
            self.assertEqual(argv[0], "qemu-system-x86_64")
        super().tearDown()

    def start(self, vm="vm1", base="sles", phase="setup", restrict=False):
        return lab.start_vm(self.root, vm, base, "sles16", phase, restrict)

    def kinds(self):
        return [e[0] if e[0] != "run" else e[1][0] + (" " + e[1][1] if e[1][0] == "qemu-img"
                                                     else "") for e in self.events]

    # start_vm
    def test_sequence_and_golden_argvs(self):
        handle = self.start(restrict=True)
        vdir = self.paths.vms / "vm1"
        self.assertEqual(self.kinds(), ["guard", "ssh-keygen", "xorriso",
                                        "qemu-img create", "spawn"])
        argvs = self.qemu.argvs()
        self.assertEqual(argvs[0], lab.keypair_argv(vdir))
        self.assertEqual(argvs[1], lab.seed_argv(vdir))
        self.assertEqual(argvs[2][:2], ["qemu-img", "create"])
        self.assertEqual(argvs[2][-1], str(Path(real(vdir)) / "overlay.qcow2"))
        port = lab.VM_PORT_FIRST + 1
        golden = lab.qemu_argv(vdir, port, True, lab.load_guard(self.paths))
        self.assertEqual(self.spawned, [golden])
        self.assertIn(",restrict=on", " ".join(golden))
        self.assertEqual((handle.vm_id, handle.vm_dir, handle.port, handle.base_name,
                          handle.phase), ("vm1", vdir, port, "sles", "setup"))
        self.assertEqual(handle.process.pid, 4242)
        self.assertEqual(self.ports, [lab.VM_PORT_FIRST, port])
        for name in ("key", "key.pub", "user-data", "meta-data"):
            self.assertEqual(stat_mode(vdir / name), 0o600)
        self.assertIn(PUBKEY, (vdir / "user-data").read_text())

    def test_owner_pid_meta_pid_and_used_marker(self):
        handle = self.start()
        vdir = handle.vm_dir
        self.assertEqual((vdir / "owner.pid").read_text(), f"{os.getpid()}\n")
        self.assertEqual(stat_mode(vdir / "owner.pid"), 0o600)
        self.assertEqual(json.loads((vdir / "meta.json").read_text()), {
            "schema": 1, "vm": "vm1", "target": "sles16", "base": "sles",
            "phase": "setup", "port": handle.port, "started": "2026-12-06T01:12:09Z"})
        self.assertEqual((vdir / "pid").read_text(), "4242\n")
        self.assertTrue((self.paths.bases / "sles.qcow2.used").is_file())

    def test_pid_written_by_qemu_is_kept(self):
        def spawn(argv):
            self.spawned.append(list(argv))
            (self.paths.vms / "vm1" / "pid").write_text("777\n")
            return FakeProcess()
        with mock.patch.object(lab, "SPAWN", spawn):
            self.start()
        self.assertEqual((self.paths.vms / "vm1" / "pid").read_text(), "777\n")

    def test_used_marker_is_refreshed(self):
        marker = self.paths.bases / "sles.qcow2.used"
        marker.write_text("")
        os.utime(marker, (1, 1))
        self.start()
        self.assertGreater(marker.stat().st_mtime, 1)

    def test_changed_protected_file_stops_before_any_run(self):
        os.chmod(self.base, 0o644)
        with open(self.base, "ab") as handle:
            handle.write(b"x")
        with self.assertRaises(lab.ProtectedStop):
            self.start()
        self.assertEqual(self.kinds(), ["guard"])
        self.assertFalse((self.paths.vms / "vm1").exists())

    def test_live_owner_in_another_vm_dir_refuses(self):
        other = self.vm("vm0", files=())
        (other / "owner.pid").write_text("31337\n")
        self.alive.add(31337)
        exc = self.code(self.start)
        self.assertEqual(exc.code, 1)
        self.assertIn("vm0", exc.message)
        self.assertEqual(self.kinds(), ["guard"])
        self.assertFalse((self.paths.vms / "vm1").exists())
        self.assertTrue(other.is_dir())

    def test_dead_owner_does_not_refuse_and_is_left_alone(self):
        other = self.vm("vm0", files=())
        (other / "owner.pid").write_text("31337\n")
        self.start()
        self.assertTrue((other / "owner.pid").is_file())

    def test_registered_base_takes_the_lock(self):
        self.start()
        lock = self.paths.registered_lock
        self.assertEqual(lock.read_text(), f"vm1 {os.getpid()}\n")
        self.alive.add(os.getpid())
        (self.paths.vms / "vm1" / "owner.pid").unlink()    # not the one-VM rule
        err = self.code(self.start, "vm2")
        self.assertEqual(err.code, 1)
        self.assertIn("registered.lock is held by vm vm1", err.message)
        self.assertFalse((self.paths.vms / "vm2").exists())

    def test_plain_base_takes_no_lock(self):
        self.protect_file("alma.qcow2", kind="plain")
        self.start(base="alma")
        self.assertFalse(self.paths.registered_lock.exists())

    def test_existing_vm_dir_keeps_the_lock_untouched(self):
        (self.paths.vms / "vm1").mkdir()
        self.assertEqual(self.code(self.start).code, 1)
        self.assertFalse(self.paths.registered_lock.exists())

    def test_base_not_in_registry_is_refused(self):
        (self.paths.bases / "loose.qcow2").write_bytes(b"loose")
        exc = self.code(self.start, base="loose")
        self.assertEqual((exc.code, exc.cls), (1, "refused"))
        self.assertEqual(self.kinds(), ["guard"])
        self.assertFalse((self.paths.vms / "vm1").exists())

    def test_existing_vm_dir_is_refused(self):
        self.vm("vm1", files=())
        exc = self.code(self.start)
        self.assertEqual(exc.code, 1)
        self.assertEqual(self.kinds(), ["guard"])

    def test_owner_pid_is_born_with_the_dir_and_a_planted_temp_name_is_refused(self):
        # LB1b-10: replaces test_owner_pid_refuses_overwrite_and_links. The
        # window it probed (the dir exists, owner.pid not yet) is closed: the
        # vm dir is made as `.new-<pid>-<vm>` with owner.pid inside and renamed
        # last. The refusal that remains is a planted temporary name.
        vdir = self.paths.vms / "vm1"
        victim = self.root / "victim"
        victim.mkdir()
        temp = self.paths.vms / f".new-{os.getpid()}-vm1"
        for plant, undo in ((temp.mkdir, temp.rmdir),
                            (lambda: temp.symlink_to(victim), temp.unlink)):
            with self.subTest(plant=plant):
                plant()
                exc = self.code(self.start)
                undo()
                self.assertEqual(exc.cls, "refused")
                self.assertIn(".new-", exc.message)
                self.assertEqual(os.listdir(victim), [])        # nothing written through it
                self.assertFalse(vdir.exists())
                self.assertEqual(self.spawned, [])
                self.assertFalse(self.paths.registered_lock.exists())   # the lock went back

    def test_failure_after_the_vm_dir_carries_the_vm_id(self):
        self.qemu.fail = [0, 1]                       # xorriso fails
        exc = self.code(self.start)
        self.assertTrue(exc.message.startswith("vm vm1: "), exc.message)
        self.assertEqual(exc.vm_id, "vm1")
        self.assertTrue((self.paths.vms / "vm1").is_dir())   # nothing removed
        self.assertEqual(self.spawned, [])

        def spawn(argv):
            raise OSError(2, "No such file or directory")
        shutil.rmtree(self.paths.vms / "vm1")
        self.qemu.fail = []
        with mock.patch.object(lab, "SPAWN", spawn):
            exc = self.code(self.start)
        self.assertEqual((exc.code, exc.cls), (1, "environment"))
        self.assertIn("vm vm1: cannot start qemu-system-x86_64", exc.message)

    def test_no_free_port(self):
        with mock.patch.object(lab, "PORT_FREE", lambda port: False):
            exc = self.code(self.start)
        self.assertEqual(exc.cls, "environment")
        self.assertIn("vm vm1", exc.message)
        self.assertEqual(self.spawned, [])

    # LB1b-10, finding 9: ownership before visibility
    def test_vm_dir_is_born_owned_and_no_temp_dir_is_left(self):
        handle = self.start()
        self.assertEqual(os.listdir(self.paths.vms), ["vm1"])
        self.assertEqual((handle.vm_dir / "owner.pid").read_text(), f"{os.getpid()}\n")
        self.assertEqual(stat_mode(handle.vm_dir), 0o700)

    def test_owner_pid_exists_before_the_first_tool_runs_and_before_the_rename(self):
        seen, real_run, real_rename = [], self.qemu, os.rename

        def run(argv, **kwargs):
            seen.append(("run", argv[0], (self.paths.vms / "vm1" / "owner.pid").is_file()))
            return real_run(argv, **kwargs)

        def rename(src, dst, **kwargs):
            temp = self.paths.vms / f".new-{os.getpid()}-vm1"
            seen.append(("rename", dst, (temp / "owner.pid").read_text(),
                         (self.paths.vms / "vm1").exists()))
            return real_rename(src, dst, **kwargs)

        with mock.patch.object(lab, "RUN", run), mock.patch.object(os, "rename", rename):
            self.start()
        self.assertEqual(seen[0], ("rename", "vm1", f"{os.getpid()}\n", False))
        self.assertEqual([x[:2] for x in seen[1:3]], [("run", "ssh-keygen"), ("run", "xorriso")])
        self.assertTrue(all(x[2] for x in seen[1:] if x[0] == "run"))

    def test_a_second_process_cannot_remove_the_dir_at_any_point(self):
        self.alive.add(os.getpid())         # the second process sees the first one alive
        points = []
        with self.second_process(points):
            handle = self.start()
        self.assertGreater(len(points), 20)
        for when, name, lines in points:
            self.assertFalse([l for l in lines if "vm1" in l or ".new-" in l],
                             (when, name, lines))
        self.assertTrue((handle.vm_dir / "overlay.qcow2").is_file())
        self.assertEqual((handle.vm_dir / "owner.pid").read_text(), f"{os.getpid()}\n")
        self.assertEqual(os.listdir(self.paths.vms), ["vm1"])

    def test_a_dir_without_owner_would_be_stale_but_the_temp_name_is_never_listed(self):
        # The control of the test above: the old window (final name, no owner).
        (self.paths.vms / "vm1").mkdir()
        self.assertEqual(lab.stale_vms(self.root).stale, ["vm1"])
        (self.paths.vms / "vm1").rmdir()
        (self.paths.vms / f".new-{os.getpid()}-vm1").mkdir()
        self.assertEqual(lab.stale_vms(self.root), ([], []))

    def test_final_name_taken_meanwhile_is_refused_and_the_temp_dir_removed(self):
        real_rename = os.rename

        def rename(src, dst, **kwargs):
            taken = self.paths.vms / "vm1"          # another process won the name
            taken.mkdir()
            (taken / "owner.pid").write_text("31337\n")
            return real_rename(src, dst, **kwargs)

        with mock.patch.object(os, "rename", rename):
            exc = self.code(self.start)
        self.assertEqual(exc.code, 1)
        self.assertIn("a vm dir is never reused", exc.message)
        self.assertEqual(sorted(os.listdir(self.paths.vms)), ["vm1"])
        self.assertEqual((self.paths.vms / "vm1" / "owner.pid").read_text(), "31337\n")
        self.assertFalse(self.paths.registered_lock.exists())
        self.assertEqual(self.spawned, [])

    def test_failed_rename_removes_the_temp_dir_and_releases_the_lock(self):
        with mock.patch.object(os, "rename", side_effect=OSError(5, "I/O error")):
            with self.assertRaises(OSError):
                self.start()
        self.assertEqual(os.listdir(self.paths.vms), [])
        self.assertFalse(self.paths.registered_lock.exists())

    def test_a_dead_process_leaves_a_temp_dir_that_stale_cleanup_removes(self):
        dead = self.paths.vms / ".new-31337-vm1"
        dead.mkdir()
        (dead / "owner.pid").write_text("31337\n")
        mine = self.paths.vms / f".new-{os.getpid()}-vm2"
        mine.mkdir()
        self.alive.add(os.getpid())
        self.assertEqual(lab.stale_new_dirs(self.root), [".new-31337-vm1"])
        result = lab.destroy_stale(self.root)
        self.assertIn("destroyed  .new-31337-vm1", result.lines)
        self.assertFalse(result.failed)
        self.assertFalse(dead.exists())
        self.assertTrue(mine.is_dir())                  # its process is alive
        (self.paths.vms / ".new-x-bad").mkdir()
        (self.paths.vms / ".new-31337-Bad_Name").mkdir()
        self.assertEqual(lab.stale_new_dirs(self.root), [])   # only well-formed names

    # LB1b-10, finding 6: safe points
    def test_wait_ready_raises_interrupted_at_its_safe_point(self):
        h = self.handle()
        lab.request_interrupt(signal.SIGTERM)
        with self.assertRaises(lab.Interrupted) as ctx:
            lab.wait_ready(h)
        self.assertEqual(ctx.exception.signal_name, "SIGTERM")
        self.assertEqual(self.qemu.calls, [])           # before any ssh call
        self.assertEqual(self.sleeps, [])

    def test_wait_ready_loop_reacts_after_a_signal_during_the_sleep(self):
        h = self.handle()
        self.qemu.ssh_results = [255] * 10

        def sleep(seconds):
            self.sleeps.append(seconds)
            if len(self.sleeps) == 2:
                lab.request_interrupt(signal.SIGHUP)    # the handler ran during SLEEP

        with mock.patch.object(lab, "SLEEP", sleep):
            with self.assertRaises(lab.Interrupted) as ctx:
                lab.wait_ready(h)
        self.assertEqual(ctx.exception.signal_name, "SIGHUP")
        self.assertEqual(self.sleeps, [3, 3])
        self.assertEqual(len(self.qemu.calls), 2)

    def test_start_vm_failure_path_is_not_an_exception_for_interrupted(self):
        # Interrupted is a BaseException: `except Exception` (start_vm's
        # _with_vm_id wrapper, `up`'s best-effort stop) never swallows it.
        self.assertTrue(issubclass(lab.Interrupted, BaseException))
        self.assertFalse(issubclass(lab.Interrupted, Exception))
        self.assertFalse(issubclass(lab.Interrupted, lab.LabError))

    # wait_ready
    def handle(self, process=None):
        vdir = self.vm("vm1", files=())
        return types.SimpleNamespace(vm_id="vm1", vm_dir=vdir, port=2222,
                                     process=process or FakeProcess(),
                                     base_name="sles", phase="steps")

    def test_ready_on_the_third_poll(self):
        h = self.handle()
        self.qemu.ssh_results = [255, subprocess.TimeoutExpired("ssh", 15), 0, 0]
        self.assertIs(lab.wait_ready(h), h)
        self.assertEqual(self.sleeps, [3, 3])
        argvs = self.qemu.argvs()
        self.assertEqual(argvs[:3], [lab.ssh_argv(h.vm_dir, 2222, ["true"])] * 3)
        self.assertEqual(argvs[3], lab.ssh_argv(h.vm_dir, 2222, ["cloud-init status --wait"]))
        self.assertEqual(self.qemu.calls[3]["timeout"], 120)

    def test_never_answers(self):
        h = self.handle()
        self.qemu.ssh_results = [255] * 100
        exc = self.code(lab.wait_ready, h)
        self.assertEqual((exc.code, exc.cls), (1, "environment"))
        self.assertIn("180 s", exc.message)
        self.assertEqual(self.clock[0] - T0, datetime.timedelta(seconds=180))
        self.assertEqual(set(self.sleeps), {3})
        self.assertEqual(len(self.sleeps), 60)

    def test_qemu_dies_early(self):
        h = self.handle(FakeProcess(exits_at=2))
        (h.vm_dir / "console.log").write_bytes(b"a" * 5000 + b"Kernel panic\x1b[0m\n")
        self.qemu.ssh_results = [255] * 10
        exc = self.code(lab.wait_ready, h)
        self.assertEqual((exc.code, exc.cls), (1, "environment"))
        self.assertIn("Kernel panic", exc.message)
        self.assertNotIn("\x1b", exc.message)
        tail = exc.message.split("console tail: ", 1)[1]
        self.assertEqual(len(tail), 2048)
        self.assertEqual(len(self.qemu.calls), 1)
        self.assertEqual(self.sleeps, [3])

    def test_cloud_init_missing_continues(self):
        h = self.handle()
        self.qemu.ssh_results = [0, 127]
        self.assertIs(lab.wait_ready(h), h)
        self.assertEqual(self.sleeps, [])

    def test_cloud_init_timeout(self):
        h = self.handle()
        self.qemu.ssh_results = [0, subprocess.TimeoutExpired("ssh", 120)]
        exc = self.code(lab.wait_ready, h)
        self.assertEqual((exc.code, exc.cls), (1, "environment"))
        self.assertIn("cloud-init wait", exc.message)
        self.assertEqual(self.qemu.calls[1]["timeout"], 120)

    def test_cloud_init_error_exit(self):
        h = self.handle()
        for code in (1, 3, 255):
            with self.subTest(code=code):
                self.qemu.ssh_results = [0, code]
                exc = self.code(lab.wait_ready, h)
                self.assertEqual(exc.cls, "environment")
                self.assertIn(f"cloud-init wait: exit {code}", exc.message)

    def test_cloud_init_recoverable_errors_exit_2_is_ready(self):
        h = self.handle()
        self.qemu.ssh_results = [0, 2]
        self.assertIs(lab.wait_ready(h), h)
        self.assertEqual(self.sleeps, [])

    def test_wait_ready_ssh_has_no_agent_in_its_environment(self):
        h = self.handle()
        self.qemu.ssh_results = [0, 0]
        agent = {"SSH_AUTH_SOCK": "/tmp/agent.1", "SSH_AGENT_PID": "77",
                 "SSH_ASKPASS": "/usr/bin/askpass"}
        with mock.patch.dict(os.environ, agent):
            lab.wait_ready(h)
        self.assertEqual(len(self.qemu.calls), 2)
        for call in self.qemu.calls:
            self.assertIsInstance(call["env"], dict)
            self.assertFalse(set(agent) & set(call["env"]))
            self.assertEqual(call["env"].get("PATH"), os.environ.get("PATH"))


class StepRunStub:
    """RUN stub for run_step: records argv, timeout and input; answers from
    `results` (a CompletedProcess-like tuple (code, stdout, stderr) or an
    exception to raise); each call advances the clock by `tick` seconds."""

    def __init__(self, clock, results, tick=2):
        self.clock, self.results, self.tick, self.calls = clock, list(results), tick, []

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        self.calls.append({"argv": list(argv), "timeout": timeout, "input": input,
                           "env": env, "max_bytes": max_bytes})
        self.clock[0] += datetime.timedelta(seconds=self.tick)
        result = self.results.pop(0)
        if isinstance(result, BaseException):
            raise result
        if isinstance(result, lab.RunResult):
            return result
        code, out, err = result
        return subprocess.CompletedProcess(argv, code, out, err)

    def argvs(self):
        return [c["argv"] for c in self.calls]


class VmStepTest(ProtCase):
    """LB1-4a2-ii/iii: run_step, check_console_cap and collect_console with stubs only."""

    COMMAND = "sysctl vm.swappiness; echo password=hunter2"

    def setUp(self):
        super().setUp()
        self.clock = [T0]
        self.vdir = self.vm("vm1", files=("key",))
        self.handle = types.SimpleNamespace(vm_id="vm1", vm_dir=self.vdir, port=2222,
                                            process=FakeProcess(), base_name="sles",
                                            phase="steps")
        patch = mock.patch.object(lab, "NOW", lambda: self.clock[0])
        patch.start()
        self.addCleanup(patch.stop)
        self.stub = None

    def tearDown(self):
        if self.stub is not None:
            for call in self.stub.calls:
                self.assertIn(call["argv"][0], ALLOWED_TOOLS)
                self.assertNotIn(self.COMMAND, " ".join(call["argv"]))
                self.assertFalse(any("swappiness" in a for a in call["argv"]))
        super().tearDown()

    def step(self, results, timeout=None, phase="command", index=3):
        self.stub = StepRunStub(self.clock, results)
        with mock.patch.object(lab, "RUN", self.stub):
            return lab.run_step(self.handle, self.COMMAND, timeout, phase, index)

    def check_schema(self, step):
        self.assertEqual(set(step), set(lab.STEP_KEYS))
        self.assertEqual(step, lab.make_step(step["index"], step["phase"], step["exit_code"],
                                             step["duration_s"],
                                             b"x" * step["stdout_bytes"])
                         | {k: step[k] for k in ("stdout_sha256", "excerpt", "truncated")})

    # LB1b-9: streaming reader, output cap, overlay cap and free disk after a step
    def capped(self, out=b"x" * lab.STEP_READ_MAX_BYTES, err=b"warn"):
        return lab.RunResult(["ssh"], -9, out, err, stdout_truncated=True,
                             killed=lab.OUTPUT_CAP_REASON, read_bytes=64 * 2 ** 20 + 1)

    def test_output_cap_is_an_environment_failure_not_a_timeout(self):
        outcome = self.step([(0, b"", b""), self.capped()], timeout=5)
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "output cap"))
        self.assertNotEqual(outcome.reason, "step timeout")
        self.assertIsNone(outcome.step["exit_code"])
        self.assertTrue(outcome.step["truncated"])
        self.assertEqual(outcome.step["stdout_bytes"], lab.STEP_READ_MAX_BYTES)
        self.assertEqual(outcome.stdout, b"")          # the checks read nothing
        self.assertEqual(outcome.stderr, b"warn")
        self.check_schema(outcome.step)

    def test_interrupted_run_step_makes_no_ssh_call(self):    # LB1b-10
        lab.request_interrupt(signal.SIGINT)
        with self.assertRaises(lab.Interrupted) as ctx:
            self.step([])
        self.assertEqual(ctx.exception.signal_name, "SIGINT")
        self.assertEqual(self.stub.calls, [])

    def test_step_timeout_stays_distinct_from_output_cap(self):
        exc = subprocess.TimeoutExpired("ssh", 5, output=b"p", stderr=b"q")
        outcome = self.step([(0, b"", b""), exc], timeout=5)
        self.assertEqual(outcome.reason, "step timeout")

    def test_bytes_dropped_by_the_reader_mark_the_step_truncated(self):
        big = lab.RunResult(["ssh"], 0, b"y" * lab.STEP_READ_MAX_BYTES, b"",
                            stdout_truncated=True, read_bytes=10 ** 6)
        outcome = self.step([(0, b"", b""), big], timeout=5)
        self.assertEqual((outcome.cls, outcome.step["exit_code"]), (None, 0))
        self.assertTrue(outcome.step["truncated"])
        self.assertEqual(outcome.step["stdout_bytes"], lab.STEP_READ_MAX_BYTES)

    def test_step_calls_keep_the_default_read_cap(self):
        self.step([(0, b"", b""), (0, b"", b"")])
        for call in self.stub.calls:
            self.assertIsNone(call["max_bytes"])      # the seam default is 64 KiB

    def write_overlay(self, size):
        path = self.vdir / lab.OVERLAY_NAME
        path.write_bytes(b"o" * size)
        return path

    def test_overlay_over_the_cap_after_a_step_raises_overlay_cap_stop(self):
        self.write_overlay(8192)
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", 4096):
            with self.assertRaises(lab.OverlayCapStop) as ctx:
                self.step([(0, b"", b""), (0, b"fine\n", b"")])
        exc = ctx.exception
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", "overlay cap"))
        self.assertIn("overlay holds 8192 bytes, over the cap of 4096", exc.message)

    def test_overlay_cap_also_replaces_a_failed_step(self):
        self.write_overlay(8192)
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", 4096):
            with self.assertRaises(lab.OverlayCapStop):
                self.step([(0, b"", b""), subprocess.TimeoutExpired("ssh", 5)])

    def test_overlay_at_the_cap_passes(self):
        self.write_overlay(4096)
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", lab.overlay_bytes(self.vdir)):
            outcome = self.step([(0, b"", b""), (0, b"fine\n", b"")])
        self.assertIsNone(outcome.cls)

    def test_overlay_size_is_allocated_blocks_not_apparent_size(self):
        path = self.vdir / lab.OVERLAY_NAME
        with open(path, "wb") as handle:
            handle.truncate(5 * lab.GIB)                  # sparse: nothing allocated
        self.assertEqual(os.lstat(path).st_size, 5 * lab.GIB)
        self.assertLess(lab.overlay_bytes(self.vdir), lab.MIB)
        self.assertFalse(lab.overlay_over_cap(lab.overlay_bytes(self.vdir)))
        outcome = self.step([(0, b"", b""), (0, b"fine\n", b"")])    # the real 4 GiB cap
        self.assertIsNone(outcome.cls)
        self.write_overlay(8192)
        self.assertEqual(lab.overlay_bytes(self.vdir), os.lstat(path).st_blocks * 512)

    def test_overlay_size_missing_link_and_directory(self):
        self.assertEqual(lab.overlay_bytes(self.vdir), 0)
        target = self.root / "elsewhere"
        target.write_bytes(b"z" * 100000)
        (self.vdir / lab.OVERLAY_NAME).symlink_to(target)
        self.assertEqual(self.code(lab.overlay_bytes, self.vdir).cls, "refused")
        (self.vdir / lab.OVERLAY_NAME).unlink()
        (self.vdir / lab.OVERLAY_NAME).mkdir()
        self.assertEqual(self.code(lab.overlay_bytes, self.vdir).cls, "refused")

    def test_free_disk_under_the_floor_after_a_step_raises_budget_stop(self):
        seen = []
        with mock.patch.object(lab, "FREE_BYTES",
                               lambda path: seen.append(path) or 19 * lab.GIB):
            with self.assertRaises(lab.BudgetStop) as ctx:
                self.step([(0, b"", b""), (0, b"fine\n", b"")])
        self.assertEqual(ctx.exception.code, 3)
        self.assertTrue(ctx.exception.message.startswith("budget: free disk"))
        self.assertEqual(len(seen), 1)
        self.assertTrue(str(seen[0]).startswith(str(self.paths.cache)))

    def test_free_disk_is_a_whole_run_stop_before_the_overlay_cap(self):
        self.write_overlay(8192)
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", 4096), \
                mock.patch.object(lab, "FREE_BYTES", lambda path: 19 * lab.GIB):
            with self.assertRaises(lab.BudgetStop):
                self.step([(0, b"", b""), (0, b"", b"")])

    def test_run_step_raising_its_own_error_skips_the_cap_check(self):
        with mock.patch.object(lab, "FREE_BYTES", side_effect=AssertionError("checked")):
            with self.assertRaises(RuntimeError):
                self.step([(0, b"", b""), RuntimeError("boom")])

    def test_two_calls_upload_then_run(self):
        outcome = self.step([(0, b"", b""), (0, b"vm.swappiness = 60\n", b"")], timeout=5)
        calls = self.stub.calls
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0]["argv"], lab.upload_argv(self.vdir, 2222))
        self.assertEqual(calls[0]["input"], lab.script_text(self.COMMAND).encode())
        self.assertEqual(calls[1]["argv"], lab.run_script_argv(self.vdir, 2222))
        self.assertIsNone(calls[1]["input"])
        self.assertEqual(calls[1]["timeout"], 5)
        self.assertEqual((outcome.cls, outcome.reason), (None, ""))
        step = outcome.step
        self.assertEqual((step["index"], step["phase"], step["exit_code"],
                          step["duration_s"]), (3, "command", 0, 4))
        self.assertEqual(step["stdout_bytes"], 19)
        self.assertEqual(step["stdout_sha256"], lab.sha256_hex(b"vm.swappiness = 60\n"))
        self.assertFalse(step["truncated"])
        self.check_schema(step)

    def test_timeout_is_clamped(self):
        self.step([(0, b"", b""), (0, b"", b"")], timeout=9999)
        self.assertEqual(self.stub.calls[1]["timeout"], 600)
        self.step([(0, b"", b""), (0, b"", b"")])
        self.assertEqual(self.stub.calls[1]["timeout"], 60)

    def test_card_failure_exit_code_is_carried(self):
        outcome = self.step([(0, b"", b""), (2, b"", b"no such key\n")])
        self.assertEqual((outcome.step["exit_code"], outcome.cls), (2, None))
        self.assertEqual(outcome.stderr, b"no such key\n")

    def test_ssh_255_is_environment(self):
        outcome = self.step([(0, b"", b""), (255, b"", b"Connection refused")])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "ssh failed"))
        self.assertEqual(outcome.step["exit_code"], 255)
        self.check_schema(outcome.step)

    def test_ssh_cannot_start_is_environment(self):
        outcome = self.step([(0, b"", b""), OSError(2, "No such file")])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "ssh failed"))

    def test_step_timeout(self):
        exc = subprocess.TimeoutExpired("ssh", 7, output=b"partial\n")
        outcome = self.step([(0, b"", b""), exc], timeout=7)
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "step timeout"))
        self.assertIsNone(outcome.step["exit_code"])
        self.assertEqual(outcome.step["stdout_sha256"], lab.sha256_hex(b"partial\n"))
        self.assertEqual(len(self.stub.calls), 2)
        self.check_schema(outcome.step)

    def test_failed_upload_is_environment(self):
        outcome = self.step([(1, b"", b"denied")])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "upload failed"))
        self.assertEqual(len(self.stub.calls), 1)
        outcome = self.step([subprocess.TimeoutExpired("ssh", 30)])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "upload failed"))
        self.assertEqual(len(self.stub.calls), 1)

    def test_output_over_64_kib_is_cut(self):
        big = b"a" * (64 * 1024) + b"TAIL" * 100
        outcome = self.step([(0, b"", b""), (0, big, b"e" * (70 * 1024))])
        step = outcome.step
        self.assertTrue(step["truncated"])
        self.assertEqual(step["stdout_bytes"], 64 * 1024)
        self.assertEqual(step["stdout_sha256"], lab.sha256_hex(big[:64 * 1024]))
        self.assertEqual(len(outcome.stderr), 64 * 1024)
        self.check_schema(step)

    def test_excerpt_masked_and_printable(self):
        outcome = self.step([(0, b"", b""), (0, b"password=hunter2 \x1b[31mred\n", b"")])
        excerpt = outcome.step["excerpt"]
        self.assertIn("password=***", excerpt)
        self.assertNotIn("hunter2", excerpt)
        self.assertNotIn("\x1b", excerpt)

    def test_bad_phase_refused_before_any_call(self):
        exc = self.code(self.step, [], phase="steps")
        self.assertEqual(exc.code, 2)
        self.assertEqual(self.stub.calls, [])

    def big_console(self, size=17 * 1024 * 1024):
        """A sparse console.log of `size` bytes (no real 17 MiB written)."""
        console = self.vdir / "console.log"
        with open(console, "wb") as handle:
            handle.truncate(size)
        return console

    def test_run_step_stops_at_the_console_cap(self):
        console = self.big_console()
        before = self.snapshot_of(console)
        exc = self.code(self.step, [(0, b"", b""), (0, b"", b"")])
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", "console cap"))
        self.assertTrue(exc.message.startswith("console cap"))
        self.assertEqual(self.snapshot_of(console), before)       # never cut in place
        self.assertEqual(sorted(p.name for p in self.vdir.iterdir()), ["console.log", "key"])

    def test_run_step_reports_its_own_failure_first(self):
        self.big_console()
        outcome = self.step([(0, b"", b""), (255, b"", b"Connection refused")])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "ssh failed"))
        exc = self.code(self.step, [(0, b"", b""), (0, b"", b"")])   # the next call
        self.assertEqual((exc.cls, exc.reason), ("environment", "console cap"))

    def test_upload_and_run_have_no_agent_in_their_environment(self):
        with mock.patch.dict(os.environ, {"SSH_AUTH_SOCK": "/tmp/agent.1",
                                          "SSH_AGENT_PID": "77", "SSH_ASKPASS": "x"}):
            self.step([(0, b"", b""), (0, b"", b"")])
        self.assertEqual(len(self.stub.calls), 2)
        for call in self.stub.calls:
            self.assertIsInstance(call["env"], dict)
            self.assertNotIn("SSH_AUTH_SOCK", call["env"])
            self.assertNotIn("SSH_AGENT_PID", call["env"])
            self.assertNotIn("SSH_ASKPASS", call["env"])

    def test_run_step_passes_under_the_cap(self):
        self.big_console(1024 * 1024)
        outcome = self.step([(0, b"", b""), (0, b"", b"")])
        self.assertIsNone(outcome.cls)

    # check_console_cap
    def test_cap_passes_a_small_or_missing_file(self):
        console = self.big_console(1024 * 1024)
        before = self.snapshot_of(console)
        self.assertEqual(lab.check_console_cap(self.vdir), 1024 * 1024)
        self.assertEqual(self.snapshot_of(console), before)
        self.big_console(16 * 1024 * 1024)
        self.assertEqual(lab.check_console_cap(self.vdir), 16 * 1024 * 1024)
        console.unlink()
        self.assertEqual(lab.check_console_cap(self.vdir), 0)

    def test_cap_stops_over_16_mib(self):
        console = self.big_console(16 * 1024 * 1024 + 1)
        exc = self.code(lab.check_console_cap, self.vdir)
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", "console cap"))
        self.assertEqual(console.stat().st_size, 16 * 1024 * 1024 + 1)

    def test_cap_refuses_a_symlink(self):
        victim = self.root / "victim"
        with open(victim, "wb") as handle:
            handle.truncate(17 * 1024 * 1024)
        (self.vdir / "console.log").symlink_to(victim)
        exc = self.code(lab.check_console_cap, self.vdir)
        self.assertEqual(exc.cls, "refused")
        self.assertEqual(victim.stat().st_size, 17 * 1024 * 1024)

    def test_cap_refuses_a_directory(self):
        (self.vdir / "console.log").mkdir()
        self.assertEqual(self.code(lab.check_console_cap, self.vdir).cls, "refused")

    # collect_console
    RUN_ID = "20261205-0123abcd"

    def test_collect_writes_the_tail(self):
        data = b"c" * (300 * 1024) + b"end\n"
        (self.vdir / "console.log").write_bytes(data)
        path = lab.collect_console(self.handle, self.RUN_ID)
        self.assertEqual(path, self.paths.logs / self.RUN_ID / "console.log")
        self.assertEqual(path.read_bytes(), data[-256 * 1024:])
        self.assertEqual(stat_mode(path.parent), 0o700)
        self.assertEqual(stat_mode(path), 0o600)

    def test_collect_never_overwrites(self):
        (self.vdir / "console.log").write_bytes(b"new\n")
        run_dir = self.paths.logs / self.RUN_ID
        run_dir.mkdir(parents=True)
        (run_dir / "console.log").write_bytes(b"old\n")
        self.assertEqual(self.code(lab.collect_console, self.handle, self.RUN_ID).cls,
                         "refused")
        self.assertEqual((run_dir / "console.log").read_bytes(), b"old\n")

    def test_collect_follows_no_symlink(self):
        (self.vdir / "console.log").write_bytes(b"new\n")
        victim = self.root / "victim"
        victim.write_bytes(b"v")
        run_dir = self.paths.logs / self.RUN_ID
        run_dir.mkdir(parents=True)
        (run_dir / "console.log").symlink_to(victim)
        self.code(lab.collect_console, self.handle, self.RUN_ID)
        self.assertEqual(victim.read_bytes(), b"v")
        (run_dir / "console.log").unlink()
        run_dir.rmdir()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        run_dir.symlink_to(elsewhere)
        self.code(lab.collect_console, self.handle, self.RUN_ID)
        self.assertEqual(list(elsewhere.iterdir()), [])
        run_dir.unlink()
        (self.vdir / "console.log").unlink()
        (self.vdir / "console.log").symlink_to(victim)
        self.code(lab.collect_console, self.handle, self.RUN_ID)
        self.assertFalse(run_dir.exists())

    def test_collect_refuses_the_private_key(self):
        (self.vdir / "console.log").write_bytes(
            b"boot\n-----BEGIN OPENSSH PRIVATE KEY-----\nabc\n")
        exc = self.code(lab.collect_console, self.handle, self.RUN_ID)
        self.assertEqual(exc.code, 1)
        self.assertFalse((self.paths.logs / self.RUN_ID).exists())

    def test_collect_checks_the_run_id(self):
        (self.vdir / "console.log").write_bytes(b"x")
        for bad in ("../x", "20261205-0123abcd\n", "20261205-0123ABCD", "", None):
            with self.subTest(bad=bad):
                self.assertEqual(self.code(lab.collect_console, self.handle, bad).code, 2)
        self.assertFalse(self.paths.logs.exists())


class GuestSetupTest(ProtCase):
    """LB1-4a2-iii: install_script, prepare_guest (packages only, phase 1)
    and run_setup_commands (phase 2 only; LB1b-5) with stubs only."""

    SCEN = "dev/lab/scenarios/packages/test-card.toml"
    SETUP = "echo scaffold-marker > /tmp/lab-setup"
    PKG = "package | {name} | {family} | - | distro | none:distro repository | 20 | no | {approved}"

    def setUp(self):
        super().setUp()
        self.clock = [T0]
        self.vdir = self.vm("vm1", files=("key",))
        self.handle = types.SimpleNamespace(vm_id="vm1", vm_dir=self.vdir, port=2222,
                                            process=FakeProcess(), base_name="deb13",
                                            phase="setup")
        patch = mock.patch.object(lab, "NOW", lambda: self.clock[0])
        patch.start()
        self.addCleanup(patch.stop)
        self.stub = None

    def tearDown(self):
        if self.stub is not None:
            for call in self.stub.calls:
                argv = " ".join(a for a in call["argv"] if not a.startswith(str(self.root)))
                self.assertIn(call["argv"][0], ALLOWED_TOOLS)
                for text in ("curl", "pciutils", "scaffold-marker", "apt-get", "tail"):
                    self.assertNotIn(text, argv)
        super().tearDown()

    def prepare(self, results, packages=("curl",), family="debian"):
        self.stub = StepRunStub(self.clock, results)
        with mock.patch.object(lab, "RUN", self.stub):
            return lab.prepare_guest(self.handle, {"name": "deb13", "family": family},
                                     list(packages), self.root / self.SCEN, root=self.root)

    def setup_cmds(self, results, commands, first=0):
        self.handle.phase = "steps"
        self.stub = StepRunStub(self.clock, results)
        with mock.patch.object(lab, "RUN", self.stub):
            return lab.run_setup_commands(self.handle, list(commands), first)

    def approve(self, *names, family="debian", approved="yes"):
        self.write_sources(*(self.PKG.format(name=n, family=family, approved=approved)
                             for n in names))

    # install_script
    def test_install_script_text(self):
        self.assertEqual(lab.install_script("debian", ["curl", "lsof"]),
                         "set -e\nexport DEBIAN_FRONTEND=noninteractive\napt-get update\n"
                         "apt-get install -y --no-install-recommends curl lsof")
        self.assertEqual(lab.install_script("rhel", ["pciutils"]), "dnf install -y pciutils")
        self.assertEqual(lab.install_script("sles", ["gdb", "libstdc++6"]),
                         "set -e\nzypper -n refresh\n"
                         "zypper -n install --no-recommends gdb libstdc++6")

    def test_install_script_sles_refreshes_first(self):
        lines = lab.install_script("sles", ["gdb"]).split("\n")
        self.assertEqual(lines[0], "set -e")
        self.assertIn("zypper -n refresh", lines)
        self.assertLess(lines.index("zypper -n refresh"),
                        lines.index("zypper -n install --no-recommends gdb"))

    def test_install_script_empty_is_none(self):
        for family in ("rhel", "sles", "debian"):
            self.assertIsNone(lab.install_script(family, []))

    def test_install_script_refuses_bad_names(self):
        for bad in ("cu rl", "curl;reboot", "-y", "curl\n", "", "a/b", None):
            with self.subTest(bad=bad):
                self.assertEqual(self.code(lab.install_script, "debian", ["ok", bad]).code, 2)
        self.assertEqual(self.code(lab.install_script, "debian", "curl").code, 2)

    def test_install_script_refuses_unknown_family(self):
        for family in ("fedora", "all", "ubuntu", None):
            with self.subTest(family=family):
                self.assertEqual(self.code(lab.install_script, family, ["curl"]).code, 2)

    # prepare_guest
    def test_unapproved_package_stops_before_any_call(self):
        self.approve("curl", approved="no")
        with mock.patch.object(lab, "run_step", Recorder()) as rec:
            exc = self.code(self.prepare, [], packages=["curl"])
        self.assertIsInstance(exc, lab.ApprovalStop)
        self.assertEqual(exc.code, 4)
        self.assertEqual(rec.calls, [])
        self.assertEqual(self.stub.calls, [])
        self.assertEqual(self.paths.requests.read_text().splitlines(),
                         [f"request  package:debian:curl  2026-12-06  {self.SCEN}  distro"])

    def test_unlisted_package_stops_with_one_request(self):
        self.approve("curl")
        before = self.paths.sources.read_bytes()
        exc = self.code(self.prepare, [], packages=["curl", "pciutils"])
        self.assertEqual(exc.code, 4)
        self.assertEqual(self.stub.calls, [])
        self.assertEqual(self.paths.requests.read_text().splitlines(),
                         [f"request  package:debian:pciutils  2026-12-06  {self.SCEN}  -  "
                          "add a row with approved no"])
        self.assertEqual(self.paths.sources.read_bytes(), before)

    def test_bad_name_refused_before_any_request(self):
        self.approve("curl")
        self.assertEqual(self.code(self.prepare, [], packages=["curl;reboot"]).code, 2)
        self.assertFalse(self.paths.requests.exists())
        self.assertEqual(self.stub.calls, [])

    def test_approved_runs_install_then_log(self):
        # LB1b-5: prepare_guest no longer takes setup commands; phase 1 is
        # the install and the log read only.
        self.approve("curl")
        ok = (0, b"", b"")
        steps = self.prepare([ok, (0, b"done\n", b""), ok, (0, b"Start-Date\n", b"")])
        upload, run = lab.upload_argv(self.vdir, 2222), lab.run_script_argv(self.vdir, 2222)
        calls = self.stub.calls
        self.assertEqual([c["argv"] for c in calls], [upload, run] * 2)
        self.assertEqual([c["input"] for c in calls[0::2]],
                         [lab.script_text(t).encode() for t in (
                             lab.install_script("debian", ["curl"]),
                             "tail -n 50 /var/log/apt/history.log")])
        self.assertEqual([c["timeout"] for c in calls[1::2]], [600, 60])
        self.assertEqual([(s["index"], s["phase"], s["exit_code"]) for s in steps],
                         [(0, "setup", 0), (1, "setup", 0)])

    def test_prepare_guest_takes_no_setup_commands(self):
        self.assertNotIn("setup_commands",
                         inspect.signature(lab.prepare_guest).parameters)

    def test_log_commands_per_family(self):
        for family, log in (("rhel", "/var/log/dnf.log"), ("sles", "/var/log/zypp/history")):
            with self.subTest(family=family):
                self.approve("gdb", family=family)
                ok = (0, b"", b"")
                self.prepare([ok, ok, ok, ok], packages=["gdb"], family=family)
                self.assertEqual(self.stub.calls[2]["input"],
                                 lab.script_text(f"tail -n 50 {log}").encode())

    def test_failed_log_read_is_ignored(self):
        self.approve("curl")
        ok = (0, b"", b"")
        steps = self.prepare([ok, ok, ok, (255, b"", b"lost")])
        self.assertEqual([s["index"] for s in steps], [0])

    def test_install_failure_is_scenario_bug(self):
        self.approve("curl")
        out = b"E: Unable to locate package curl\x1b[0m " + b"y" * 500
        exc = self.code(self.prepare, [(0, b"", b""), (100, out, b"")])
        self.assertEqual((exc.code, exc.cls), (1, "scenario bug"))
        self.assertEqual(len(exc.reason), 200)
        self.assertTrue(exc.reason.startswith("E: Unable to locate package curl"))
        self.assertTrue(exc.reason.isprintable())
        self.assertEqual(len(self.stub.calls), 2)        # no log read

    # run_setup_commands (phase 2 only)
    def test_setup_failure_is_scenario_bug(self):
        ok = (0, b"", b"")
        exc = self.code(self.setup_cmds, [ok, ok, ok, (1, b"", b"z" * 300)],
                        [self.SETUP, "true"])
        self.assertEqual((exc.code, exc.cls), (1, "scenario bug"))
        self.assertEqual(exc.reason, "z" * 200)
        self.assertEqual(len(self.stub.calls), 4)

    def test_setup_commands_in_phase_steps(self):
        steps = self.setup_cmds([(0, b"", b""), (0, b"", b"")], [self.SETUP])
        self.assertEqual([(s["index"], s["phase"]) for s in steps], [(0, "setup")])
        self.assertEqual(self.stub.calls[0]["input"], lab.script_text(self.SETUP).encode())
        steps = self.setup_cmds([(0, b"", b"")] * 4, [self.SETUP, "true"], first=2)
        self.assertEqual([(s["index"], s["phase"]) for s in steps],
                         [(2, "setup"), (3, "setup")])

    def test_setup_commands_never_run_in_phase_setup(self):
        self.stub = StepRunStub(self.clock, [])
        with mock.patch.object(lab, "RUN", self.stub):
            exc = self.code(lab.run_setup_commands, self.handle, [self.SETUP])
        self.assertEqual(exc.code, 2)
        self.assertEqual(self.stub.calls, [])

    def test_setup_commands_must_be_strings(self):
        self.assertEqual(self.code(self.setup_cmds, [], ["true", 3]).code, 2)
        self.assertEqual(self.stub.calls, [])

    def test_install_environment_failure(self):
        self.approve("curl")
        exc = self.code(self.prepare, [(0, b"", b""), (255, b"", b"refused")])
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", "ssh failed"))

    def test_only_in_phase_setup(self):
        self.approve("curl")
        self.handle.phase = "steps"
        self.assertEqual(self.code(self.prepare, []).code, 2)
        self.assertEqual(self.stub.calls, [])


VM_SCENARIO = """schema = 1
card = "test-card"
[[target]]
name = "alma9"
family = "rhel"
release = "rhel9"
image = "alma9-genericcloud"
{extra}
[[row]]
family = "all"
command = "uname -r"
targets = ["alma9"]
kind = "vm"
changes_state = false
kernel_dependent = false
[[row.check]]
form = "regex"
pattern = "^[0-9]"
"""


class LifeProcess:
    """A fake QEMU process: poll() answers `code` (None while running)."""

    def __init__(self, pid):
        self.pid, self.code = pid, None

    def poll(self):
        return self.code

    def terminate(self):
        raise AssertionError("terminate")

    def kill(self):
        raise AssertionError("kill")


class LifeRun(VmRunStub):
    """RUN stub for the VM life cycle: ssh-keygen, xorriso and qemu-img as in
    VmRunStub; ssh answers by its fixed remote command. `poweroff` is
    "exit" (the guest goes down, ssh reports 255) or "ignore"."""

    def __init__(self, test):
        super().__init__(test.events)
        self.test, self.poweroff, self.collect = test, "exit", {}
        # LB1b-8: callables giving the exit code of `ssh ... true` and of the
        # cloud-init wait (None: 0).
        self.ready, self.cloud_init = None, None

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        if argv[0] != "ssh":
            return super().__call__(argv, timeout, input)
        self.calls.append({"argv": list(argv), "timeout": timeout, "env": env})
        remote = argv[-1]
        self.events.append(("ssh", remote))
        if remote == lab.REMOTE_READY and self.ready is not None:
            return subprocess.CompletedProcess(argv, self.ready(), b"", b"")
        if remote == lab.REMOTE_CLOUD_INIT and self.cloud_init is not None:
            return subprocess.CompletedProcess(argv, self.cloud_init(), b"", b"failed")
        if remote == lab.REMOTE_POWEROFF:
            if self.poweroff == "exit":
                self.test.current().code = 0
                return subprocess.CompletedProcess(argv, 255, b"", b"closed")
            if isinstance(self.poweroff, BaseException):
                raise self.poweroff
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        if remote.startswith("sudo -n head -c "):
            data = self.collect.get(remote.split(" -- ", 1)[1])
            if data is None:
                return subprocess.CompletedProcess(argv, 1, b"", b"No such file")
            return subprocess.CompletedProcess(argv, 0, data, b"")
        return subprocess.CompletedProcess(argv, 0, b"", b"")


class VmLifeTest(ProtCase):
    """LB1-4a3: stop_vm, boot_existing, the hooks, the phase change, row
    snapshots, `up` and `collect`, with stubs only: no process, no socket,
    no signal, no real lab tree."""

    SCEN = "dev/lab/scenarios/packages/test-card.toml"

    def setUp(self):
        super().setUp()
        self.base = self.protect_file("alma9-genericcloud.qcow2", kind="plain")
        self.write_sources(IMAGE_ROW.format(approved="yes"))
        self.events, self.spawned, self.processes = [], [], []
        self.signals, self.clock, self.sleeps = [], [T0], []
        self.on_signal = {}             # sig -> True when it ends the process
        self.foreign = set()            # pids whose cmdline lacks the vm dir
        self.run = LifeRun(self)

        def spawn(argv):
            process = LifeProcess(5000 + len(self.processes))
            self.processes.append(process)
            self.spawned.append(list(argv))
            self.events.append(("spawn", "restrict" if ",restrict=on" in " ".join(argv)
                                else "open"))
            return process

        def sleep(seconds):
            self.sleeps.append(seconds)
            self.clock[0] += datetime.timedelta(seconds=seconds)

        def send(pid, sig):
            self.signals.append((pid, sig, self.clock[0]))
            self.events.append(("signal", sig))
            if self.on_signal.get(sig):
                for process in self.processes:
                    if process.pid == pid:
                        process.code = -sig

        def cmdline(pid):
            if pid in self.foreign:
                return b"/usr/bin/other\0--flag\0"
            vdirs = {os.path.realpath(self.paths.vms / n) for n in os.listdir(self.paths.vms)}
            return b"qemu-system-x86_64\0" + b"\0".join(
                f"file:{v}/console.log".encode() for v in sorted(vdirs)) + b"\0"

        patches = [mock.patch.object(lab, "RUN", self.run),
                   mock.patch.object(lab, "SPAWN", spawn),
                   mock.patch.object(lab, "SIGNAL", send),
                   mock.patch.object(lab, "PROC_CMDLINE", cmdline),
                   mock.patch.object(lab, "PORT_FREE", lambda port: True),
                   mock.patch.object(lab, "PID_ALIVE", lambda pid: any(
                       p.pid == pid and p.code is None for p in self.processes)),
                   mock.patch.object(lab, "SLEEP", sleep),
                   mock.patch.object(lab, "NOW", lambda: self.clock[0]),
                   mock.patch.object(lab, "_LIVE", {})]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def tearDown(self):
        for argv in self.run.argvs():
            self.assertIn(argv[0], ALLOWED_TOOLS)
        for argv in self.spawned:
            self.assertEqual(argv[0], "qemu-system-x86_64")
        pids = {p.pid for p in self.processes}
        for pid, _sig, _when in self.signals:
            self.assertIn(pid, pids)
            self.assertNotIn(pid, self.foreign)
        super().tearDown()

    def current(self):
        return self.processes[-1]

    def start(self, phase="steps", vm="vm1"):
        handle = lab.start_vm(self.root, vm, "alma9-genericcloud", "alma9", phase,
                              phase == "steps", scenario=self.SCEN)
        return lab.wait_ready(handle)

    def kinds(self):
        out = []
        for event in self.events:
            if event[0] == "run":
                argv = event[1]
                out.append(" ".join(argv[1:4]) if argv[:2] == ["qemu-img", "snapshot"]
                           else "qemu --version" if argv[0] == "qemu-system-x86_64"
                           else argv[0] + (" " + argv[1] if argv[0] == "qemu-img" else ""))
            elif event[0] == "ssh":
                out.append({lab.REMOTE_POWEROFF: "poweroff", lab.REMOTE_READY: "ready",
                            lab.REMOTE_CLOUD_INIT: "cloud-init"}.get(event[1], "ssh"))
            elif event[0] == "body":
                out.append("body")
            else:
                out.append(f"{event[0]} {event[1]}")
        return out

    def meta(self, vm="vm1"):
        return json.loads((self.paths.vms / vm / "meta.json").read_text())

    def scenario_file(self, extra=""):
        path = self.root / self.SCEN
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(VM_SCENARIO.format(extra=extra), encoding="utf-8")
        return path

    # stop_vm
    def test_stop_clean_poweroff_sends_no_signal(self):
        handle = self.start()
        self.events.clear()
        self.assertEqual(lab.stop_vm(handle), "clean")
        self.assertEqual(self.kinds(), ["poweroff"])
        self.assertEqual(self.signals, [])
        self.assertEqual(self.run.argvs()[-1],
                         lab.ssh_argv(handle.vm_dir, handle.port, [lab.REMOTE_POWEROFF]))
        self.assertFalse((handle.vm_dir / "pid").exists())
        self.assertEqual(lab.stop_vm(handle), "clean")      # already off: no ssh
        self.assertEqual(self.kinds(), ["poweroff"])

    # down (LB3-G1): the ordered stop of a VM kept by another process
    def kept(self, vm="vm1"):
        """A running VM booted by another tool process (`up --keep`)."""
        handle = self.start(vm=vm)
        (handle.vm_dir / "keep").write_text("")
        lab._LIVE.clear()
        self.events.clear()
        self.run.calls.clear()
        return handle

    def test_down_missing_vm_is_exit_1(self):
        err = self.code(lab.down, "vm9", self.root)
        self.assertEqual(err.code, 1)
        self.assertIn("no such vm", err.message)
        self.assertEqual((self.signals, self.run.calls), ([], []))

    def test_down_running_kept_vm_is_a_clean_ordered_stop(self):
        handle = self.kept()
        before = set(os.listdir(handle.vm_dir))
        self.assertEqual(lab.down("vm1", self.root), "clean")
        self.assertEqual(self.kinds(), ["poweroff"])
        self.assertEqual(self.run.argvs()[-1],
                         lab.ssh_argv(handle.vm_dir, handle.port, [lab.REMOTE_POWEROFF]))
        self.assertEqual(self.signals, [])
        self.assertTrue(handle.vm_dir.is_dir())
        self.assertEqual(set(os.listdir(handle.vm_dir)), before - {"pid"})
        self.assertIn("keep", before)

    def test_down_guest_ignoring_poweroff_gets_sigterm(self):
        handle = self.kept()
        pid = handle.process.pid
        self.run.poweroff = "ignore"
        self.on_signal[signal.SIGTERM] = True
        self.assertEqual(lab.down("vm1", self.root), "sigterm")
        self.assertEqual([(p, s) for p, s, _w in self.signals], [(pid, signal.SIGTERM)])
        self.assertFalse((handle.vm_dir / "pid").exists())
        self.assertTrue((handle.vm_dir / "meta.json").exists())

    def test_down_not_running_touches_nothing(self):
        handle = self.kept()
        handle.process.code = 0                         # dead pid
        listing = sorted(os.listdir(handle.vm_dir))
        self.assertEqual(lab.down("vm1", self.root), "not-running")
        self.assertEqual(sorted(os.listdir(handle.vm_dir)), listing)
        (handle.vm_dir / "pid").unlink()                # no pid file
        listing = sorted(os.listdir(handle.vm_dir))
        self.assertEqual(lab.down("vm1", self.root), "not-running")
        self.assertEqual(sorted(os.listdir(handle.vm_dir)), listing)
        self.assertEqual((self.signals, self.run.calls), ([], []))

    def test_down_foreign_pid_is_not_running_and_never_signalled(self):
        handle = self.kept()
        self.foreign.add(handle.process.pid)
        self.assertEqual(lab.down("vm1", self.root), "not-running")
        self.assertTrue((handle.vm_dir / "pid").exists())
        self.assertEqual((self.signals, self.run.calls), ([], []))

    def test_cmd_down_exit_codes_and_lines(self):
        self.kept()
        args = types.SimpleNamespace(vm="vm1")
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(lab.cmd_down(args), 0)
            self.assertEqual(lab.cmd_down(args), 0)
        self.assertEqual(out.getvalue().splitlines(),
                         ["stopped  vm1 (clean)", "not running  vm1"])
        with mock.patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(lab.main(["down", "vm9"]), 1)

    def test_every_ssh_call_has_no_agent_in_its_environment(self):
        self.scenario_file('collect = ["/var/log/messages"]')
        with mock.patch.dict(os.environ, {"SSH_AUTH_SOCK": "/tmp/agent.1",
                                          "SSH_AGENT_PID": "77", "SSH_ASKPASS": "x"}):
            handle = self.start()                       # ready and cloud-init
            (handle.vm_dir / "console.log").write_bytes(b"boot ok\n")
            self.run.collect = {"/var/log/messages": b"hello\n"}
            lab.collect_files(handle, ["/var/log/messages"], "20261206-0000abcd")
            lab.stop_vm(handle)                         # poweroff
        ssh = [c for c in self.run.calls if c["argv"][0] == "ssh"]
        remotes = [c["argv"][-1] for c in ssh]
        self.assertIn(lab.REMOTE_CLOUD_INIT, remotes)
        self.assertIn(lab.REMOTE_POWEROFF, remotes)
        self.assertTrue(any(r.startswith("sudo -n head -c ") for r in remotes))
        for call in ssh:
            self.assertIsInstance(call["env"], dict)
            self.assertNotIn("SSH_AUTH_SOCK", call["env"])

    def test_stop_sigterm_after_60_s(self):
        handle = self.start()
        self.run.poweroff = "ignore"
        self.on_signal[signal.SIGTERM] = True
        begin = self.clock[0]
        self.assertEqual(lab.stop_vm(handle), "sigterm")
        self.assertEqual([(p, s) for p, s, _w in self.signals],
                         [(handle.process.pid, signal.SIGTERM)])
        waited = (self.signals[0][2] - begin).total_seconds()
        self.assertGreaterEqual(waited, 60)
        self.assertLess(waited, 62)

    def test_stop_sigkill_30_s_after_sigterm(self):
        handle = self.start()
        self.run.poweroff = subprocess.TimeoutExpired(["ssh"], 30)  # ssh failure ignored
        self.on_signal[signal.SIGKILL] = True
        self.assertEqual(lab.stop_vm(handle), "sigkill")
        (p1, s1, w1), (p2, s2, w2) = self.signals
        self.assertEqual((p1, s1, p2, s2), (handle.process.pid, signal.SIGTERM,
                                            handle.process.pid, signal.SIGKILL))
        self.assertGreaterEqual((w2 - w1).total_seconds(), 30)
        self.assertLess((w2 - w1).total_seconds(), 32)
        self.assertFalse((handle.vm_dir / "pid").exists())

    def test_stop_fails_when_sigkill_does_not_end_it(self):
        handle = self.start()
        self.run.poweroff = "ignore"
        err = self.code(lab.stop_vm, handle)
        self.assertEqual((err.code, err.cls), (1, "environment"))
        self.assertEqual(len(self.signals), 2)
        self.assertTrue((handle.vm_dir / "pid").exists())

    def test_never_signals_a_pid_without_the_vm_dir(self):
        handle = self.start()
        self.run.poweroff = "ignore"
        self.foreign.add(handle.process.pid)
        err = self.code(lab.stop_vm, handle)
        self.assertEqual(err.code, 1)
        self.assertIn("not signalled", err.message)
        self.assertEqual(self.signals, [])
        # A pid file that names another pid: nothing is sent either.
        self.foreign.clear()
        (handle.vm_dir / "pid").write_text("31337\n")
        self.assertIn("not signalled", self.code(lab.stop_vm, handle).message)
        self.assertEqual(self.signals, [])

    def test_stop_never_signals_a_process_that_is_not_a_qemu(self):    # LB1b-10
        handle = self.start()
        self.run.poweroff = "ignore"
        vdir = real(handle.vm_dir)
        for argv0 in ("sleep", "bash"):
            with self.subTest(argv0=argv0):
                raw = b"\0".join(os.fsencode(a) for a in (
                    argv0, "-pidfile", f"{vdir}/pid", f"file:{vdir}/console.log")) + b"\0"
                with mock.patch.object(lab, "PROC_CMDLINE", lambda pid: raw):
                    err = self.code(lab.stop_vm, handle)
                self.assertEqual(err.code, 1)
                self.assertIn("not signalled", err.message)
                self.assertEqual(self.signals, [])
        # the same process with a qemu argv[0] and a path prefix is signalled
        raw = b"\0".join(os.fsencode(a) for a in (
            "/usr/bin/qemu-system-x86_64", "-pidfile", f"{vdir}/pid")) + b"\0"
        self.on_signal[signal.SIGTERM] = True
        with mock.patch.object(lab, "PROC_CMDLINE", lambda pid: raw):
            self.assertEqual(lab.stop_vm(handle), "sigterm")
        self.assertEqual([s for _p, s, _w in self.signals], [signal.SIGTERM])

    def test_stop_without_a_pid_file_signals_nothing(self):
        handle = self.start()
        self.run.poweroff = "ignore"
        (handle.vm_dir / "pid").unlink()
        err = self.code(lab.stop_vm, handle)
        self.assertIn("not signalled", err.message)
        self.assertEqual(self.signals, [])

    # boot_existing and the hooks
    def test_boot_existing_reuses_the_overlay(self):
        handle = self.start(phase="setup")
        overlay = handle.vm_dir / "overlay.qcow2"
        inode = overlay.stat().st_ino
        lab.stop_vm(handle)
        self.events.clear()
        with mock.patch.object(lab, "create_overlay",
                               side_effect=AssertionError("create_overlay")):
            again = lab.boot_existing(handle, True)
        self.assertIs(again, handle)
        self.assertEqual(self.kinds(), ["spawn restrict", "ready", "cloud-init"])
        golden = lab.qemu_argv(handle.vm_dir, handle.port, True, lab.load_guard(self.paths))
        self.assertEqual(self.spawned[-1], golden)
        self.assertIs(handle.process, self.current())
        self.assertEqual(overlay.stat().st_ino, inode)
        self.assertEqual((handle.vm_dir / "pid").read_text(), f"{self.current().pid}\n")
        # Refused while it runs; a meta dict gives a new handle.
        self.assertEqual(self.code(lab.boot_existing, handle, True).code, 1)
        lab.stop_vm(handle)
        other = lab.boot_existing(lab.read_meta(handle.vm_dir), False)
        self.assertEqual((other.vm_id, other.port), ("vm1", handle.port))
        self.assertNotIn(",restrict=on", " ".join(self.spawned[-1]))

    def test_snapshot_and_revert_with_the_real_hooks(self):
        handle = self.start()
        overlay = real(handle.vm_dir / "overlay.qcow2")
        for verb, flag in (("snapshot", "-c"), ("revert", "-a")):
            self.events.clear()
            code, _out, err = self.main(verb, "vm1", "keep-1")
            self.assertEqual(code, 0, err)
            self.assertEqual(self.kinds(), ["poweroff", f"snapshot {flag} keep-1",
                                            "spawn restrict", "ready", "cloud-init"])
            self.assertIn(["qemu-img", "snapshot", flag, "keep-1", overlay], self.run.argvs())
        self.assertEqual(self.signals, [])
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_hooks_rebuild_a_handle_from_meta_and_pid(self):
        handle = self.start()
        lab._LIVE.clear()                   # as if another tool process booted it
        self.events.clear()
        lab.snapshot_overlay("vm1", "n1", "-c")
        self.assertEqual(self.kinds(), ["poweroff", "snapshot -c n1", "spawn restrict",
                                        "ready", "cloud-init"])
        self.assertNotEqual(handle.process, self.current())

    def test_snapshot_refuses_a_base_as_target(self):
        folder = self.vm("vm2", files=())
        (folder / "overlay.qcow2").symlink_to(self.base)
        for verb in ("snapshot", "revert"):
            code, _out, err = self.main(verb, "vm2", "n")
            self.assertEqual(code, 1)
            self.assertIn("STOP protected:", err)
        self.assertEqual(self.events, [])
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    # phase change
    def test_phase_change_with_setup(self):
        handle = self.start(phase="setup")
        self.assertEqual(self.meta()["phase"], "setup")
        lab.enter_steps_phase(handle)
        self.assertEqual(self.kinds(), [
            "ssh-keygen", "xorriso", "qemu-img create",
            "spawn open", "ready", "cloud-init",
            "poweroff", "snapshot -c lab-base", "spawn restrict", "ready", "cloud-init"])
        self.assertEqual(handle.phase, "steps")
        self.assertEqual(self.meta()["phase"], "steps")
        self.assertEqual(self.meta()["scenario"], self.SCEN)

    def test_phase_change_without_setup(self):
        handle = self.start(phase="steps")
        lab.enter_steps_phase(handle)
        self.assertEqual(self.kinds(), [
            "ssh-keygen", "xorriso", "qemu-img create", "spawn restrict", "ready",
            "cloud-init", "poweroff", "snapshot -c lab-base", "spawn restrict", "ready",
            "cloud-init"])
        self.assertEqual(self.meta()["phase"], "steps")

    def test_update_meta_phase_keeps_the_other_fields(self):
        handle = self.start(phase="setup")
        before = self.meta()
        lab.update_meta_phase(handle.vm_dir, "steps")
        self.assertEqual(self.meta(), dict(before, phase="steps"))
        self.assertEqual(self.code(lab.update_meta_phase, handle.vm_dir, "boot").code, 2)

    # row snapshots
    def test_row_snapshot_reverts_after_the_row(self):
        handle = self.start()
        self.events.clear()
        with lab.row_snapshot(handle, 3, True):
            self.events.append(("body",))
        cycle = ["spawn restrict", "ready", "cloud-init"]
        self.assertEqual(self.kinds(), ["poweroff", "snapshot -c pre-3", *cycle, "body",
                                        "poweroff", "snapshot -a pre-3", *cycle])

    def test_row_snapshot_reverts_when_the_row_fails(self):
        handle = self.start()
        self.events.clear()
        with self.assertRaises(RuntimeError):
            with lab.row_snapshot(handle, 0, True):
                self.events.append(("body",))
                raise RuntimeError("row failed")
        self.assertEqual([k for k in self.kinds() if k.startswith(("snapshot", "body"))],
                         ["snapshot -c pre-0", "body", "snapshot -a pre-0"])

    def test_row_snapshot_does_not_revert_after_a_cap_stop(self):
        handle = self.start()
        for stop in (lab.OverlayCapStop("overlay cap: x"), lab.BudgetStop("budget: x")):
            with self.subTest(stop=type(stop).__name__):
                self.events.clear()
                with self.assertRaises(type(stop)):
                    with lab.row_snapshot(handle, 0, True):
                        self.events.append(("body",))
                        raise stop
                self.assertEqual([k for k in self.kinds() if k.startswith(("snapshot", "body"))],
                                 ["snapshot -c pre-0", "body"])

    def test_row_snapshot_skips_read_only_rows_and_phase_setup(self):
        handle = self.start()
        self.events.clear()
        with lab.row_snapshot(handle, 1, False):
            self.events.append(("body",))
        self.assertEqual(self.kinds(), ["body"])
        handle.phase = "setup"
        with self.assertRaises(lab.LabError):
            with lab.row_snapshot(handle, 1, True):
                self.fail("body ran")
        for bad in (-1, True, "1"):
            self.assertEqual(self.code(lab.snapshot_pre_row, handle, bad).code, 2)

    # up
    def test_up_prints_vm_and_port(self):
        self.scenario_file()
        code, out, err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 0, err)
        vm = os.listdir(self.paths.vms)[0]
        self.assertRegex(vm, r"^up-[0-9a-f]{8}$")
        self.assertEqual(out, f"vm {vm} port {lab.VM_PORT_FIRST}\n")
        self.assertFalse((self.paths.vms / vm / "keep").exists())
        self.assertEqual(self.kinds()[3:], ["spawn restrict", "ready", "cloud-init",
                                            "poweroff", "snapshot -c lab-base",
                                            "spawn restrict", "ready", "cloud-init"])
        self.assertIsNone(self.current().code)          # left running for the caller

    # LB1b-10, finding 6: a stop signal during `up`
    def interrupting_cloud_init(self, on_call):
        calls = []

        def cloud_init():
            calls.append(1)
            if len(calls) == on_call:
                lab.request_interrupt(signal.SIGTERM)
                lab.check_interrupt()                   # what _run does in its read loop
            return 0
        self.run.cloud_init = cloud_init

    def test_interrupted_up_stops_the_guest_releases_the_lock_and_exits_1(self):
        self.scenario_file()
        self.paths.registered_lock.write_text(f"up-x {os.getpid()}\n")
        for on_call in (1, 2):          # while the first boot waits; after the phase change
            with self.subTest(on_call=on_call):
                self.events.clear()
                self.interrupting_cloud_init(on_call)
                code, out, err = self.main("up", str(self.root / self.SCEN))
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertIn("lab: interrupted: signal SIGTERM", err)
                self.assertEqual(self.kinds()[-1], "poweroff")
                self.assertTrue(all(p.code is not None for p in self.processes))
                self.assertFalse(self.paths.registered_lock.exists())
                self.assertEqual(len(self.set_signal_calls) % 7, 0)     # restored each time
                self.paths.registered_lock.write_text(f"up-x {os.getpid()}\n")
                for vm in os.listdir(self.paths.vms):       # owner gone: stale for the next run
                    lab._drop_owner_pid(self.paths.vms / vm)
                    self.assertEqual(lab.stale_vms(self.root).stale, [vm])
                    lab.destroy_vm(vm, self.root)
                self.set_signal_calls.clear()
        self.assertEqual(self.signals, [])

    def test_up_destroys_stale_dirs_before_start(self):
        self.scenario_file()
        stale = self.vm("old1", files=("overlay.qcow2", "seed.iso"))
        (stale / "owner.pid").write_text("31337\n")
        (stale / "pid").write_text("31338\n")
        order = []
        real_destroy, real_start = lab.destroy_stale, lab.start_vm

        def destroy(root=None):
            order.append("destroy_stale")
            return real_destroy(root)

        def start(*args, **kwargs):
            order.append("start_vm")
            return real_start(*args, **kwargs)

        with mock.patch.object(lab, "destroy_stale", destroy), \
                mock.patch.object(lab, "start_vm", start):
            code, out, err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 0, err)
        self.assertEqual(order, ["destroy_stale", "start_vm"])
        self.assertFalse(stale.exists())
        self.assertIn("lab: stale: destroyed  old1", err)
        self.assertTrue(out.startswith("vm up-"))
        self.assertEqual(self.signals, [])
        self.assertEqual(self.kinds()[0], "ssh-keygen")

    def test_up_keep_and_setup_phase(self):
        # LB1b-5: setup without packages has no network phase; the setup
        # command (upload, run) comes after the restricted boot.
        self.scenario_file('setup = ["echo scaffold"]')
        code, out, err = self.main("up", str(self.root / self.SCEN), "--target", "alma9",
                                   "--keep")
        self.assertEqual(code, 0, err)
        vm = os.listdir(self.paths.vms)[0]
        self.assertEqual((self.paths.vms / vm / "keep").read_text(), "keep\n")
        self.assertEqual(self.kinds()[3:], ["spawn restrict", "ready", "cloud-init",
                                            "poweroff", "snapshot -c lab-base",
                                            "spawn restrict", "ready", "cloud-init",
                                            "ssh", "ssh"])
        self.assertNotIn("spawn open", self.kinds())
        self.assertEqual(self.meta(vm)["phase"], "steps")

    def test_up_packages_then_offline_setup(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="yes"))
        self.scenario_file('packages = ["pciutils"]\nsetup = ["echo scaffold"]')
        code, _out, err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 0, err)
        vm = os.listdir(self.paths.vms)[0]
        # install (upload, run), log read (upload, run) in phase 1; the setup
        # command (upload, run) only after the restricted reboot.
        self.assertEqual(self.kinds()[3:], ["spawn open", "ready", "cloud-init",
                                            "ssh", "ssh", "ssh", "ssh", "poweroff",
                                            "snapshot -c lab-base", "spawn restrict",
                                            "ready", "cloud-init", "ssh", "ssh"])
        self.assertEqual(self.meta(vm)["phase"], "steps")

    def test_up_stops_on_an_unapproved_image(self):
        self.write_sources(IMAGE_ROW.format(approved="no"))
        self.scenario_file()
        code, _out, err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 4)
        self.assertIn("needs approval: image:alma9-genericcloud", err)
        lines = self.paths.requests.read_text().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("request  image:alma9-genericcloud  "))
        self.assertEqual((self.events, self.spawned), ([], []))

    def test_up_refusals(self):
        self.scenario_file()
        self.assertEqual(self.main("up", str(self.root / self.SCEN), "--target", "x")[0], 2)
        self.base.chmod(0o644)
        self.base.unlink()
        self.assertEqual(self.main("up", str(self.root / self.SCEN))[0], 1)
        self.assertEqual(self.spawned, [])

    def test_up_stops_the_guest_when_it_fails(self):
        self.scenario_file()
        self.run.fail = [0, 0, 0, 1]             # keygen, seed, create; snapshot fails
        code, _out, _err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 1)
        # The boot hook still runs after the failed snapshot; then `up` stops it.
        self.assertEqual(self.kinds()[-6:], ["poweroff", "snapshot -c lab-base",
                                             "spawn restrict", "ready", "cloud-init",
                                             "poweroff"])
        self.assertTrue(all(p.code is not None for p in self.processes))

    # collect
    def test_collect_argv_golden_and_refusals(self):
        vdir = self.vm("vm1", files=("key",))
        argv = lab.collect_argv(vdir, 2222, "/var/log/messages")
        self.assertEqual(argv[:-1], lab.ssh_argv(vdir, 2222, ["true"])[:-1])
        self.assertEqual(argv[-1], "sudo -n head -c 1048577 -- /var/log/messages")
        for bad in ("/var/log/../../etc/shadow", "var/log/x", "/var/log/x\n", "/a b",
                    "/a;reboot", "/", "/" + "a" * 201, "", None, "/a$(id)"):
            with self.subTest(bad=bad):
                self.assertEqual(self.code(lab.collect_argv, vdir, 2222, bad).code, 2)

    def test_scenario_refuses_a_bad_collect_path(self):
        for bad in ('"/x/../y"', '"rel/x"', '"/x\\n"'):
            with self.subTest(bad=bad):
                path = self.scenario_file(f"collect = [{bad}]")
                self.assertEqual(self.code(lab.load_scenario, path).code, 2)

    def test_collect_pulls_files_and_the_console(self):
        self.scenario_file('collect = ["/var/log/messages", "/var/log/big", "/gone"]')
        handle = self.start()
        (handle.vm_dir / "console.log").write_bytes(b"boot ok\n")
        self.run.collect = {"/var/log/messages": b"hello\n",
                            "/var/log/big": b"x" * (lab.COLLECT_MAX_BYTES + 1)}
        code, out, err = self.main("collect", "vm1", "--run", "20261206-0000abcd")
        self.assertEqual(code, 0, err)
        run_dir = self.paths.logs / "20261206-0000abcd"
        self.assertEqual((run_dir / "var_log_messages").read_bytes(), b"hello\n")
        self.assertFalse((run_dir / "var_log_big").exists())
        self.assertIn("over 1048576 bytes; not copied", out)
        self.assertIn("/gone  -  exit 1", out)
        self.assertEqual((run_dir / "console.log").read_bytes(), b"boot ok\n")
        self.assertEqual(stat_mode(run_dir / "var_log_messages"), 0o600)
        # Never overwritten: a second pull into the same run is refused.
        self.run.collect["/var/log/messages"] = b"changed\n"
        self.assertEqual(self.main("collect", "vm1", "--run", "20261206-0000abcd")[0], 1)
        self.assertEqual((run_dir / "var_log_messages").read_bytes(), b"hello\n")

    def test_collect_does_not_follow_a_link(self):
        self.scenario_file('collect = ["/etc/os-release"]')
        handle = self.start()
        (handle.vm_dir / "console.log").write_bytes(b"x")
        run_dir = self.paths.logs / "20261206-0000abcd"
        run_dir.mkdir(parents=True)
        victim = self.root / "victim"
        victim.write_bytes(b"keep")
        (run_dir / "etc_os-release").symlink_to(victim)
        self.run.collect = {"/etc/os-release": b"ID=almalinux\n"}
        self.assertEqual(self.main("collect", "vm1", "--run", "20261206-0000abcd")[0], 1)
        self.assertEqual(victim.read_bytes(), b"keep")

    # LB1b-9: the read cap of the call sites that need more than 64 KiB
    def test_collect_asks_for_one_mib_plus_one_and_keeps_a_one_mib_file(self):
        self.scenario_file('collect = ["/var/log/one", "/var/log/over"]')
        handle = self.start()
        (handle.vm_dir / "console.log").write_bytes(b"boot ok\n")
        exact = b"e" * lab.COLLECT_MAX_BYTES
        self.run.collect = {"/var/log/one": exact,
                            "/var/log/over": b"o" * (lab.COLLECT_MAX_BYTES + 1)}
        caps, real = [], self.run

        def spy(argv, timeout=None, input=None, env=None, max_bytes=None):
            if argv[-1].startswith("sudo -n head -c "):
                caps.append(max_bytes)
            return real(argv, timeout, input, env)
        with mock.patch.object(lab, "RUN", spy):
            code, out, err = self.main("collect", "vm1", "--run", "20261206-0000abcd")
        self.assertEqual(code, 0, err)
        self.assertEqual(caps, [lab.COLLECT_MAX_BYTES + 1] * 2)
        run_dir = self.paths.logs / "20261206-0000abcd"
        self.assertEqual((run_dir / "var_log_one").read_bytes(), exact)
        self.assertFalse((run_dir / "var_log_over").exists())
        self.assertIn("over 1048576 bytes; not copied", out)

    def test_collect_killed_at_the_ceiling_is_not_copied(self):
        self.scenario_file('collect = ["/var/log/x"]')
        handle = self.start()
        (handle.vm_dir / "console.log").write_bytes(b"boot ok\n")
        real = self.run

        def killed(argv, timeout=None, input=None, env=None, max_bytes=None):
            if argv[-1].startswith("sudo -n head -c "):
                return lab.RunResult(argv, -9, b"x" * max_bytes, b"", stdout_truncated=True,
                                     killed=lab.OUTPUT_CAP_REASON)
            return real(argv, timeout, input, env)
        with mock.patch.object(lab, "RUN", killed):
            code, out, err = self.main("collect", "vm1", "--run", "20261206-0000abcd")
        self.assertEqual(code, 0, err)
        self.assertFalse((self.paths.logs / "20261206-0000abcd" / "var_log_x").exists())
        self.assertIn("not copied", out)

    def test_run_checked_reads_up_to_one_mib_and_refuses_a_cut_output(self):
        seen = []

        def make(result):
            def stub(argv, timeout=None, input=None, env=None, max_bytes=None):
                seen.append(max_bytes)
                return result
            return stub
        ok = subprocess.CompletedProcess(["qemu-img"], 0, b"{}", b"")
        with mock.patch.object(lab, "RUN", make(ok)):
            self.assertEqual(lab.run_checked(["qemu-img", "info"], 5), "{}")
        self.assertEqual(seen, [lab.TOOL_READ_MAX_BYTES])
        cut = lab.RunResult(["qemu-img"], 0, b"{", b"", stdout_truncated=True)
        killed = lab.RunResult(["qemu-img"], -9, b"{", b"", stdout_truncated=True,
                               killed=lab.OUTPUT_CAP_REASON)
        for result in (cut, killed):
            with mock.patch.object(lab, "RUN", make(result)):
                exc = self.code(lab.run_checked, ["qemu-img", "info"], 5)
            self.assertEqual(exc.code, 1)
            self.assertIn("output over 1048576 bytes", exc.message)

    def test_collect_needs_a_scenario_in_meta(self):
        handle = lab.start_vm(self.root, "vm1", "alma9-genericcloud", "alma9", "steps", True)
        self.assertEqual(self.main("collect", handle.vm_id)[0], 2)

    # UEFI fallback (LB1b-8)
    FW = lab.UEFI_FIRMWARE_CANDIDATES[0]
    TARGET = {"name": "alma9", "image": "alma9-genericcloud"}

    def bios_fails(self, qemu_exits=False):
        """`ssh ... true` fails while the VM boots BIOS (no -bios); with
        `qemu_exits` the BIOS QEMU ends at the first poll after it."""
        def ready():
            if "-bios" in self.spawned[-1]:
                return 0
            if qemu_exits:
                self.current().code = 1
            return 255
        self.run.ready = ready

    def firmware_found(self, path=FW):
        patch = mock.patch.object(lab, "FIND_UEFI_FIRMWARE", lambda: path)
        patch.start()
        self.addCleanup(patch.stop)

    def ready_vm(self, vm="vm1"):
        return lab.start_ready_vm(self.root, vm, self.TARGET, "steps", True, scenario=self.SCEN)

    def track_destroy(self):
        real_destroy = lab.destroy_vm

        def destroy(vm, root=None):
            self.events.append(("destroy", vm))
            return real_destroy(vm, root)
        patch = mock.patch.object(lab, "destroy_vm", destroy)
        patch.start()
        self.addCleanup(patch.stop)

    def test_bios_boot_success_never_touches_firmware(self):
        with mock.patch.object(lab, "FIND_UEFI_FIRMWARE",
                               side_effect=AssertionError("firmware lookup")):
            handle = self.ready_vm()
        self.assertIsNone(handle.firmware)
        self.assertEqual(len(self.spawned), 1)
        self.assertNotIn("-bios", self.spawned[0])
        self.assertFalse(self.paths.uefi.exists())

    def test_bios_failure_then_uefi_retry(self):
        self.bios_fails()
        self.firmware_found()
        self.track_destroy()
        handle = self.ready_vm()
        self.assertEqual((handle.vm_id, handle.firmware), ("vm1-uefi", self.FW))
        kinds = self.kinds()
        first = kinds.index("spawn restrict")
        self.assertEqual(kinds[:first], ["ssh-keygen", "xorriso", "qemu-img create"])
        self.assertEqual(kinds[first + 1:first + 62], ["ready"] * 61)  # 180 s by the stub clock
        self.assertEqual(kinds[first + 62:], [
            "poweroff", "destroy vm1", "ssh-keygen", "xorriso", "qemu-img create",
            "spawn restrict", "ready", "cloud-init"])
        self.assertFalse((self.paths.vms / "vm1").exists())
        self.assertEqual(self.signals, [])
        self.assertNotIn("-bios", self.spawned[0])
        golden = lab.qemu_argv(handle.vm_dir, handle.port, True, lab.load_guard(self.paths),
                               self.FW)
        self.assertEqual(self.spawned[1], golden)
        self.assertEqual(self.paths.uefi.read_text(), "alma9-genericcloud\n")
        # The phase-2 reboot keeps the firmware.
        lab.enter_steps_phase(handle)
        self.assertEqual(self.spawned[-1][self.spawned[-1].index("-bios") + 1], self.FW)
        # A later boot of the same image goes to UEFI directly; no second line.
        lab.stop_vm(handle)
        lab._drop_owner_pid(handle.vm_dir)
        lab.destroy_vm(handle.vm_id, self.root)
        self.spawned.clear()
        again = self.ready_vm("vm2")
        self.assertEqual((again.vm_id, again.firmware), ("vm2", self.FW))
        self.assertEqual(len(self.spawned), 1)
        self.assertIn("-bios", self.spawned[0])
        self.assertEqual(self.paths.uefi.read_text(), "alma9-genericcloud\n")

    def test_qemu_exit_then_uefi_retry(self):
        self.bios_fails(qemu_exits=True)
        self.firmware_found()
        handle = self.ready_vm()
        self.assertEqual(handle.vm_id, "vm1-uefi")
        self.assertEqual(self.kinds().count("poweroff"), 0)   # QEMU was gone: no ssh
        self.assertEqual(self.paths.uefi.read_text(), "alma9-genericcloud\n")

    def test_listed_image_is_appended_only_once(self):
        self.paths.uefi.write_text("# images\nalma9-genericcloud\n")
        self.firmware_found()
        handle = self.ready_vm()
        self.assertEqual(handle.firmware, self.FW)
        self.assertEqual(self.paths.uefi.read_text(), "# images\nalma9-genericcloud\n")

    def test_listed_image_without_firmware_is_environment(self):
        self.paths.uefi.write_text("alma9-genericcloud\n")
        self.firmware_found(None)
        exc = self.code(self.ready_vm)
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", lab.UEFI_NO_FIRMWARE))
        self.assertEqual(self.spawned, [])

    def test_bios_failure_without_firmware_file(self):
        self.bios_fails()
        self.firmware_found(None)
        exc = self.code(self.ready_vm)
        self.assertEqual((exc.code, exc.cls), (1, "environment"))
        self.assertEqual(exc.reason, "no UEFI firmware file found; the human decides")
        self.assertIn("no UEFI firmware file found; the human decides", exc.message)
        self.assertEqual(len(self.spawned), 1)
        self.assertFalse((self.paths.vms / "vm1").exists())
        self.assertFalse(self.paths.uefi.exists())

    def test_second_boot_failure(self):
        self.run.ready = lambda: 255
        self.firmware_found()
        exc = self.code(self.ready_vm)
        self.assertEqual((exc.cls, exc.reason), ("environment", "boot failed with BIOS and UEFI"))
        self.assertEqual(exc.vm_id, "vm1-uefi")
        self.assertEqual(len(self.spawned), 2)
        self.assertNotIn("-bios", self.spawned[0])
        self.assertIn("-bios", self.spawned[1])
        self.assertTrue(all(p.code is not None for p in self.processes))
        self.assertFalse(self.paths.uefi.exists())
        self.assertFalse((self.paths.vms / "vm1").exists())

    def test_cloud_init_failure_is_never_retried(self):
        self.run.cloud_init = lambda: 1
        with mock.patch.object(lab, "FIND_UEFI_FIRMWARE",
                               side_effect=AssertionError("firmware lookup")):
            exc = self.code(self.ready_vm)
        self.assertIn("cloud-init wait: exit 1", exc.message)
        self.assertEqual(len(self.spawned), 1)
        self.assertTrue(all(p.code is not None for p in self.processes))
        self.assertTrue((self.paths.vms / "vm1").is_dir())     # the caller cleans up
        self.assertFalse(self.paths.uefi.exists())

    def test_up_with_the_uefi_fallback(self):
        self.scenario_file()
        self.bios_fails()
        self.firmware_found()
        code, out, err = self.main("up", str(self.root / self.SCEN))
        self.assertEqual(code, 0, err)
        (vm,) = os.listdir(self.paths.vms)
        self.assertRegex(vm, r"^up-[0-9a-f]{8}-uefi$")
        self.assertTrue(out.startswith(f"vm {vm} port "))
        self.assertTrue(all("-bios" in argv for argv in self.spawned[1:]))


class HelpTest(unittest.TestCase):
    def test_help_of_the_new_verbs(self):
        for verb in ("base", "snapshot", "revert", "destroy", "list", "up", "collect"):
            with self.subTest(verb=verb):
                out = io.StringIO()
                with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as ctx:
                    lab.main([verb, "--help"])
                self.assertEqual(ctx.exception.code, 0)
                self.assertIn("usage:", out.getvalue())


CT_TOKEN = "0123abcd"
DEB_PACKAGE_ROW = ("package | procps | debian | - | distro | none:distro repository | "
                   "20 | no | {approved}")
FORBIDDEN_FLAGS = ("--privileged", "--cap-add", "--device", "--net=host", "--network=host",
                   "--pid", "--ipc", "--userns=host", "-i", "-t", "--interactive", "--tty",
                   "-it", "--net")


class ContainerStub:
    """RUN stub for the container runner: records argv, timeout and input;
    while a `podman run` with -v is answered it reads the mounted script file
    (content, file mode, dir mode). Answers from `results`: a tuple (code,
    stdout, stderr) or an exception to raise. The clock advances `tick` s."""

    def __init__(self, clock, results, tick=2):
        self.clock, self.results, self.tick = clock, list(results), tick
        self.calls, self.scripts = [], []

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        self.calls.append({"argv": list(argv), "timeout": timeout, "input": input})
        if argv[:2] == ["podman", "run"] and "-v" in argv:
            host = Path(argv[argv.index("-v") + 1].split(":")[0])
            self.scripts.append((host.read_bytes(), stat.S_IMODE(host.stat().st_mode),
                                 stat.S_IMODE(host.parent.stat().st_mode)))
        self.clock[0] += datetime.timedelta(seconds=self.tick)
        result = self.results.pop(0)
        if isinstance(result, BaseException):
            raise result
        if isinstance(result, lab.RunResult):
            return result
        code, out, err = result
        return subprocess.CompletedProcess(argv, code, out, err)

    def argvs(self):
        return [c["argv"] for c in self.calls]


class ContainerCase(LabFilesCase):
    """LB1-4b1: the container runner with stubs only: no process, no socket."""

    COMMAND = "rpm -qf /bin/sh; echo password=hunter2"
    IMAGE = OCI_REF
    PREP = f"lab-prep-{CT_TOKEN}"
    PREP_REF = f"localhost/lab-prep-{CT_TOKEN}:1"

    def setUp(self):
        super().setUp()
        self.clock = [T0]
        self.stub = None
        patches = [mock.patch.object(lab, "NOW", lambda: self.clock[0]),
                   mock.patch.object(lab, "TOKEN", lambda: CT_TOKEN),
                   mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen")),
                   mock.patch.object(socket, "socket", side_effect=AssertionError("socket")),
                   mock.patch.object(socket, "create_connection",
                                     side_effect=AssertionError("create_connection"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def tearDown(self):
        if self.stub is not None:
            for call in self.stub.calls:
                argv = call["argv"]
                self.assertEqual(argv[0], "podman")
                self.assertIsNone(call["input"])
                self.assertNotIn(self.COMMAND, " ".join(argv))
                # The random temp root may spell "rpm" by chance: look only at the
                # part of each argument that is not under it.
                rest = [a.replace(str(self.root), "") for a in argv]
                self.assertFalse(any("rpm" in a or "hunter2" in a for a in rest), argv)
        super().tearDown()

    def script_path(self):
        return self.paths.vms / f"ct-{CT_TOKEN}" / "step.sh"

    def golden_step(self, image=None):
        return ["podman", "run", "--rm", "--network=none", "--read-only", "--cap-drop=all",
                "--security-opt=no-new-privileges", "--pids-limit=256",
                "--tmpfs", "/tmp:rw,size=64m", "--name", f"lab-ct-{CT_TOKEN}",
                "-v", f"{self.script_path()}:/lab-step.sh:ro,Z",
                image or self.IMAGE, "bash", "/lab-step.sh"]

    def step(self, results, timeout=None, phase="command", index=0, image=None):
        self.stub = ContainerStub(self.clock, results)
        with mock.patch.object(lab, "RUN", self.stub):
            return lab.run_container_step(image or self.IMAGE, self.COMMAND, timeout,
                                          phase, index, self.root)

    def ct_dirs(self):
        vms = self.paths.vms
        return sorted(p.name for p in vms.iterdir()) if vms.exists() else []


class ContainerRootNameTest(ContainerCase):
    """F-1: a temp root whose random name holds "rpm" must not trip the tearDown
    check that the command text stays out of the podman argv."""

    def setUp(self):
        real = tempfile.TemporaryDirectory
        patch = mock.patch.object(
            tempfile, "TemporaryDirectory",
            lambda prefix=None: real(prefix=prefix, suffix="rpm-hunter2"))
        patch.start()
        self.addCleanup(patch.stop)
        super().setUp()

    def test_root_name_with_rpm_is_not_a_leak(self):
        self.assertTrue(self.root.name.endswith("rpm-hunter2"))
        outcome = self.step([(0, b"bash-5.2\n", b"")], timeout=5)
        self.assertEqual(self.stub.argvs(), [self.golden_step()])
        self.assertIn("rpm-hunter2", self.stub.argvs()[0][-4])
        self.assertEqual(outcome.step["exit_code"], 0)


class ContainerStepTest(ContainerCase):
    def test_golden_step_argv_and_isolation(self):
        outcome = self.step([(0, b"bash-5.2\n", b"")], timeout=5)
        self.assertEqual(self.stub.argvs(), [self.golden_step()])
        argv = self.stub.calls[0]["argv"]
        self.assertEqual(self.stub.calls[0]["timeout"], 5)
        for flag in ("--rm", "--network=none", "--read-only", "--cap-drop=all"):
            self.assertIn(flag, argv)
        for arg in argv:
            for bad in FORBIDDEN_FLAGS:
                self.assertFalse(arg == bad or arg.startswith(bad + "="), arg)
        self.assertEqual(argv.count("-v"), 1)
        self.assertFalse(any(a.startswith(("--volume", "--mount")) for a in argv))
        self.assertEqual((outcome.cls, outcome.reason), (None, ""))
        self.assertEqual(outcome.step["exit_code"], 0)
        self.assertEqual(outcome.step["stdout_sha256"], lab.sha256_hex(b"bash-5.2\n"))
        self.assertEqual(set(outcome.step), set(lab.STEP_KEYS))
        self.assertEqual(outcome.step["duration_s"], 2)

    # LB1b-9
    def capped(self):
        return lab.RunResult(["podman"], -9, b"x" * lab.STEP_READ_MAX_BYTES, b"warn",
                             stdout_truncated=True, killed=lab.OUTPUT_CAP_REASON,
                             read_bytes=64 * 2 ** 20 + 1)

    def test_output_cap_is_environment_and_kills_the_container(self):
        outcome = self.step([self.capped(), (0, b"", b""), (0, b"", b"")], timeout=5)
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "output cap"))
        self.assertIsNone(outcome.step["exit_code"])
        self.assertTrue(outcome.step["truncated"])
        self.assertEqual(outcome.step["stdout_bytes"], lab.STEP_READ_MAX_BYTES)
        self.assertEqual(outcome.stdout, b"")
        name = f"lab-ct-{CT_TOKEN}"
        self.assertEqual(self.stub.argvs()[1:],
                         [lab.podman_argv("kill", name=name),
                          lab.podman_argv("rm", name=name, force=True)])
        self.assertEqual(self.ct_dirs(), [])

    def test_timeout_is_still_step_timeout(self):
        outcome = self.step([subprocess.TimeoutExpired("podman", 1), (0, b"", b""),
                             (0, b"", b"")])
        self.assertEqual(outcome.reason, "step timeout")

    def test_reader_truncation_marks_a_passing_step_truncated(self):
        big = lab.RunResult(["podman"], 0, b"y" * lab.STEP_READ_MAX_BYTES, b"",
                            stdout_truncated=True, read_bytes=10 ** 6)
        outcome = self.step([big])
        self.assertEqual((outcome.cls, outcome.step["exit_code"]), (None, 0))
        self.assertTrue(outcome.step["truncated"])

    def test_free_disk_under_the_floor_after_a_step_is_a_budget_stop(self):
        with mock.patch.object(lab, "FREE_BYTES", lambda path: 19 * lab.GIB):
            with self.assertRaises(lab.BudgetStop) as ctx:
                self.step([(0, b"ok", b"")])
        self.assertTrue(ctx.exception.message.startswith("budget: free disk"))
        self.assertEqual(self.ct_dirs(), [])            # the script dir is gone first

    def test_command_only_in_script_file(self):
        self.step([(0, b"", b"")])
        self.assertEqual(self.stub.scripts,
                         [(lab.script_text(self.COMMAND).encode(), 0o400, 0o700)])
        self.assertEqual(self.ct_dirs(), [])

    def test_script_dir_removed_after_failures(self):
        cases = [[(3, b"", b"")], [(125, b"", b"Error")], [OSError(2, "no podman")],
                 [subprocess.TimeoutExpired("podman", 1), (0, b"", b""), (0, b"", b"")]]
        for results in cases:
            with self.subTest(results=results):
                self.step(results)
                self.assertEqual(self.ct_dirs(), [])
        self.stub = ContainerStub(self.clock, [RuntimeError("boom")])
        with mock.patch.object(lab, "RUN", self.stub), self.assertRaises(RuntimeError):
            lab.run_container_step(self.IMAGE, self.COMMAND, None, "command", 0, self.root)
        self.assertEqual(self.ct_dirs(), [])

    def test_existing_ct_dir_is_refused(self):
        self.paths.vms.mkdir(parents=True)
        (self.paths.vms / f"ct-{CT_TOKEN}").mkdir()
        exc = self.code(self.step, [])
        self.assertEqual(exc.cls, "refused")
        self.assertEqual(self.stub.calls, [])

    # LB1b-10
    def test_ct_dir_is_born_owned_with_the_script_and_no_temp_dir_is_left(self):
        token, path = lab._make_script_dir(self.root, b"echo hi\n")
        folder = self.paths.vms / f"ct-{token}"
        self.assertEqual(path, folder / "step.sh")
        self.assertEqual(sorted(os.listdir(self.paths.vms)), [f"ct-{token}"])
        self.assertEqual(sorted(os.listdir(folder)), ["owner.pid", "step.sh"])
        self.assertEqual((folder / "owner.pid").read_text(), f"{os.getpid()}\n")
        self.assertEqual((stat.S_IMODE(folder.stat().st_mode),
                          stat.S_IMODE(path.stat().st_mode)), (0o700, 0o400))

    def test_a_second_process_cannot_remove_a_ct_dir_at_any_point(self):
        points = []
        with mock.patch.object(lab, "PID_ALIVE", lambda pid: pid == os.getpid()), \
                self.second_process(points):
            token, path = lab._make_script_dir(self.root, b"echo hi\n")
        self.assertGreater(len(points), 8)
        for when, name, lines in points:
            self.assertFalse([l for l in lines if "ct-" in l or ".new-" in l],
                             (when, name, lines))
        self.assertEqual(path.read_bytes(), b"echo hi\n")
        self.assertEqual(os.listdir(self.paths.vms), [f"ct-{token}"])

    def test_ct_dir_failure_before_the_rename_leaves_nothing(self):
        with mock.patch.object(lab, "_write_all", side_effect=OSError(28, "No space")):
            with self.assertRaises(OSError):
                lab._make_script_dir(self.root, b"x")
        self.assertEqual(self.ct_dirs(), [])

    def test_ct_dir_name_taken_meanwhile_is_refused(self):
        real_rename = os.rename

        def rename(src, dst, **kwargs):
            taken = self.paths.vms / dst
            taken.mkdir()
            (taken / "owner.pid").write_text("31337\n")
            return real_rename(src, dst, **kwargs)

        with mock.patch.object(os, "rename", rename):
            exc = self.code(lab._make_script_dir, self.root, b"x")
        self.assertEqual(exc.cls, "refused")
        self.assertEqual(self.ct_dirs(), [f"ct-{CT_TOKEN}"])
        self.assertEqual(os.listdir(self.paths.vms / f"ct-{CT_TOKEN}"), ["owner.pid"])

    def test_interrupted_before_a_container_step_starts_nothing(self):
        lab.request_interrupt(signal.SIGTERM)
        with self.assertRaises(lab.Interrupted):
            self.step([])
        self.assertEqual(self.stub.calls, [])
        self.assertEqual(self.ct_dirs(), [])

    def test_interrupted_during_a_container_step_kills_the_container(self):
        name = f"lab-ct-{CT_TOKEN}"
        with self.assertRaises(lab.Interrupted):
            self.step([lab.Interrupted("SIGTERM"), (0, b"", b""), (0, b"", b"")])
        self.assertEqual(self.stub.argvs(), [self.golden_step(), ["podman", "kill", name],
                                             ["podman", "rm", "-f", name]])
        self.assertEqual(self.ct_dirs(), [])

    def test_podman_codes_are_environment(self):
        cases = {(125, b"Error: unknown flag"): "podman failed",
                 (126, b"Error: crun: open executable: Permission denied: OCI runtime "
                       b"permission denied error"): "command not runnable",
                 (127, b'exec: "bash": executable file not found in $PATH'): "no bash in image",
                 (127, b"Error: crun: executable file `bash` not found in $PATH: No such "
                       b"file or directory: OCI runtime attempted to invoke a command that "
                       b"was not found"): "no bash in image",
                 (127, b"Error: runc: exec: /lab-step.sh: no such file or directory"):
                     "command not runnable",
                 (126, b"Error: crun: no such file or directory: OCI runtime error"):
                     "command not runnable"}
        for (code, err), reason in cases.items():
            with self.subTest(code=code, reason=reason):
                outcome = self.step([(code, b"", err)])
                self.assertEqual((outcome.cls, outcome.reason), ("environment", reason))
                self.assertEqual(outcome.step["exit_code"], code)
        outcome = self.step([OSError(2, "No such file")])
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "podman failed"))

    def test_script_exit_passes_through(self):
        outcome = self.step([(3, b"out\n", b"not owned\n")])
        self.assertEqual((outcome.cls, outcome.step["exit_code"]), (None, 3))
        self.assertEqual(outcome.stderr, b"not owned\n")

    def test_script_exit_127_and_126_pass_through(self):
        # bash's own 127 (command not found) and 126 are the script's result.
        for code, err in ((127, b"bash: foo: command not found\n"),
                          (127, b"/lab-step.sh: line 2: rpm: command not found\n"),
                          (126, b"/lab-step.sh: line 2: ./x: Permission denied\n"),
                          (127, b"cat: /nope: No such file or directory\n")):
            with self.subTest(code=code, err=err):
                outcome = self.step([(code, b"", err)])
                self.assertEqual((outcome.cls, outcome.reason), (None, ""))
                self.assertEqual(outcome.step["exit_code"], code)
                self.assertEqual(outcome.stderr, err)

    def test_runtime_start_failed_rule(self):
        yes = (b"executable file not found", b"No such file or directory: OCI runtime x",
               b"exec: foo: no such file or directory", b"permission denied: OCI runtime")
        no = (b"", b"bash: foo: command not found", b"No such file or directory",
              b"Permission denied", b"exec: permission denied")
        for text in yes:
            self.assertTrue(lab.runtime_start_failed(text), text)
        for text in no:
            self.assertFalse(lab.runtime_start_failed(text), text)

    def test_ct_dir_holds_the_owner_pid_while_the_step_runs(self):
        seen = []

        def run(argv, timeout=None, input=None, env=None, max_bytes=None):
            seen.append(sorted(os.listdir(self.paths.vms / f"ct-{CT_TOKEN}")))
            seen.append((self.paths.vms / f"ct-{CT_TOKEN}" / "owner.pid").read_text())
            return subprocess.CompletedProcess(argv, 0, b"", b"")

        with mock.patch.object(lab, "RUN", run):
            lab.run_container_step(self.IMAGE, self.COMMAND, None, "command", 0, self.root)
        self.assertEqual(seen, [["owner.pid", "step.sh"], f"{os.getpid()}\n"])
        self.assertEqual(self.ct_dirs(), [])

    def test_timeout_kills_and_removes(self):
        exc = subprocess.TimeoutExpired("podman", 7, output=b"partial\n")
        outcome = self.step([exc, (0, b"", b""), (0, b"", b"")], timeout=7)
        name = f"lab-ct-{CT_TOKEN}"
        self.assertEqual(self.stub.argvs(), [self.golden_step(), ["podman", "kill", name],
                                             ["podman", "rm", "-f", name]])
        self.assertTrue(all(c["timeout"] for c in self.stub.calls))
        self.assertEqual((outcome.cls, outcome.reason), ("environment", "step timeout"))
        self.assertIsNone(outcome.step["exit_code"])
        self.assertEqual(outcome.step["stdout_sha256"], lab.sha256_hex(b"partial\n"))
        outcome = self.step([exc, OSError(2, "x"), subprocess.TimeoutExpired("podman", 60)])
        self.assertEqual(outcome.reason, "step timeout")
        self.assertEqual(len(self.stub.calls), 3)

    def test_timeout_is_clamped(self):
        self.step([(0, b"", b"")], timeout=9999)
        self.assertEqual(self.stub.calls[0]["timeout"], 600)
        self.step([(0, b"", b"")])
        self.assertEqual(self.stub.calls[0]["timeout"], 60)

    def test_output_over_64_kib_is_cut(self):
        big = b"a" * (64 * 1024) + b"TAIL" * 100
        outcome = self.step([(0, big, b"e" * (70 * 1024))])
        self.assertTrue(outcome.step["truncated"])
        self.assertEqual(outcome.step["stdout_bytes"], 64 * 1024)
        self.assertEqual(outcome.step["stdout_sha256"], lab.sha256_hex(b"a" * (64 * 1024)))
        self.assertEqual(len(outcome.stderr), 64 * 1024)

    def test_bad_input_refused_before_any_call(self):
        for image in ("Docker.io/library/debian:13", "-v/x:13", "debian", "docker.io/a:b c",
                      "oci://docker.io/library/debian:13", None):
            with self.subTest(image=image):
                exc = self.code(lab.run_container_step, image, self.COMMAND, None,
                                "command", 0, self.root)
                self.assertEqual(exc.code, 2)
        exc = self.code(lab.run_container_step, self.IMAGE, self.COMMAND, None, "other", 0,
                        self.root)
        self.assertEqual(exc.code, 2)
        self.assertEqual(self.ct_dirs(), [])


class PodmanArgvTest(ContainerCase):
    def test_names_and_refs_are_checked(self):
        script = self.root / "dev/cache/lab/vms" / f"ct-{CT_TOKEN}" / "step.sh"
        bad = [
            ("step", dict(name="lab-ct-0123ABCD", image=self.IMAGE, script=script)),
            ("step", dict(name="lab-prep-0123abcd", image=self.IMAGE, script=script)),
            ("step", dict(name="lab-ct-0123abcd\n", image=self.IMAGE, script=script)),
            ("step", dict(name="lab-ct-0123abcd", image=self.IMAGE,
                          script=self.root / "step.sh")),
            ("step", dict(name="lab-ct-0123abcd", image=self.IMAGE,
                          script=self.root / "dev/cache/lab/vms/ct-0123abcd/other.sh")),
            ("step", dict(name="lab-ct-0123abcd", image=self.IMAGE,
                          script="dev/cache/lab/vms/ct-0123abcd/step.sh")),
            ("step", dict(name="lab-ct-0123abcd", image="bad ref", script=script)),
            ("prep", dict(name=self.PREP, image=self.IMAGE, family="debian",
                          packages=["procps;rm"])),
            ("prep", dict(name=self.PREP, image=self.IMAGE, family="debian", packages=[])),
            ("prep", dict(name=self.PREP, image=self.IMAGE, family="arch", packages=["x"])),
            ("prep", dict(name="lab-ct-0123abcd", image=self.IMAGE, family="debian",
                          packages=["procps"])),
            ("rmi", dict(image=self.IMAGE)),
            ("rmi", dict(image="localhost/lab-prep-0123abcd:2")),
            ("rm", dict(name="other")),
            ("rm", dict(name=self.PREP, force="yes")),
            ("kill", dict(name="--all")),
            ("commit", dict(name="lab-ct-0123abcd")),
            ("exists", dict(image="--help")),
            ("run", dict()),
        ]
        for kind, kwargs in bad:
            with self.subTest(kind=kind, kwargs=kwargs):
                exc = self.code(lab.podman_argv, kind, root=self.root, **kwargs)
                self.assertEqual(exc.code, 2)

    def test_golden_control_argv(self):
        self.assertEqual(lab.podman_argv("prep", name=self.PREP, image=self.IMAGE,
                                         family="debian", packages=["procps"]),
                         ["podman", "run", "--name", self.PREP, self.IMAGE, "bash", "-c",
                          lab.install_script("debian", ["procps"])])
        self.assertEqual(lab.podman_argv("commit", name=self.PREP),
                         ["podman", "commit", self.PREP, self.PREP_REF])
        self.assertEqual(lab.podman_argv("rm", name=self.PREP), ["podman", "rm", self.PREP])
        self.assertEqual(lab.podman_argv("rm", name=self.PREP, force=True),
                         ["podman", "rm", "-f", self.PREP])
        self.assertEqual(lab.podman_argv("rmi", image=self.PREP_REF),
                         ["podman", "rmi", self.PREP_REF])
        self.assertEqual(lab.podman_argv("kill", name=f"lab-ct-{CT_TOKEN}"),
                         ["podman", "kill", f"lab-ct-{CT_TOKEN}"])
        self.assertEqual(lab.podman_argv("exists", image=self.IMAGE),
                         ["podman", "image", "exists", self.IMAGE])
        self.assertEqual(lab.podman_argv("pull", image=self.IMAGE),
                         ["podman", "pull", self.IMAGE])
        self.assertEqual(lab.podman_argv("inspect", image=self.IMAGE),
                         ["podman", "image", "inspect", "--format", "{{.Digest}}", self.IMAGE])


class ContainerPrepTest(ContainerCase):
    def setUp(self):
        super().setUp()
        self.scen = self.scenario()
        self.write_approvals("# human answers")

    def prepare(self, results, packages=("procps",), image=None):
        self.stub = ContainerStub(self.clock, results)
        with mock.patch.object(lab, "RUN", self.stub):
            return lab.prepare_container_image("debian", image or self.IMAGE, list(packages),
                                               self.scen, root=self.root)

    def requests(self):
        if not self.paths.requests.exists():
            return []
        return self.paths.requests.read_text().splitlines()

    def test_prep_sequence_then_step_then_rmi(self):
        self.write_sources(OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        ok = (0, b"", b"")
        ref, cleanup = self.prepare([ok, (0, b"installed\n", b""), ok, ok])
        self.assertEqual(ref, self.PREP_REF)
        prep_calls = self.stub.calls
        outcome = self.step([ok], image=ref)
        self.assertEqual(outcome.cls, None)
        step_calls = self.stub.calls
        self.stub = ContainerStub(self.clock, [ok])
        with mock.patch.object(lab, "RUN", self.stub):
            self.assertTrue(cleanup())
        argvs = [c["argv"] for c in prep_calls + step_calls + self.stub.calls]
        self.assertEqual(argvs, [
            ["podman", "image", "exists", self.IMAGE],
            ["podman", "run", "--name", self.PREP, self.IMAGE, "bash", "-c",
             lab.install_script("debian", ["procps"])],
            ["podman", "commit", self.PREP, self.PREP_REF],
            ["podman", "rm", self.PREP],
            self.golden_step(self.PREP_REF),
            ["podman", "rmi", self.PREP_REF]])
        self.assertEqual(prep_calls[1]["timeout"], 600)
        self.assertTrue(all(c["timeout"] for c in prep_calls + step_calls))
        self.assertEqual(self.requests(), [])

    def test_no_packages_checks_image_only(self):
        self.write_sources(OCI_ROW)
        ref, cleanup = self.prepare([(0, b"", b"")], packages=())
        self.assertEqual(ref, self.IMAGE)
        self.assertEqual(self.stub.argvs(), [["podman", "image", "exists", self.IMAGE]])
        self.assertTrue(cleanup())

    def test_unapproved_package_exit_4_no_podman(self):
        for rows in ([OCI_ROW, DEB_PACKAGE_ROW.format(approved="no")], [OCI_ROW]):
            with self.subTest(rows=rows):
                self.write_sources(*rows)
                if self.paths.requests.exists():
                    self.paths.requests.unlink()
                exc = self.code(self.prepare, [])
                self.assertEqual(exc.code, 4)
                self.assertIsInstance(exc, lab.ApprovalStop)
                self.assertEqual(self.stub.calls, [])
                lines = self.requests()
                self.assertEqual(len(lines), 1)
                self.assertTrue(lines[0].startswith("request  package:debian:procps  "))

    def test_missing_image_exit_4_never_pulls(self):
        self.write_sources(OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        exc = self.code(self.prepare, [(1, b"", b"")])
        self.assertEqual(exc.code, 4)
        self.assertIsInstance(exc, lab.ImageMissingStop)
        self.assertIn("run tools/lab fetch deb13-oci", exc.message)
        self.assertEqual(self.stub.argvs(), [["podman", "image", "exists", self.IMAGE]])
        self.assertEqual(self.requests(), [
            f"request  image:deb13-oci  2026-12-06  scenarios/packages/test-card.toml  "
            f"oci://{OCI_REF}"])
        exc = self.code(self.prepare, [(125, b"", b"storage")])
        self.assertEqual((exc.code, exc.cls, exc.reason), (1, "environment", "podman failed"))

    def test_image_ref_must_be_an_approved_row(self):
        self.write_sources(OCI_ROW.replace("| yes", "| no"),
                           DEB_PACKAGE_ROW.format(approved="yes"))
        exc = self.code(self.prepare, [])
        self.assertEqual(exc.code, 4)
        self.assertEqual(len(self.requests()), 1)
        exc = self.code(self.prepare, [], image="docker.io/library/other:1")
        self.assertEqual(exc.code, 2)
        self.assertEqual(self.stub.calls, [])

    def test_bad_package_name_refused(self):
        self.write_sources(OCI_ROW)
        exc = self.code(self.prepare, [], packages=("procps;rm",))
        self.assertEqual(exc.code, 2)
        self.assertEqual(self.stub.calls, [])
        self.assertEqual(self.requests(), [])

    def test_install_failure_is_scenario_bug(self):
        self.write_sources(OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        out = b"E: Unable to locate package procps\n" + b"x" * 400
        exc = self.code(self.prepare, [(0, b"", b""), (100, out, b""), (0, b"", b"")])
        self.assertEqual((exc.code, exc.cls), (1, "scenario bug"))
        self.assertTrue(exc.reason.startswith("E: Unable to locate package procps"))
        self.assertLessEqual(len(exc.reason), 200)
        self.assertEqual(self.stub.argvs()[-1], ["podman", "rm", "-f", self.PREP])

    def test_install_podman_failure_and_timeout_are_environment(self):
        self.write_sources(OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        exc = self.code(self.prepare, [(0, b"", b""), (125, b"", b"Error"), (0, b"", b"")])
        self.assertEqual((exc.cls, exc.reason), ("environment", "podman failed"))
        exc = self.code(self.prepare, [(0, b"", b""), subprocess.TimeoutExpired("podman", 600),
                                       (0, b"", b""), (0, b"", b"")])
        self.assertEqual((exc.cls, exc.reason), ("environment", "step timeout"))
        self.assertEqual(self.stub.argvs()[2:], [["podman", "kill", self.PREP],
                                                 ["podman", "rm", "-f", self.PREP]])

    def test_commit_failure_removes_container(self):
        self.write_sources(OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        ok = (0, b"", b"")
        exc = self.code(self.prepare, [ok, ok, (125, b"", b"Error"), ok])
        self.assertEqual((exc.cls, exc.reason), ("environment", "podman failed"))
        self.assertEqual(self.stub.argvs()[-1], ["podman", "rm", "-f", self.PREP])


# --- LB1-5a: run_scenario

RUN_SCENARIO = """schema = 1
card = "test-card"
[[target]]
name = "{name}"
family = "{family}"
release = "{release}"
image = "{image}"
{target_extra}
{steps}
"""
SESSION = "20261206-5e55a0aa"
CORE_CHECK = '[[{table}.check]]\nform = "regex"\npattern = "^\\\\|"\n'

# A card declaring `tool: readelf`: one readelf row (`man`) and one helper row
# (`unverified`), so the per-subject `verified` (`man`) differs from the lowest
# tag over all rows (`unverified`).
TOOL_CARD = """---
id: test-card
title: Test card
topic: packages
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, cat]
tool: readelf
artifacts: [live]
symptoms: [x]
verified: man
risk: read-only
updated: 2026-12-01
---

# Test card

## Summary
Test.

## Details
- if x -> y.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -h <FILE>` | man |
| rhel9 | `cat /proc/<PID>/maps` | unverified |

## Pitfalls
- none.

## Related
- other-card: x
"""


def step_toml(family="all", command="rpm  -qf /bin/sh", kind="vm", changes="false",
              kernel="false", extra="", checks=REGEX_CHECK, table="row", target="alma9"):
    head = f'[[{table}]]\n'
    if table == "claim":
        head += f'statement = "{family}"\n'
    else:
        head += f'family = "{family}"\n'
    return (head + f'command = "{command}"\ntargets = ["{target}"]\nkind = "{kind}"\n'
            f"changes_state = {changes}\nkernel_dependent = {kernel}\n{extra}\n"
            + checks.replace("[[row.check]]", f"[[{table}.check]]") + "\n")


class ScenarioRunStub(LifeRun):
    """LifeRun plus the step calls: the upload records the script (stdin);
    the run answers from `answers` [(needle in the script, (code, stdout,
    stderr), seconds the clock moves)] in order, else (0, b"", b"")."""

    PROBE = lab.script_text(lab.PROBE_VM_SCRIPT).encode()
    PROBE_OUT = b"5.14.0-427.13.1.el9_4.x86_64\nalmalinux\n9.4\n"
    QEMU_OUT = b"QEMU emulator version 9.2.0 (test build)\n"

    def __init__(self, test):
        super().__init__(test)
        self.answers, self.script, self.scripts = [], b"", []
        # The guest probe (LB1b-6): events "probe upload" / "probe run", its
        # answer `probe` (code, stdout, stderr) or an exception; never in `scripts`.
        self.probe, self.probes = (0, self.PROBE_OUT, b""), 0
        self.qemu_out = self.QEMU_OUT

    def __call__(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        if list(argv) == ["qemu-system-x86_64", "--version"]:
            self.calls.append({"argv": list(argv), "timeout": timeout, "env": env})
            self.events.append(("run", list(argv)))
            return subprocess.CompletedProcess(argv, 0, self.qemu_out, b"")
        if argv[0] == "ssh" and argv[-1] in (lab.REMOTE_UPLOAD, lab.REMOTE_RUN):
            self.calls.append({"argv": list(argv), "timeout": timeout, "env": env})
            upload = argv[-1] == lab.REMOTE_UPLOAD
            probe = (input if upload else self.script) == self.PROBE
            self.events.append(("ssh", ("probe " if probe else "")
                                + ("upload" if upload else "run")))
            if upload:
                self.script = input
                if not probe:
                    self.scripts.append(input.decode())
                return subprocess.CompletedProcess(argv, 0, b"", b"")
            if probe:
                self.probes += 1
                if isinstance(self.probe, BaseException):
                    raise self.probe
                return subprocess.CompletedProcess(argv, *self.probe)
            for needle, (code, out, err), seconds in self.answers:
                if needle.encode() in self.script:
                    self.test.clock[0] += datetime.timedelta(seconds=seconds)
                    return subprocess.CompletedProcess(argv, code, out, err)
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        return super().__call__(argv, timeout, input)


class RunScenarioTest(ProtCase):
    """LB1-5a: run_scenario end to end with stubs only: no process, no
    socket, no signal, no file outside the temporary root."""

    SCEN = "dev/lab/scenarios/packages/test-card.toml"
    RPM_OUT = b"bash-5.2.26-4.el9.x86_64\n"
    DEB_PROBE = b"debian\n13\n"
    CORE_OUT = b"|/usr/lib/systemd/systemd-coredump %P %u\n"

    def setUp(self):
        super().setUp()
        self.base_kind = "plain"
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="no"),
                           OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        self.events, self.spawned, self.processes = [], [], []
        self.signals, self.clock = [], [T0]
        self.run = ScenarioRunStub(self)
        self.ct = None

        def spawn(argv):
            process = LifeProcess(6000 + len(self.processes))
            self.processes.append(process)
            self.spawned.append(list(argv))
            console = Path(argv[argv.index("-serial") + 1][len("file:"):])
            with open(console, "ab") as handle:
                handle.write(b"boot ok\n")
            self.events.append(("spawn", "restrict" if ",restrict=on" in " ".join(argv)
                                else "open"))
            return process

        def sleep(seconds):
            self.clock[0] += datetime.timedelta(seconds=seconds)

        def send(pid, sig):
            self.signals.append((pid, sig))

        def cmdline(pid):
            vdirs = {os.path.realpath(self.paths.vms / n) for n in os.listdir(self.paths.vms)}
            return b"qemu-system-x86_64\0" + b"\0".join(
                f"file:{v}/console.log".encode() for v in sorted(vdirs)) + b"\0"

        patches = [mock.patch.object(lab, "RUN", self.dispatch),
                   mock.patch.object(lab, "SPAWN", spawn),
                   mock.patch.object(lab, "SIGNAL", send),
                   mock.patch.object(lab, "PROC_CMDLINE", cmdline),
                   mock.patch.object(lab, "PORT_FREE", lambda port: True),
                   mock.patch.object(lab, "PID_ALIVE", lambda pid: any(
                       p.pid == pid and p.code is None for p in self.processes)),
                   mock.patch.object(lab, "SLEEP", sleep),
                   mock.patch.object(lab, "NOW", lambda: self.clock[0]),
                   mock.patch.object(lab, "TOKEN", lambda: CT_TOKEN),
                   mock.patch.object(lab, "_QEMU_VERSION", lab._UNSET),
                   mock.patch.object(lab, "_LIVE", {})]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def current(self):
        return self.processes[-1]

    def dispatch(self, argv, timeout=None, input=None, env=None, max_bytes=None):
        if argv[0] == "podman":
            if self.ct is None:
                raise AssertionError(f"podman called: {argv}")
            return self.ct(argv, timeout, input)
        return self.run(argv, timeout, input, env)

    def tearDown(self):
        argvs = self.run.argvs() + (self.ct.argvs() if self.ct else [])
        for argv in argvs:
            self.assertIn(argv[0], ALLOWED_TOOLS + ("podman",))
        for argv in self.spawned:
            self.assertEqual(argv[0], "qemu-system-x86_64")
        self.assertEqual(self.signals, [])
        for path in self.root.rglob("*"):           # nothing outside the temp root
            self.assertTrue(str(path).startswith(str(self.root)))
        super().tearDown()

    def write(self, *steps, image="alma9-genericcloud", name="alma9", family="rhel",
              release="rhel9", target_extra=""):
        path = self.root / self.SCEN
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(RUN_SCENARIO.format(name=name, family=family, release=release,
                                            image=image, target_extra=target_extra,
                                            steps="".join(steps)), encoding="utf-8")
        return path

    def go(self, *steps, risk="read-only", kind="plain", **kwargs):
        self.card(risk=risk)
        if not (self.paths.bases / "alma9-genericcloud.qcow2").exists():
            self.base = self.protect_file("alma9-genericcloud.qcow2", kind=kind)
        path = self.write(*steps, **kwargs)
        return lab.run_scenario(path, SESSION, cards_dir=self.cards,
                                results_dir=self.results)

    def results_files(self):
        if not self.results.exists():
            return []
        return [json.loads(p.read_text()) for p in sorted(self.results.iterdir())]

    def kinds(self):
        out = []
        for event in self.events:
            if event[0] == "run":
                argv = event[1]
                out.append(" ".join(argv[1:4]) if argv[:2] == ["qemu-img", "snapshot"]
                           else "qemu --version" if argv[0] == "qemu-system-x86_64"
                           else argv[0] + (" " + argv[1] if argv[0] == "qemu-img" else ""))
            elif event[0] == "ssh":
                out.append({lab.REMOTE_POWEROFF: "poweroff", lab.REMOTE_READY: "ready",
                            lab.REMOTE_CLOUD_INIT: "cloud-init"}.get(event[1], event[1]))
            else:
                out.append(f"{event[0]} {event[1]}")
        return out

    def assert_cleaned(self):
        self.assertEqual(os.listdir(self.paths.vms), [])
        self.assertFalse(self.paths.registered_lock.exists())
        self.assertTrue(all(p.code is not None for p in self.processes))

    def assert_nothing_started(self):
        self.assertEqual((self.spawned, self.run.calls), ([], []))
        self.assertIsNone(self.ct)
        self.assertEqual(self.results_files(), [])

    # pass, golden fields
    def test_two_row_vm_scenario_writes_two_golden_results(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1),
                            ("core_pattern", (0, self.CORE_OUT, b""), 1)]
        out = self.go(step_toml(),
                      step_toml(family="rhel9", command="cat /proc/sys/kernel/core_pattern",
                                kernel="true", checks=CORE_CHECK.format(table="row")))
        self.assertIsNone(out.stop)
        self.assertEqual([p.outcome for p in out.pairs], ["pass", "pass"])
        files = self.results_files()
        self.assertEqual(len(files), 2)
        self.assertEqual(sorted(out.run_ids), sorted(f["run_id"] for f in files))
        card = lab.find_card("test-card", self.cards)
        card_rows = lab.card_rows(lib.load_card(card))
        scen_sha = lab.sha256_hex((self.root / self.SCEN).read_bytes())
        digest = "sha256:" + lab.sha256_hex(BASE_DATA)
        by_row = {f["row"]["command"]: f for f in files}
        row_index = {lib.normalize_command(row["command"]): index for index, row
                     in enumerate(lab.load_scenario(self.root / self.SCEN)["rows"], 1)}
        for card_row in (card_rows[0], card_rows[2]):
            result = by_row[lib.normalize_command(card_row["command"])]
            self.assertEqual(lab.check_result(result), [])
            started = datetime.datetime.strptime(result["started"], "%Y-%m-%dT%H:%M:%SZ") \
                .replace(tzinfo=datetime.timezone.utc)
            self.assertRegex(result["run_id"], r"^20261206-[0-9a-f]{8}$")
            self.assertEqual(result["run_id"], lab.make_run_id(
                card_row["fingerprint"], "alma9", scen_sha, digest, started,
                row_index[lib.normalize_command(card_row["command"])]))
            self.assertEqual(result["row"]["fingerprint"], card_row["fingerprint"])
            self.assertEqual(result["target"], {
                "name": "alma9", "kind": "vm", "family": "rhel", "release": "rhel9",
                "image": "alma9-genericcloud", "image_digest": digest,
                "stand_in": True, "stand_in_for": "rhel9"})
            self.assertEqual([s["phase"] for s in result["steps"]], ["command"])
            self.assertEqual(result["guard"], {"positive_check": True, "passed": True})
            self.assertEqual((result["mode"], result["goal"], result["outcome"],
                              result["class"], result["tag_eligible"]),
                             ("lab", "command", "pass", None, True))
            self.assertEqual((result["network"], result["fixture"], result["snapshot"]),
                             ("off", "natural", {"taken": False, "reverted": False}))
            self.assertEqual(result["scenario"], {"path": self.SCEN, "sha256": scen_sha})
            self.assertEqual(result["previous_tag"], card_row["tag"])
            self.assertEqual(result["host"], {"kernel": os.uname().release,
                                              "qemu": "9.2.0", "tool": "lab/1"})
            self.assertEqual(result["guest"], {"kernel": "5.14.0-427.13.1.el9_4.x86_64",
                                               "os_release_id": "almalinux",
                                               "version_id": "9.4"})
        first = out.pairs[0].run_id
        self.assertEqual(out.lines(), [f"PASS  test-card row 1 alma9 run {first}",
                                       f"PASS  test-card row 3 alma9 run {out.pairs[1].run_id}"])
        self.assertEqual((out.rows_with_check, out.rows_without_check), (2, 0))
        self.assertEqual(out.elapsed_s, int((self.clock[0] - T0).total_seconds()))
        self.assertEqual(self.kinds(), [
            "qemu --version",
            "ssh-keygen", "xorriso", "qemu-img create", "spawn restrict", "ready", "cloud-init",
            "poweroff", "snapshot -c lab-base", "spawn restrict", "ready", "cloud-init",
            "probe upload", "probe run", "upload", "run", "upload", "run", "poweroff"])
        self.assertEqual(self.run.scripts, ["#!/bin/bash\nrpm  -qf /bin/sh\n",
                                            "#!/bin/bash\ncat /proc/sys/kernel/core_pattern\n"])
        self.assertEqual((self.paths.logs / first / "console.log").read_bytes(),
                         b"boot ok\nboot ok\n")
        self.assert_cleaned()

    def test_two_rows_of_one_fingerprint_in_one_second_keep_both_records(self):
        # N18-M1: the same card cell exercised twice (the elf-headers case)
        # starts both rows in the same second. The row index keeps the ids
        # apart, so both records are written instead of the second refused.
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 0)]
        out = self.go(step_toml(), step_toml())
        self.assertEqual([p.outcome for p in out.pairs], ["pass", "pass"])
        files = self.results_files()
        self.assertEqual(len(files), 2)
        self.assertEqual(sorted(out.run_ids), sorted(f["run_id"] for f in files))
        self.assertEqual(len({f["run_id"] for f in files}), 2)
        self.assertEqual(len({f["row"]["fingerprint"] for f in files}), 1)
        self.assertEqual(len({f["started"] for f in files}), 1)
        for result in files:
            self.assertEqual(lab.check_result(result), [])
        self.assert_cleaned()

    def test_row_without_positive_check_is_no_check(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml(checks='[[row.check]]\nform = "exit_code"\n'))
        pair = out.pairs[0]
        self.assertEqual((pair.outcome, pair.reason, pair.tag_eligible),
                         ("no-check", "no output check", False))
        self.assertEqual(out.lines(), [f"NOCHECK  test-card row 1 alma9 run {pair.run_id}"
                                       "  no output check"])
        self.assertTrue(all(f["tag_eligible"] is False for f in self.results_files()))
        self.assertEqual(self.results_files()[0]["guard"],
                         {"positive_check": False, "passed": False})
        self.assertEqual((out.rows_with_check, out.rows_without_check), (0, 1))

    def test_failed_check_on_pass_through_exit_is_scenario_bug(self):
        self.run.answers = [("-qf /bin/sh", (1, b"nothing here\n", b""), 1)]
        out = self.go(step_toml())
        pair = out.pairs[0]
        self.assertEqual((pair.outcome, pair.cls), ("fail", "scenario bug"))
        self.assertIn("check regex no match", pair.reason)
        self.assertEqual(out.lines(), ["FAIL  test-card row 1 alma9  class scenario bug  "
                                       "check regex no match"])
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_exit_127_or_rejected_option_is_card_disagreement(self):
        for answer in ((127, b"", b"bash: rpm: command not found\n"),
                       (1, b"", b"rpm: unknown option -- q\n")):
            with self.subTest(answer=answer):
                shutil.rmtree(self.results, ignore_errors=True)
                self.run.answers = [("-qf /bin/sh", answer, 1)]
                out = self.go(step_toml())
                self.assertEqual(out.pairs[0].cls, "card disagreement")
                (result,) = self.results_files()
                self.assertEqual((result["outcome"], result["class"], result["tag_eligible"]),
                                 ("fail", "card disagreement", False))
                self.clock[0] += datetime.timedelta(seconds=5)

    def test_claims_confirmed_and_contradicted(self):
        self.run.answers = [("os-release", (0, b"ID=almalinux\n", b""), 1),
                            ("core_pattern", (0, b"core\n", b""), 1)]
        os_check = '[[row.check]]\nform = "regex"\npattern = "^ID=almalinux"\n'
        out = self.go(step_toml(family="The ID is almalinux.", command="cat /etc/os-release",
                                table="claim", checks=os_check),
                      step_toml(family="core_pattern pipes to a helper.",
                                command="cat /proc/sys/kernel/core_pattern", table="claim",
                                checks=CORE_CHECK.format(table="claim")))
        self.assertEqual([(p.outcome, p.cls) for p in out.pairs],
                         [("pass", None), ("fail", "card disagreement")])
        self.assertEqual(out.pairs[1].reason, "claim contradicted")
        files = {f["claim"]["statement"]: f for f in self.results_files()}
        self.assertEqual(len(files), 2)
        bad = files["core_pattern pipes to a helper."]
        good = files["The ID is almalinux."]
        for result in (good, bad):
            self.assertEqual(lab.check_result(result), [])
            self.assertEqual(result["goal"], "claim")
            self.assertNotIn("row", result)
            self.assertFalse(result["tag_eligible"])
            self.assertEqual(result["claim"]["sha256"],
                             lab.sha256_hex(result["claim"]["statement"].encode()))
        self.assertEqual((bad["outcome"], bad["class"]), ("fail", "card disagreement"))
        self.assertEqual((good["outcome"], good["class"]), ("pass", None))
        self.assertTrue(out.lines()[1].startswith("FAIL  test-card claim 2 alma9  class "
                                                  "card disagreement"))

    def test_claim_on_a_tool_card_records_the_subject_verified(self):
        # ADR 0015 decision 8: a claim's `previous_tag` is the card's
        # `verified` reading. On a card with `tool`, that reading is the lowest
        # tag of the subject rows (`man`, the `readelf` row), not the lowest
        # tag over all rows (`unverified`, the `cat` helper row).
        card_path = self.card().path
        card_path.write_text(TOOL_CARD, encoding="utf-8")
        card = lib.load_card(card_path)
        rows = [(row["command"], row["tag"]) for row in lab.card_rows(card)]
        self.assertEqual(lib.subject_verified(rows, card.fm.get("tool")), "man")
        self.assertEqual(lib.subject_verified(rows, None), "unverified")
        if not (self.paths.bases / "alma9-genericcloud.qcow2").exists():
            self.base = self.protect_file("alma9-genericcloud.qcow2", kind="plain")
        self.run.answers = [("readelf", (0, b"ELF 64-bit LSB core file, x86-64\n", b""), 1)]
        path = self.write(step_toml(
            family="The header is an ELF header.", command="readelf -h vmlinux",
            table="claim", checks='[[row.check]]\nform = "regex"\npattern = "^ELF 64-bit"\n'))
        out = lab.run_scenario(path, SESSION, cards_dir=self.cards, results_dir=self.results)
        self.assertEqual([p.outcome for p in out.pairs], ["pass"])
        (result,) = self.results_files()
        self.assertEqual(lab.check_result(result), [])
        self.assertEqual(result["goal"], "claim")
        self.assertEqual(result["previous_tag"], "man")
        self.assert_cleaned()

    def test_injected_fixture_is_never_tag_eligible(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml(extra='pre = ["echo fake > /dev/kmsg"]\nfixture = "injected"'))
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual((result["fixture"], result["tag_eligible"], result["outcome"]),
                         ("injected", False, "pass"))
        self.assertEqual([s["phase"] for s in result["steps"]], ["pre", "command"])
        self.assertEqual([s["index"] for s in result["steps"]], [0, 1])
        self.assertEqual(self.run.scripts[0], "#!/bin/bash\necho fake > /dev/kmsg\n")

    def test_failing_pre_fixture_is_scenario_bug(self):
        self.run.answers = [("kmsg", (1, b"denied\n", b""), 1)]
        out = self.go(step_toml(extra='pre = ["echo fake > /dev/kmsg"]'))
        self.assertEqual((out.pairs[0].outcome, out.pairs[0].cls), ("fail", "scenario bug"))
        self.assertEqual(self.run.scripts, ["#!/bin/bash\necho fake > /dev/kmsg\n"])
        self.assertEqual(self.results_files(), [])

    # LB3-G3: a failed pair keeps a bounded record of its last step in the session
    def session_pairs(self, out):
        return lab.outcome_record(self.SCEN, out)["pairs"]

    def test_check_failed_pair_records_its_command_step(self):
        self.run.answers = [("-qf /bin/sh", (1, b"nothing here\n", b""), 1)]
        out = self.go(step_toml())
        (record,) = self.session_pairs(out)
        self.assertEqual(record["outcome"], "fail")
        self.assertEqual(record["failed_step"], {
            "phase": "command", "exit_code": 1, "stdout_bytes": 13,
            "truncated": False, "excerpt": "nothing here "})
        self.assertEqual(record["line"], "FAIL  test-card row 1 alma9  class scenario bug  "
                                         "check regex no match")

    def test_failed_pre_step_is_the_recorded_step(self):
        self.run.answers = [("kmsg", (1, b"denied\n", b""), 1)]
        out = self.go(step_toml(extra='pre = ["echo fake > /dev/kmsg"]'))
        (record,) = self.session_pairs(out)
        self.assertEqual(record["failed_step"], {
            "phase": "pre", "exit_code": 1, "stdout_bytes": 7,
            "truncated": False, "excerpt": "denied "})

    def test_passing_and_skipped_pairs_have_no_failed_step(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        self.assertIsNone(self.session_pairs(out)[0]["failed_step"])
        out = self.go(step_toml(), target_extra='packages = ["pciutils"]')
        self.assertEqual(out.pairs[0].outcome, "skipped")
        self.assertIsNone(self.session_pairs(out)[0]["failed_step"])

    def test_refused_pair_has_no_failed_step(self):
        out = self.go(step_toml(kind="container", kernel="true"))
        self.assertEqual(out.pairs[0].cls, "refused")
        self.assertIsNone(self.session_pairs(out)[0]["failed_step"])

    def test_failed_step_excerpt_is_masked(self):
        raw = b"login token=s3cr3tVALUE ok\n"
        self.run.answers = [("-qf /bin/sh", (1, raw, b""), 1)]
        out = self.go(step_toml())
        step = self.session_pairs(out)[0]["failed_step"]
        self.assertEqual(step["excerpt"], "login token=*** ok ")
        self.assertEqual(step["stdout_bytes"], len(raw))
        self.assertNotIn("s3cr3tVALUE", json.dumps(self.session_pairs(out)))

    def test_truncated_failed_step_is_bounded(self):
        raw = b"x" * (lab.STEP_READ_MAX_BYTES + 100)
        self.run.answers = [("-qf /bin/sh", (1, raw, b""), 1)]
        out = self.go(step_toml())
        step = self.session_pairs(out)[0]["failed_step"]
        self.assertEqual((step["phase"], step["truncated"], step["stdout_bytes"]),
                         ("command", True, lab.STEP_READ_MAX_BYTES))
        self.assertEqual(step["excerpt"], "x" * lab.EXCERPT_MAX_BYTES)

    CURL_SETUP = "curl -fsS -o /tmp/lab-x https://example.invalid/x"

    def record_phases(self):
        """Wrap run_step: (VM phase of the handle, step phase, script text)."""
        seen, real = [], lab.run_step

        def wrapped(handle, text, timeout, phase, index):
            seen.append((handle.phase, phase, text))
            return real(handle, text, timeout, phase, index)
        patch = mock.patch.object(lab, "run_step", wrapped)
        patch.start()
        self.addCleanup(patch.stop)
        return seen

    def test_setup_without_packages_runs_offline(self):
        # LB1b-5 (was test_setup_target_runs_phase_one_and_records_setup_steps):
        # setup commands alone no longer open phase 1; network is off.
        seen = self.record_phases()
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml(), target_extra=f'setup = ["{self.CURL_SETUP}"]')
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual([s["phase"] for s in result["steps"]], ["setup", "command"])
        self.assertEqual(result["network"], "off")
        self.assertEqual([e for e in self.events if e[0] == "spawn"],
                         [("spawn", "restrict")] * 2)
        kinds = self.kinds()
        start = kinds.index("spawn restrict")
        self.assertEqual(kinds[start:start + 12],
                         ["spawn restrict", "ready", "cloud-init", "poweroff",
                          "snapshot -c lab-base", "spawn restrict", "ready", "cloud-init",
                          "probe upload", "probe run", "upload", "run"])
        self.assertEqual(self.run.scripts[0], f"#!/bin/bash\n{self.CURL_SETUP}\n")
        self.assertEqual(seen[0], ("steps", "command", lab.PROBE_VM_SCRIPT))
        self.assertEqual(seen[1], ("steps", "setup", self.CURL_SETUP))

    def test_packages_then_setup_after_restrict(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="yes"),
                           OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        seen = self.record_phases()
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml(), target_extra='packages = ["pciutils"]\n'
                                                f'setup = ["{self.CURL_SETUP}"]')
        self.assertEqual(out.pairs[0].outcome, "pass")
        kinds = self.kinds()
        start = kinds.index("spawn open")
        self.assertEqual(kinds[start:start + 18],
                         ["spawn open", "ready", "cloud-init",
                          "upload", "run",                     # install
                          "upload", "run",                     # package log
                          "poweroff", "snapshot -c lab-base",
                          "spawn restrict", "ready", "cloud-init",
                          "probe upload", "probe run",         # guest probe (phase 2)
                          "upload", "run",                     # setup command
                          "upload", "run"])                    # card command
        self.assertEqual([e for e in self.events if e[0] == "spawn"],
                         [("spawn", "open"), ("spawn", "restrict")])
        # The curl setup command is uploaded only after restrict=on is active.
        curl = self.events.index(("ssh", "upload"), self.events.index(("spawn", "restrict")))
        self.assertIn(self.CURL_SETUP, self.run.scripts[2])
        self.assertTrue(all(self.CURL_SETUP not in t for t in self.run.scripts[:2]))
        self.assertGreater(curl, self.events.index(("spawn", "restrict")))
        # No setup command in a phase 1 step: phase 1 runs only the install and log.
        self.assertEqual([(vm, step) for vm, step, _t in seen],
                         [("setup", "setup"), ("setup", "setup"), ("steps", "command"),
                          ("steps", "setup"), ("steps", "command")])
        self.assertTrue(all(self.CURL_SETUP not in t for vm, _s, t in seen if vm == "setup"))
        (result,) = self.results_files()
        self.assertEqual([s["phase"] for s in result["steps"]],
                         ["setup", "setup", "setup", "command"])
        self.assertEqual(result["network"], "setup")

    def test_network_setup_without_packages_is_a_load_error(self):
        self.card()
        path = self.write(step_toml(), target_extra='network = "setup"\n'
                                                    'setup = ["echo scaffold"]')
        exc = self.code(lab.run_scenario, path, SESSION, cards_dir=self.cards,
                        results_dir=self.results)
        self.assertEqual(exc.code, 2)
        self.assertIn("network phase is only for packages", exc.message)
        self.assertEqual(self.spawned, [])

    def test_network_setup_with_packages_loads(self):
        path = self.write(step_toml(), target_extra='network = "setup"\n'
                                                    'packages = ["pciutils"]\n'
                                                    'setup = ["echo scaffold"]')
        target = lab.load_scenario(path)["targets"]["alma9"]
        self.assertEqual((target["network"], target["packages"], target["setup"]),
                         ("setup", ["pciutils"], ["echo scaffold"]))

    def test_container_scenario_uses_the_container_runner(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b""), (0, self.DEB_PROBE, b""),
                                             (0, b"bash-5.2.37-1\n", b"")])
        out = self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                      name="deb13", family="debian", release="debian13")
        self.assertEqual(out.pairs[0].outcome, "pass")
        self.assertEqual(self.spawned, [])
        self.assertEqual(self.run.calls, [])
        argvs = self.ct.argvs()
        self.assertEqual(argvs[0], ["podman", "image", "exists", OCI_REF])
        self.assertEqual(argvs[2][:2], ["podman", "run"])
        self.assertIn("--network=none", argvs[2])
        (result,) = self.results_files()
        self.assertEqual((result["target"]["kind"], result["target"]["image_digest"],
                          result["target"]["stand_in"]), ("container", None, False))
        self.assertTrue(result["tag_eligible"])
        self.assertEqual(os.listdir(self.paths.vms), [])

    def test_container_cleanup_runs_rmi_on_exception(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b"")] * 4 + [(0, self.DEB_PROBE, b"")]
                                + [(0, b"bash-5\n", b"")] + [(0, b"", b"")])
        with mock.patch.object(lab, "evaluate", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                        name="deb13", family="debian", release="debian13",
                        target_extra='packages = ["procps"]')
        self.assertEqual(self.ct.argvs()[-1], ["podman", "rmi", f"localhost/lab-prep-{CT_TOKEN}:1"])
        self.assertEqual(self.spawned, [])
        self.assertEqual(os.listdir(self.paths.vms), [])

    # LB1b-6: declared versus image row, guest probe, host.qemu
    def test_declared_release_or_family_unlike_the_image_row_is_exit_2(self):
        for kwargs, want in (
                ({"release": "rhel8"}, "declares family rhel release rhel8, but image row "
                                       "alma9-genericcloud is family rhel release rhel9"),
                ({"family": "debian", "release": "debian13"},
                 "declares family debian release debian13, but image row "
                 "alma9-genericcloud is family rhel release rhel9")):
            with self.subTest(kwargs=kwargs):
                exc = self.code(self.go, step_toml(), **kwargs)
                self.assertEqual((exc.code, exc.cls), (2, "scenario bug"))
                self.assertIn(f"target alma9 {want}", exc.message)
                self.assert_nothing_started()
                self.assertEqual(os.listdir(self.paths.vms), [])

    def test_stand_in_fields_come_from_the_image_row(self):
        target = {"name": "t", "family": "rhel", "release": "rhel9", "image": "x"}
        for row, want in (({"release": "rhel9", "stand_in": True, "digest": "none:x"},
                           (True, "rhel9")),
                          ({"release": "rhel9", "stand_in": False, "digest": "none:x"},
                           (False, None))):
            got = lab._result_target(target, "container", row, None, self.paths)
            self.assertEqual((got["stand_in"], got["stand_in_for"]), want)

    def test_vm_result_records_guest_and_host_qemu(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(lab.check_result(result), [])
        self.assertEqual(result["guest"], {"kernel": "5.14.0-427.13.1.el9_4.x86_64",
                                           "os_release_id": "almalinux", "version_id": "9.4"})
        self.assertEqual(result["host"]["qemu"], "9.2.0")
        self.assertTrue(result["tag_eligible"])         # a proven release stays eligible
        self.assertEqual([s["phase"] for s in result["steps"]], ["command"])  # no probe step
        self.assertEqual(self.run.probes, 1)
        self.assertNotIn(lab.PROBE_VM_SCRIPT, "".join(self.run.scripts))
        # the probe runs only through the fixed upload and run commands
        probe_argvs = [c["argv"][-1] for c in self.run.calls if c["argv"][0] == "ssh"]
        self.assertTrue(set(probe_argvs) <= set(lab.REMOTE_COMMANDS))
        self.assert_cleaned()

    def test_malformed_probe_value_becomes_null(self):
        self.run.probe = (0, b"5.14 bad kernel\nAlmaLinux\n9.4\n", b"")
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["guest"], {"kernel": None, "os_release_id": None,
                                           "version_id": "9.4"})
        self.assertTrue(any("cross-check skipped" in n for n in out.notes))
        self.assertFalse(result["tag_eligible"])        # finding 22: id null, never a tag
        self.assertFalse(out.pairs[0].tag_eligible)
        self.assertEqual(lab.check_result(result), [])

    def test_missing_os_release_gives_nulls_and_a_note(self):
        self.run.probe = (0, b"5.14.0-427.el9.x86_64\n\n\n",
                          b"bash: /etc/os-release: No such file or directory\n")
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["guest"], {"kernel": "5.14.0-427.el9.x86_64",
                                           "os_release_id": None, "version_id": None})
        self.assertTrue(any("guest probe of alma9" in n and "skipped" in n for n in out.notes))
        self.assertEqual(result["outcome"], "pass")     # the run went on, the evidence is kept
        self.assertFalse(result["tag_eligible"])        # finding 22: id null, never a tag
        self.assertFalse(out.pairs[0].tag_eligible)
        self.assertEqual(lab.check_result(result), [])

    def test_null_version_id_with_a_known_id_is_not_tag_eligible(self):
        self.run.probe = (0, b"5.14.0-427.el9.x86_64\nalmalinux\n\n", b"")
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["guest"], {"kernel": "5.14.0-427.el9.x86_64",
                                           "os_release_id": "almalinux", "version_id": None})
        self.assertTrue(any("of the version skipped" in n for n in out.notes))
        self.assertFalse(result["tag_eligible"])
        self.assertFalse(out.pairs[0].tag_eligible)
        self.assertEqual(lab.check_result(result), [])

    def test_container_probe_without_os_release_is_not_tag_eligible(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b""), (0, b"\n\n", b""),
                                             (0, b"bash-5.2.37-1\n", b"")])
        out = self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                      name="deb13", family="debian", release="debian13")
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["guest"], {"kernel": None, "os_release_id": None,
                                           "version_id": None})
        self.assertFalse(result["tag_eligible"])
        self.assertTrue(any("guest probe of deb13" in n and "skipped" in n for n in out.notes))

    def test_a_forced_tag_eligible_with_null_guest_id_is_refused_by_check_result(self):
        card = self.card()
        for guest in ({"kernel": None, "os_release_id": None, "version_id": "9.4"},
                      {"kernel": None, "os_release_id": "almalinux", "version_id": None}):
            with self.subTest(guest=guest):
                result = self.result(card=card, guest=guest)
                self.assertTrue(result["tag_eligible"])     # build_result does not decide
                self.assertTrue(any("guest.os_release_id is null" in e
                                    or "guest.version_id is null" in e
                                    for e in lab.check_result(result)))

    def test_probe_ssh_failure_is_environment_guest_probe_failed(self):
        self.run.probe = (255, b"", b"Connection closed\n")
        out = self.go(step_toml())
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("fail", "environment", "guest probe failed")])
        self.assertEqual(self.run.scripts, [])          # no row ran
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_vm_image_unlike_the_declared_release_ends_before_any_row(self):
        self.run.probe = (0, b"6.1.0-28-amd64\ndebian\n12\n", b"")
        out = self.go(step_toml(), target_extra='setup = ["echo scaffold"]')
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("fail", "environment",
                           "image does not match declared release: rhel9 vs debian 12")])
        self.assertEqual(self.run.scripts, [])          # neither setup nor row ran
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_container_debian12_for_debian13_ends_as_environment(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b""), (0, b"debian\n12\n", b"")])
        out = self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                      name="deb13", family="debian", release="debian13")
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("fail", "environment",
                           "image does not match declared release: debian13 vs debian 12")])
        self.assertEqual(len(self.ct.calls), 2)         # exists, probe; no row
        self.assertEqual(self.results_files(), [])
        self.assertEqual(os.listdir(self.paths.vms), [])

    def test_container_result_guest_from_the_probe_container(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b""), (0, self.DEB_PROBE, b""),
                                             (0, b"bash-5.2.37-1\n", b"")])
        out = self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                      name="deb13", family="debian", release="debian13")
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["guest"], {"kernel": None, "os_release_id": "debian",
                                           "version_id": "13"})
        self.assertIsNone(result["host"]["qemu"])
        self.assertEqual(self.run.calls, [])            # no qemu --version, no ssh
        argvs = self.ct.argvs()
        script = self.paths.vms / f"ct-{CT_TOKEN}" / "step.sh"
        golden = ["podman", "run", "--rm", "--network=none", "--read-only", "--cap-drop=all",
                  "--security-opt=no-new-privileges", "--pids-limit=256",
                  "--tmpfs", "/tmp:rw,size=64m", "--name", f"lab-ct-{CT_TOKEN}",
                  "-v", f"{script}:/lab-step.sh:ro,Z", OCI_REF, "bash", "/lab-step.sh"]
        self.assertEqual(argvs[1], golden)              # the probe container
        self.assertEqual(argvs[2], golden)              # the step container: same flags
        self.assertEqual(self.ct.scripts[0][0], lab.script_text(lab.PROBE_CT_SCRIPT).encode())
        self.assertNotIn(b"uname", self.ct.scripts[0][0])
        self.assertEqual([s["phase"] for s in result["steps"]], ["command"])
        self.assertIsNone(result["firmware"])           # LB1b-8: a container has none
        self.assertEqual(lab.check_result(result), [])

    # UEFI fallback (LB1b-8)
    FW = lab.UEFI_FIRMWARE_CANDIDATES[0]

    def firmware_found(self, path=FW):
        patch = mock.patch.object(lab, "FIND_UEFI_FIRMWARE", lambda: path)
        patch.start()
        self.addCleanup(patch.stop)

    def bios_fails(self):
        self.run.ready = lambda: 0 if "-bios" in self.spawned[-1] else 255

    def test_vm_result_records_bios(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "FIND_UEFI_FIRMWARE",
                               side_effect=AssertionError("firmware lookup")):
            out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass")
        (result,) = self.results_files()
        self.assertEqual(result["firmware"], "bios")
        self.assertEqual(lab.check_result(result), [])
        self.assertTrue(all("-bios" not in argv for argv in self.spawned))

    def test_uefi_fallback_result_and_direct_uefi_next_time(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        self.bios_fails()
        self.firmware_found()
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass", out.pairs[0].reason)
        (result,) = self.results_files()
        self.assertEqual(result["firmware"], "uefi:ovmf-x86_64-4m.bin")
        self.assertEqual(lab.check_result(result), [])
        self.assertNotIn("-bios", self.spawned[0])
        self.assertTrue(all("-bios" in argv for argv in self.spawned[1:]))
        self.assertEqual(self.paths.uefi.read_text(), "alma9-genericcloud\n")
        self.assert_cleaned()
        # The next scenario for the same image boots UEFI directly.
        self.clock[0] += datetime.timedelta(seconds=5)
        shutil.rmtree(self.results)
        self.spawned.clear()
        out = self.go(step_toml())
        self.assertEqual(out.pairs[0].outcome, "pass", out.pairs[0].reason)
        (result,) = self.results_files()
        self.assertEqual(result["firmware"], "uefi:ovmf-x86_64-4m.bin")
        self.assertTrue(self.spawned and all("-bios" in argv for argv in self.spawned))
        self.assertEqual(self.paths.uefi.read_text(), "alma9-genericcloud\n")
        self.assert_cleaned()

    def test_uefi_fallback_without_firmware_file(self):
        self.bios_fails()
        self.firmware_found(None)
        out = self.go(step_toml())
        self.assertEqual((out.pairs[0].outcome, out.pairs[0].cls, out.pairs[0].reason),
                         ("fail", "environment", lab.UEFI_NO_FIRMWARE))
        self.assertEqual(len(self.spawned), 1)
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_uefi_fallback_second_failure(self):
        self.run.ready = lambda: 255
        self.firmware_found()
        out = self.go(step_toml())
        self.assertEqual((out.pairs[0].cls, out.pairs[0].reason),
                         ("environment", "boot failed with BIOS and UEFI"))
        self.assertEqual(len(self.spawned), 2)
        self.assertFalse(self.paths.uefi.exists())
        self.assert_cleaned()

    def test_cloud_init_failure_has_no_uefi_retry(self):
        self.run.cloud_init = lambda: 1
        with mock.patch.object(lab, "FIND_UEFI_FIRMWARE",
                               side_effect=AssertionError("firmware lookup")):
            out = self.go(step_toml())
        self.assertEqual(out.pairs[0].cls, "environment")
        self.assertIn("cloud-init wait: exit 1", out.pairs[0].reason)
        self.assertEqual(len(self.spawned), 1)
        self.assertFalse(self.paths.uefi.exists())
        self.assert_cleaned()

    def test_qemu_version_is_asked_once_per_process(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        self.go(step_toml())
        self.clock[0] += datetime.timedelta(seconds=5)
        shutil.rmtree(self.results, ignore_errors=True)
        self.go(step_toml())
        asked = [c for c in self.run.calls if c["argv"][0] == "qemu-system-x86_64"]
        self.assertEqual(len(asked), 1)
        self.assertEqual(lab._QEMU_VERSION, "9.2.0")

    # stops before anything starts
    def test_classify_refusal_starts_nothing(self):
        out = self.go(step_toml(kind="container", kernel="true"))
        self.assertEqual((out.pairs[0].outcome, out.pairs[0].cls), ("fail", "refused"))
        self.assertEqual(out.pairs[0].reason, "a kernel-dependent step needs a vm")
        self.assertIsNone(out.stop)
        self.assert_nothing_started()
        self.assertFalse(self.paths.requests.exists())

    def test_card_disagreement_refusal_starts_nothing(self):
        out = self.go(step_toml(changes="true"))
        self.assertEqual(out.pairs[0].cls, "card disagreement")
        self.assert_nothing_started()

    def test_unapproved_package_stops_before_any_process(self):
        before = self.paths.approvals.read_bytes()
        out = self.go(step_toml(), target_extra='packages = ["pciutils"]')
        self.assertEqual((out.stop, out.stop_item), ("approval", "package:rhel:pciutils"))
        self.assertIn("needs approval: package:rhel:pciutils", out.stop_reason)
        self.assertEqual(out.pairs[0].outcome, "skipped")
        self.assert_nothing_started()
        self.assertEqual(len(self.paths.requests.read_text().splitlines()), 1)
        self.assertEqual(self.paths.approvals.read_bytes(), before)

    def test_free_disk_under_the_floor_stops_budget(self):
        with mock.patch.object(lab, "FREE_BYTES", lambda path: 19 * GIB):
            out = self.go(step_toml())
        self.assertEqual(out.stop, "budget")
        self.assertTrue(out.stop_reason.startswith("STOP budget: free disk"))
        self.assert_nothing_started()

    # caps, snapshots, cleanup, whole-run stops
    def test_thirty_minute_cap_is_environment_time_cap(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 31 * 60),
                            ("core_pattern", (0, self.CORE_OUT, b""), 1)]
        out = self.go(step_toml(),
                      step_toml(family="rhel9", command="cat /proc/sys/kernel/core_pattern",
                                kernel="true", checks=CORE_CHECK.format(table="row")))
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("pass", None, ""), ("fail", "environment", "time cap")])
        self.assertTrue(out.time_cap)
        self.assertEqual(out.lines()[1], "FAIL  test-card row 3 alma9  class environment  "
                                         "time cap")
        self.assertEqual(len(self.results_files()), 1)
        self.assertEqual(len(self.run.scripts), 1)
        self.assert_cleaned()

    # LB1b-9: overlay cap and free disk after every step
    def two_rows(self, changes="false"):
        return (step_toml(changes=changes),
                step_toml(family="rhel9", command="cat /proc/sys/kernel/core_pattern",
                          kernel="true", checks=CORE_CHECK.format(table="row")))

    def test_overlay_cap_after_a_step_ends_the_scenario(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1),
                            ("core_pattern", (0, self.CORE_OUT, b""), 1)]
        measured = []

        def overlay(vm_dir):                    # grows once the first command was uploaded
            measured.append(Path(vm_dir).name)
            return 5 * GIB if self.run.scripts else 0
        with mock.patch.object(lab, "overlay_bytes", overlay):
            out = self.go(*self.two_rows())
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("fail", "environment", "overlay cap"),
                          ("skipped", None, "target ended: overlay cap")])
        self.assertTrue(out.overlay_cap)
        self.assertFalse(out.time_cap)
        self.assertIsNone(out.stop)
        self.assertEqual(out.lines()[0].split("  ")[-2:], ["class environment", "overlay cap"])
        self.assertEqual(len(self.run.scripts), 1)          # the second row never ran
        self.assertEqual(self.results_files(), [])
        self.assertEqual(len(measured), 2)                  # after the probe and the command
        self.assertEqual(self.kinds()[-1], "poweroff")      # the VM is stopped
        self.assert_cleaned()

    def test_overlay_cap_in_a_state_changing_row_skips_the_revert(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "overlay_bytes",
                               lambda vm_dir: 5 * GIB if self.run.scripts else 0):
            out = self.go(*self.two_rows(changes="true"), risk="intrusive")
        self.assertEqual(out.pairs[0].reason, "overlay cap")
        kinds = [k for k in self.kinds() if k.startswith("snapshot")]
        self.assertEqual(kinds, ["snapshot -c lab-base", "snapshot -c pre-0"])
        self.assertEqual(self.kinds()[-1], "poweroff")
        self.assert_cleaned()

    def test_overlay_cap_while_setting_up_fails_every_pair_of_the_target(self):
        with mock.patch.object(lab, "overlay_bytes", lambda vm_dir: 5 * GIB):
            out = self.go(*self.two_rows())
        self.assertEqual([(p.outcome, p.cls, p.reason) for p in out.pairs],
                         [("fail", "environment", "overlay cap")] * 2)
        self.assertEqual(self.run.scripts, [])
        self.assert_cleaned()

    def test_real_overlay_file_over_a_small_cap_ends_the_scenario(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", 1 << 40):
            out = self.go(*self.two_rows())             # a real tiny overlay is under it
        self.assertFalse(out.overlay_cap)
        shutil.rmtree(self.results, ignore_errors=True)
        self.clock[0] += datetime.timedelta(seconds=5)
        self.run.scripts.clear()
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "OVERLAY_CAP_BYTES", 0):
            out = self.go(*self.two_rows())             # any allocated byte is over it
        self.assertTrue(out.overlay_cap)
        self.assertEqual(out.pairs[0].reason, "overlay cap")
        self.assert_cleaned()

    def test_free_disk_under_the_floor_after_a_step_is_a_whole_run_stop(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        order = []
        real_stop = lab.stop_vm

        def stop(handle):
            order.append(len(self.run.scripts))
            return real_stop(handle)
        with mock.patch.object(lab, "FREE_BYTES",
                               lambda path: 19 * GIB if self.run.scripts else 100 * GIB), \
                mock.patch.object(lab, "stop_vm", stop):
            out = self.go(*self.two_rows(changes="true"), risk="intrusive")
        self.assertEqual(out.stop, "budget")
        self.assertTrue(out.stop_reason.startswith("budget: free disk"))
        self.assertIn(str(19 * GIB), out.stop_reason)
        kinds = self.kinds()
        self.assertEqual(kinds[-1], "poweroff")
        last_run = max(i for i, k in enumerate(kinds) if k == "run")
        self.assertEqual(kinds[last_run + 1:], ["poweroff"])    # the VM stops right after it
        self.assertEqual(order[-1], 1)                  # stop_vm ran after the step, first
        self.assertEqual([p.outcome for p in out.pairs], ["skipped", "skipped"])
        self.assertEqual(len(self.run.scripts), 1)
        self.assertNotIn("snapshot -a pre-0", self.kinds())     # no revert after a budget stop
        self.assert_cleaned()

    def test_free_disk_is_measured_after_every_step_of_a_vm_target(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1),
                            ("core_pattern", (0, self.CORE_OUT, b""), 1)]
        seen = []
        with mock.patch.object(lab, "FREE_BYTES",
                               lambda path: seen.append(str(path)) or 100 * GIB):
            self.go(*self.two_rows())
        # run_scenario once, then after the probe and after each of the two commands
        self.assertEqual(len(seen), 4)
        self.assertTrue(all(s.startswith(str(self.paths.cache)) for s in seen))

    def test_container_free_disk_after_a_step_is_a_whole_run_stop(self):
        self.ct = ContainerStub(self.clock, [(0, b"", b""), (0, self.DEB_PROBE, b""),
                                             (0, b"bash-5.2.37-1\n", b"")])
        calls = []

        def free(path):
            calls.append(path)
            return 100 * GIB if len(calls) < 3 else 19 * GIB     # run_scenario, probe, command
        with mock.patch.object(lab, "FREE_BYTES", free):
            out = self.go(step_toml(kind="container", target="deb13"), image="deb13-oci",
                          name="deb13", family="debian", release="debian13")
        self.assertEqual(out.stop, "budget")
        self.assertTrue(out.stop_reason.startswith("budget: free disk"))
        self.assertEqual(len(calls), 3)
        self.assertEqual(self.spawned, [])
        self.assertEqual(os.listdir(self.paths.vms), [])

    def test_output_cap_step_fails_the_pair_with_output_cap(self):
        def capped(argv, timeout=None, input=None, env=None, max_bytes=None):
            if argv[0] == "ssh" and argv[-1] == lab.REMOTE_RUN and self.run.scripts:
                return lab.RunResult(argv, -9, b"x" * 1024, b"", stdout_truncated=True,
                                     killed=lab.OUTPUT_CAP_REASON)
            return self.dispatch(argv, timeout, input, env)
        with mock.patch.object(lab, "RUN", capped):
            out = self.go(step_toml())
        self.assertEqual((out.pairs[0].outcome, out.pairs[0].cls, out.pairs[0].reason),
                         ("fail", "environment", "output cap"))
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_state_changing_row_reverts_after_failure(self):
        self.run.answers = [("core_pattern", (0, b"core\n", b""), 1)]
        out = self.go(step_toml(family="rhel9", command="cat /proc/sys/kernel/core_pattern",
                                changes="true", kernel="true",
                                checks=CORE_CHECK.format(table="row")), risk="intrusive")
        self.assertEqual((out.pairs[0].outcome, out.pairs[0].cls), ("fail", "scenario bug"))
        kinds = [k for k in self.kinds() if k.startswith(("snapshot", "run"))]
        self.assertEqual(kinds, ["snapshot -c lab-base", "snapshot -c pre-0", "run",
                                 "snapshot -a pre-0"])
        self.assertEqual(self.results_files(), [])
        self.assert_cleaned()

    def test_state_changing_pass_records_the_snapshot(self):
        self.run.answers = [("core_pattern", (0, self.CORE_OUT, b""), 1)]
        self.go(step_toml(family="rhel9", command="cat /proc/sys/kernel/core_pattern",
                          changes="true", kernel="true", checks=CORE_CHECK.format(table="row")),
                risk="intrusive")
        (result,) = self.results_files()
        self.assertEqual(result["snapshot"], {"taken": True, "reverted": True})

    def test_cleanup_runs_on_exception(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "evaluate", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                self.go(step_toml(), kind="registered")
        self.assertEqual(self.kinds()[-1], "poweroff")
        self.assert_cleaned()
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_protected_stop_propagates_after_safe_cleanup(self):
        stop = lab.ProtectedStop("dev/cache/lab/bases/alma9-genericcloud.qcow2", "snapshot")
        with mock.patch.object(lab, "enter_steps_phase", side_effect=stop):
            with self.assertRaises(lab.ProtectedStop) as ctx:
                self.go(step_toml())
        out = ctx.exception.outcome
        self.assertEqual(out.stop, "protected")
        self.assertEqual(out.pairs[0].outcome, "skipped")
        self.assertEqual(self.kinds()[-1], "poweroff")
        self.assertTrue(all(p.code is not None for p in self.processes))
        self.assertEqual(len(os.listdir(self.paths.vms)), 1)        # kept for the human
        self.assertEqual(len(list(self.paths.logs.rglob("console.log"))), 1)

    # LB1b-10, finding 6: a stop signal unwinds through the same cleanup
    def raise_after_first_row(self):
        """evaluate() of row 1 runs, then the signal arrives (as if during the
        step); the next safe point is the start of row 2."""
        real = lab.evaluate

        def evaluate(*args, **kwargs):
            result = real(*args, **kwargs)
            lab.request_interrupt(signal.SIGTERM)
            return result
        return mock.patch.object(lab, "evaluate", evaluate)

    def interrupt_rows(self):
        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1),
                            ("core_pattern", (0, self.CORE_OUT, b""), 1)]
        return (step_toml(), step_toml(family="rhel9", kernel="true",
                                       command="cat /proc/sys/kernel/core_pattern",
                                       checks=CORE_CHECK.format(table="row")))

    def test_interrupt_between_rows_cleans_up_in_order(self):
        order = []
        real_release = lab.release_registered_lock

        def release(root, vm_id):
            order.append(("release", vm_id))
            self.events.append(("release", vm_id))
            return real_release(root, vm_id)

        with self.raise_after_first_row(), \
                mock.patch.object(lab, "release_registered_lock", release):
            with self.assertRaises(lab.Interrupted) as ctx:
                self.go(*self.interrupt_rows(), kind="registered")
        self.assertEqual(ctx.exception.signal_name, "SIGTERM")
        out = ctx.exception.outcome
        self.assertEqual([(p.outcome, p.reason) for p in out.pairs],
                         [("pass", ""), ("skipped", "interrupted")])
        self.assertEqual(len(self.results_files()), 1)          # row 1 was kept
        kinds = self.kinds()
        self.assertEqual(kinds.count("poweroff"), 2)            # lab-base, then the stop
        last_off = max(i for i, k in enumerate(kinds) if k == "poweroff")
        self.assertTrue(kinds[-1].startswith("release "))       # the stop, then the lock
        self.assertTrue(all(k.startswith("release ") for k in kinds[last_off + 1:]))
        self.assertGreater(len(kinds), last_off + 1)
        self.assert_cleaned()
        self.assertEqual(len(list(self.paths.logs.rglob("console.log"))), 1)
        self.assertEqual(self.signals, [])
        self.assertEqual(self.base.read_bytes(), BASE_DATA)

    def test_interrupt_during_a_step_stops_the_vm_and_makes_no_revert(self):
        real_dispatch = self.dispatch
        state = []

        def run(argv, timeout=None, input=None, env=None, max_bytes=None):
            if (argv[0] == "ssh" and argv[-1] == lab.REMOTE_RUN and not state
                    and self.run.script != self.run.PROBE and self.run.script):
                state.append(1)
                lab.request_interrupt(signal.SIGHUP)
                lab.check_interrupt()               # what _run does in its read loop
            return real_dispatch(argv, timeout, input, env, max_bytes)

        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "RUN", run):
            with self.assertRaises(lab.Interrupted) as ctx:
                self.go(step_toml(changes="true"), risk="intrusive")
        self.assertEqual(ctx.exception.signal_name, "SIGHUP")
        kinds = self.kinds()
        self.assertEqual(kinds.count("poweroff"), 3)        # pre-0, lab-base, the final stop
        self.assertNotIn("snapshot -a pre-0", kinds)        # no revert boot
        self.assertEqual(kinds[-1], "poweroff")
        self.assertEqual([p.outcome for p in ctx.exception.outcome.pairs], ["skipped"])
        self.assert_cleaned()
        self.assertEqual(self.results_files(), [])

    def test_a_signal_during_the_cleanup_does_not_cut_it_short(self):
        # the first signal arrives while stop_vm runs for an ordinary failure
        real_dispatch = self.dispatch
        armed = []

        def evaluate(*args, **kwargs):
            armed.append(1)                         # from here on: the ordinary failure
            raise RuntimeError("boom")

        def run(argv, timeout=None, input=None, env=None, max_bytes=None):
            if armed and argv[0] == "ssh" and argv[-1] == lab.REMOTE_POWEROFF:
                lab.request_interrupt(signal.SIGINT)
                lab.check_interrupt()               # inside cleanup: quiet
                lab.request_interrupt(signal.SIGINT)
            return real_dispatch(argv, timeout, input, env, max_bytes)

        self.run.answers = [("-qf /bin/sh", (0, self.RPM_OUT, b""), 1)]
        with mock.patch.object(lab, "RUN", run), mock.patch.object(lab, "evaluate", evaluate):
            with self.assertRaises(RuntimeError):
                self.go(step_toml(), kind="registered")
        self.assertEqual(lab.interrupted(), "SIGINT")       # recorded, not acted on
        self.assertEqual(self.kinds()[-1], "poweroff")
        self.assert_cleaned()
        self.assertEqual(len(list(self.paths.logs.rglob("console.log"))), 1)

    def test_interrupt_during_the_boot_wait_stops_the_guest_and_removes_the_dir(self):
        def ready():
            lab.request_interrupt(signal.SIGTERM)
            lab.check_interrupt()                   # the wait loop's safe point
        self.run.ready = ready
        with self.assertRaises(lab.Interrupted):
            self.go(step_toml(), kind="registered")
        self.assertEqual(self.kinds()[-1], "poweroff")
        self.assert_cleaned()
        self.assertEqual(self.results_files(), [])

    def test_interrupted_container_target_removes_the_prep_image(self):
        self.write_sources(IMAGE_ROW.format(approved="yes"), PACKAGE_ROW.format(approved="no"),
                           OCI_ROW, DEB_PACKAGE_ROW.format(approved="yes"))
        rmi = []

        def cleanup_image():
            rmi.append(lab._INT.depth)              # inside cleanup_scope
            return True

        def prepare(*args, **kwargs):
            return "localhost/x:1", cleanup_image

        def container_step(*args, **kwargs):
            lab.request_interrupt(signal.SIGTERM)
            lab.check_interrupt()

        with mock.patch.object(lab, "prepare_container_image", prepare), \
                mock.patch.object(lab, "probe_container_guest",
                                  lambda *a, **k: {"kernel": None, "os_release_id": "debian",
                                                   "version_id": "13"}), \
                mock.patch.object(lab, "run_container_step", container_step):
            with self.assertRaises(lab.Interrupted):
                self.go(step_toml(kind="container", target="deb13"), name="deb13",
                        family="debian", release="debian13", image="deb13-oci")
        self.assertEqual(rmi, [1])

    def test_spawn_failure_is_stop_host(self):
        with mock.patch.object(lab, "SPAWN", side_effect=OSError(2, "No such file")):
            out = self.go(step_toml(), kind="registered")
        self.assertEqual(out.stop, "host")
        self.assertIn("cannot start qemu-system-x86_64", out.stop_reason)
        self.assertTrue(out.stop_reason.startswith("STOP host: "))
        self.assertEqual(out.pairs[0].outcome, "skipped")
        self.assert_cleaned()

    def test_boot_failure_fails_every_pair_of_the_target(self):
        with mock.patch.object(lab, "wait_ready",
                               side_effect=lab.LabError(1, "vm x: ssh did not answer",
                                                        "environment")):
            out = self.go(step_toml(), step_toml(family="rhel9", kernel="true",
                                                 command="cat /proc/sys/kernel/core_pattern",
                                                 checks=CORE_CHECK.format(table="row")))
        self.assertEqual([(p.outcome, p.cls) for p in out.pairs],
                         [("fail", "environment")] * 2)
        self.assert_cleaned()

    def test_bad_session_id_and_loader_errors(self):
        self.card()
        path = self.write(step_toml())
        self.assertEqual(self.code(lab.run_scenario, path, "today").code, 2)
        path.write_text("schema = 2\n")
        self.assertEqual(self.code(lab.run_scenario, path, SESSION).code, 2)
        self.assert_nothing_started()


SESSION_TOKEN = "1f3a9c02"
SID = "20261206-" + SESSION_TOKEN
PASS_RUN = "20261206-3fa9c1d2"
APPROVAL_ITEM = "package:rhel:pciutils"


class GuestIdentityTest(unittest.TestCase):
    """LB1b-6: the os-release cross-check, the probe parser and host.qemu."""

    def test_plausible_identities_pass(self):
        for release, os_id, version in (
                ("rhel9", "almalinux", "9.4"), ("rhel9", "rocky", "9.5"),
                ("rhel8", "rhel", "8.10"), ("rhel10", "centos", "10"), ("rhel9", "ol", "9.4"),
                ("sles15sp6", "opensuse-leap", "15.6"), ("sles15sp7", "sles", "15.7"),
                ("sles16", "sles", "16.0"), ("sles16", "sled", "16"),
                ("debian13", "debian", "13"), ("debian12", "debian", "12"),
                ("ubuntu2404", "ubuntu", "24.04"), ("ubuntu2204", "ubuntu", "22.04")):
            with self.subTest(release=release, os_id=os_id, version=version):
                self.assertIsNone(lab.identity_problem(release, os_id, version))

    def test_implausible_identities_fail(self):
        for release, os_id, version in (
                ("debian13", "debian", "12"), ("debian13", "almalinux", "13"),
                ("rhel9", "almalinux", "8.10"), ("rhel9", "debian", "9"),
                ("rhel9", "almalinux", "9x"), ("sles15sp6", "opensuse-leap", "15.5"),
                ("sles15sp6", "sles", "15"), ("sles16", "sles", "15.7"),
                ("ubuntu2404", "ubuntu", "24.10"), ("ubuntu2404", "ubuntu", "24"),
                ("rhel9", "fedora", "9")):
            with self.subTest(release=release, os_id=os_id, version=version):
                self.assertEqual(lab.identity_problem(release, os_id, version),
                                 f"image does not match declared release: {release} vs "
                                 f"{os_id} {version}")

    def test_null_values_skip_the_check(self):
        self.assertIsNone(lab.identity_problem("debian13", None, "12"))
        self.assertIsNone(lab.identity_problem("debian13", None, None))
        self.assertIsNone(lab.identity_problem("debian13", "debian", None))
        self.assertIsNotNone(lab.identity_problem("debian13", "rocky", None))

    def test_tables_are_module_constants(self):
        self.assertEqual(set(lab.FAMILY_OS_IDS), set(lib.FAMILIES))
        for release in lib.RELEASES:
            self.assertTrue(any(p.match(release) for p, _r, _t in lab.RELEASE_VERSION_RULES),
                            release)

    def test_probe_values_are_matched_strictly(self):
        pats = (lab.GUEST_KERNEL_RE, lab.GUEST_ID_RE, lab.GUEST_VERSION_RE)
        self.assertEqual(lab._probe_values(b"6.12.48+deb13-amd64\ndebian\n13\n", pats),
                         ["6.12.48+deb13-amd64", "debian", "13"])
        self.assertEqual(lab._probe_values(b"6.1 x\nDebian\n13 \n", pats), [None, None, None])
        self.assertEqual(lab._probe_values(b"k$(id)\nde;bian\n", pats), [None, None, None])
        self.assertEqual(lab._probe_values(b"6.1\n" + b"a" * 41 + b"\n1\n", pats),
                         ["6.1", None, "1"])
        self.assertEqual(lab._probe_values(b"", pats), [None, None, None])
        self.assertEqual(lab._probe_values(b"6.1\r\ndebian\r\n13\r\n", pats),
                         [None, None, None])

    def test_qemu_version_is_parsed_strictly(self):
        good = {b"QEMU emulator version 9.2.0\n": "9.2.0",
                b"QEMU emulator version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1)\nCopyright\n":
                    "8.2.2",
                b"QEMU emulator version 10.1.3 (qemu-10.1.3-1.1)\n": "10.1.3"}
        for out, want in good.items():
            self.assertEqual(lab.parse_qemu_version(out), want)
        for out in (b"", b"QEMU emulator version 9.2\n", b"qemu emulator version 9.2.0\n",
                    b"QEMU emulator version 9.2.0-rc1\n", b" QEMU emulator version 9.2.0\n",
                    b"QEMU emulator version 9.2.0 junk\n",
                    b"Copyright\nQEMU emulator version 9.2.0\n"):
            with self.subTest(out=out):
                self.assertIsNone(lab.parse_qemu_version(out))

    def test_host_qemu_version_runs_once_and_caches_null(self):
        calls = []

        def run(argv, timeout=None, input=None, env=None, max_bytes=None):
            calls.append(list(argv))
            raise OSError("no qemu")
        guard = object()
        with mock.patch.object(lab, "_QEMU_VERSION", lab._UNSET), \
                mock.patch.object(lab, "RUN", run), \
                mock.patch.object(lab, "qemu_version_argv",
                                  lambda g: ["qemu-system-x86_64", "--version"]):
            self.assertIsNone(lab.host_qemu_version(guard))
            self.assertIsNone(lab.host_qemu_version(guard))
        self.assertEqual(calls, [["qemu-system-x86_64", "--version"]])


class RunLoopCase(ProtCase):
    """LB1-5b: the stubs and helpers of the `run` loop tests. run_scenario
    and destroy_stale are scripted stubs: no process, no socket, no signal,
    no file outside the temporary root."""

    def setUp(self):
        super().setUp()
        self.clock = [T0]
        self.calls, self.events, self.script = [], [], {}
        self.stale_calls = 0

        def scenario_stub(path, session_id, root=None, cards_dir=None, results_dir=None):
            name = Path(path).stem
            self.calls.append(name)
            self.events.append(("scenario", name))
            self.assertRegex(session_id, r"^20261206-[0-9a-f]{8}$")
            self.assertEqual(Path(root), self.root)
            action = self.script[name]
            self.clock[0] += datetime.timedelta(seconds=60)
            return action(Path(path))

        def stale_stub(root=None):
            self.stale_calls += 1
            self.events.append(("stale",))
            return lab.StaleResult(["no stale vm dirs"], False)

        patches = [mock.patch.object(lab, "run_scenario", scenario_stub),
                   mock.patch.object(lab, "destroy_stale", stale_stub),
                   mock.patch.object(lab, "NOW", lambda: self.clock[0]),
                   mock.patch.object(lab, "SESSION_TOKEN", lambda: SESSION_TOKEN)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    # helpers

    def scen(self, name, topic="packages", alternatives=None):
        path = self.paths.lab / "scenarios" / topic / f"{name}.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "schema = 1\n"
        if alternatives:
            text += f'alternatives = "{alternatives}"\n'
        path.write_text(text, encoding="utf-8")
        return path

    @staticmethod
    def pair(number, outcome, cls=None, reason="", positive=True, target="alma9"):
        step = {"kind": "container",
                "check": [{"form": "regex" if positive else "exit_code"}]}
        pair = lab.PairResult(step, {}, "command", number - 1, number, target)
        if outcome in ("pass", "no-check"):
            pair.outcome, pair.run_id, pair.written = outcome, PASS_RUN, Path("x")
        elif outcome == "fail":
            pair.fail(cls, reason)
        else:
            pair.skip(reason or "not run")
        return pair

    def outcome(self, path, card, pairs, stop=None, reason="", item=None):
        out = lab.ScenarioOutcome(path, card, pairs, T0)
        if stop:
            out.set_stop(stop, reason, item)
        out.elapsed_s = 60
        return out

    def passing(self, card="aaa-card"):
        return lambda path: self.outcome(path, card, [self.pair(2, "pass", target="deb13")])

    def failing(self, card="ccc-card"):
        return lambda path: self.outcome(path, card, [self.pair(
            1, "fail", "scenario bug", "check regex did not match")])

    def approval(self, card="bbb-card"):
        def act(path):
            label = path.relative_to(self.root).as_posix()
            lab.append_line(self.paths.requests, f"request  {APPROVAL_ITEM}  2026-12-06  "
                                                 f"{label}  -  add a row with approved no")
            return self.outcome(path, card, [self.pair(1, "skipped", positive=False)],
                                "approval", f"STOP  {label}  needs approval: {APPROVAL_ITEM}",
                                APPROVAL_ITEM)
        return act

    def host(self, card="ddd-card"):
        return lambda path: self.outcome(path, card, [self.pair(1, "skipped")], "host",
                                         "STOP host: qemu-system-x86_64 cannot start")

    def run_lab(self, *paths, max_hours=8, all_scenarios=False, apply=False):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code, session = lab.run([str(p) for p in paths], all_scenarios, max_hours,
                                    root=self.root, apply=apply)
        return code, session, out.getvalue()

    def session_file(self, sid=SID):
        return self.paths.sessions / f"{sid}.json"

    def report_file(self, sid=SID):
        return self.paths.reports / f"{sid}.md"

    def failed_section(self, text):
        return [l for l in text.splitlines() if l.startswith(("FAIL", "STOP host",
                                                              "STOP budget", "STOP protected"))]


class RunLoopTest(RunLoopCase):
    """LB1-5b: the `run` loop, its stops and exit, the session file and
    `report`."""

    GOLDEN = (
        "lab report 2026-12-06 session 20261206-1f3a9c02\n"
        "PASS  aaa-card row 2 deb13 run 20261206-3fa9c1d2\n"
        "STOP  dev/lab/scenarios/packages/bbb-card.toml  needs approval: "
        "package:rhel:pciutils  answer with: approved  package:rhel:pciutils  <date>\n"
        "  alternatives: use the container target instead\n"
        "request  package:rhel:pciutils  2026-12-06  dev/lab/scenarios/packages/bbb-card.toml"
        "  -  add a row with approved no\n"
        "ASSESS rows_with_check=1 rows_without_check=1 tag_drops=0 elapsed_s=120\n"
        "--- lab: ran 1, pass 1, fail 0 (scenario bug 0, card disagreement 0, "
        "environment 0, refused 0), needs approval 1, tags written 0\n")

    def test_pass_and_approval_golden_report(self):
        self.paths.requests.write_text("request  image:old  2026-12-01  x.toml  -\n")
        a = self.scen("aaa-card")
        b = self.scen("bbb-card", alternatives="use the container target instead")
        self.script = {"aaa-card": self.passing(), "bbb-card": self.approval()}
        code, session, out = self.run_lab(a, b)
        self.assertEqual(code, 4)
        self.assertEqual(out, self.GOLDEN)
        self.assertEqual(self.report_file().read_text(), self.GOLDEN)
        self.assertNotIn("image:old", out)
        self.assertEqual(stat.S_IMODE(self.session_file().stat().st_mode), 0o600)
        data = json.loads(self.session_file().read_text())
        self.assertEqual(data["schema"], 1)
        self.assertEqual(data["session"], SID)
        self.assertEqual(data["scenarios"], ["dev/lab/scenarios/packages/aaa-card.toml",
                                             "dev/lab/scenarios/packages/bbb-card.toml"])
        self.assertEqual(data["started"], "2026-12-06T01:12:09Z")
        self.assertEqual(data["finished"], "2026-12-06T01:14:09Z")
        self.assertEqual(data["host"]["kernel"], lib.printable(os.uname().release))
        self.assertIsNone(data["stop"])
        self.assertEqual(data["tags"], [])
        self.assertEqual(data["tag_drops"], 0)
        self.assertEqual(len(data["requests"]), 1)
        self.assertEqual([o["stop"] for o in data["outcomes"]], [None, "approval"])
        self.assertEqual(data["outcomes"][1]["stop_item"], APPROVAL_ITEM)
        self.assertEqual(data["outcomes"][0]["pairs"][0]["run_id"], PASS_RUN)

    def test_scenario_failure_only_exit_1(self):
        c = self.scen("ccc-card")
        self.script = {"ccc-card": self.failing()}
        code, _session, out = self.run_lab(c)
        self.assertEqual(code, 1)
        self.assertIn("FAIL  ccc-card row 1 alma9  class scenario bug  check regex did "
                      "not match\n", out)
        self.assertIn("fail 1 (scenario bug 1,", out)

    def test_bad_scenario_is_recorded_and_the_run_goes_on(self):
        c, a = self.scen("ccc-card"), self.scen("aaa-card")

        def bad(path):
            raise lab.LabError(2, "x.toml: unknown key")
        self.script = {"ccc-card": bad, "aaa-card": self.passing()}
        code, _session, out = self.run_lab(c, a)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, ["ccc-card", "aaa-card"])
        self.assertIn("FAIL  dev/lab/scenarios/packages/ccc-card.toml  class scenario bug  "
                      "x.toml: unknown key\n", out)

    def test_host_stop_ends_the_run(self):
        d, a = self.scen("ddd-card"), self.scen("aaa-card")
        self.script = {"ddd-card": self.host(), "aaa-card": self.passing()}
        code, session, out = self.run_lab(d, a)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, ["ddd-card"])
        self.assertEqual(session["stop"]["kind"], "host")
        self.assertEqual(self.failed_section(out)[0],
                         "STOP host: qemu-system-x86_64 cannot start")
        self.assertEqual(self.report_file().read_text(), out)

    def test_budget_stop_free_disk(self):
        a, b = self.scen("aaa-card"), self.scen("bbb-card")
        free = iter([100 * GIB, 1 * GIB])
        self.script = {"aaa-card": self.passing(), "bbb-card": self.passing()}
        with mock.patch.object(lab, "FREE_BYTES", lambda path: next(free)):
            code, session, out = self.run_lab(a, b)
        self.assertEqual(code, 3)
        self.assertEqual(self.calls, ["aaa-card"])
        self.assertTrue(self.failed_section(out)[0].startswith("STOP budget: free disk"))
        self.assertTrue(self.report_file().exists())

    def test_budget_stop_max_hours(self):
        a, b = self.scen("aaa-card"), self.scen("bbb-card")

        def slow(path):
            self.clock[0] += datetime.timedelta(hours=2)
            return self.passing()(path)
        self.script = {"aaa-card": slow, "bbb-card": self.passing()}
        code, session, out = self.run_lab(a, b, max_hours=1)
        self.assertEqual(code, 3)
        self.assertEqual(self.calls, ["aaa-card"])
        self.assertTrue(self.failed_section(out)[0].startswith("STOP budget: max hours"))

    def test_budget_stop_cache_over_cap_after_cleanup(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        cleaned = []

        def enforce(root=None, at_end=False, reserve=0):
            cleaned.append(root)
            raise lab.BudgetStop("budget: dev/cache/lab/ is over its cap")
        with mock.patch.object(lab, "DIR_BYTES", lambda path: 21 * GIB), \
                mock.patch.object(lab, "enforce_cache_cap", enforce):
            code, _session, out = self.run_lab(a)
        self.assertEqual(code, 3)
        self.assertEqual(self.calls, [])
        self.assertEqual(len(cleaned), 1)
        self.assertIn("STOP budget: dev/cache/lab/ is over its cap\n", out)

    def test_protected_stop_from_run_scenario(self):
        c, p, a = self.scen("ccc-card"), self.scen("ppp-card"), self.scen("aaa-card")

        def protected(path):
            raise lab.ProtectedStop("dev/cache/lab/bases/x.qcow2", "snapshot")
        self.script = {"ccc-card": self.failing(), "ppp-card": protected,
                       "aaa-card": self.passing()}
        code, session, out = self.run_lab(c, p, a)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, ["ccc-card", "ppp-card"])
        failed = self.failed_section(out)
        self.assertEqual(failed[0], "STOP protected: dev/cache/lab/bases/x.qcow2 snapshot")
        self.assertTrue(failed[1].startswith("FAIL  ccc-card"))
        self.assertEqual(self.report_file().read_text(), out)

    def test_protected_stop_from_open_guard(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}

        def guard(paths=None, root=None):
            raise lab.ProtectedStop("dev/cache/lab/bases/x.qcow2", "registry")
        with mock.patch.object(lab, "open_guard", guard):
            code, session, out = self.run_lab(a)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, [])
        self.assertEqual(session["stop"]["kind"], "protected")
        self.assertEqual(self.failed_section(out)[0],
                         "STOP protected: dev/cache/lab/bases/x.qcow2 registry")

    def test_exit_precedence(self):
        fail = {"stop": None, "error": None, "pairs": [{"outcome": "fail"}]}
        ok = {"stop": None, "error": None, "pairs": [{"outcome": "pass"}]}
        appr = {"stop": "approval", "error": None, "pairs": []}
        bad = {"stop": None, "error": {"class": "scenario bug"}, "pairs": []}
        cases = [
            ({"kind": "budget"}, [appr, fail], 3),
            ({"kind": "host"}, [appr, fail], 1),
            ({"kind": "protected"}, [appr], 1),
            (None, [fail, appr, ok], 4),
            (None, [ok, fail], 1),
            (None, [bad], 1),
            (None, [ok], 0),
            (None, [], 0),
        ]
        for stop, records, code in cases:
            with self.subTest(stop=stop, code=code):
                self.assertEqual(lab.run_exit({"stop": stop, "outcomes": records}), code)

    def test_usage_errors_are_exit_2_before_anything(self):
        a = self.scen("aaa-card")
        outside = self.root / "outside.toml"
        outside.write_text("schema = 1\n")
        self.script = {"aaa-card": self.approval()}
        for argv in (["run"], ["run", "--all", str(a)], ["run", str(outside)],
                     ["run", str(self.root / "dev/lab/scenarios/packages/none.toml")],
                     ["run", str(a), str(a)], ["run", str(a), "--max-hours", "0"],
                     ["run", str(a), "--max-hours", "nan"], ["report", "not-a-session"]):
            with self.subTest(argv=argv):
                code, _out, err = self.main(*argv)
                self.assertEqual(code, 2, err)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.stale_calls, 0)
        self.assertFalse(self.paths.sessions.exists())

    def test_main_wiring_and_help(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        code, out, _err = self.main("run", str(a))
        self.assertEqual(code, 0)
        self.assertIn("PASS  aaa-card row 2 deb13", out)
        code, out2, _err = self.main("report")
        self.assertEqual((code, out2), (0, out))
        for verb in ("run", "report"):
            with self.subTest(verb=verb):
                code, out, _err = self.main(verb, "--help")
                self.assertEqual(code, 0)
                self.assertIn(verb, out)

    def test_session_file_updated_after_each_scenario(self):
        a, b, c = self.scen("aaa-card"), self.scen("bbb-card"), self.scen("ccc-card")
        seen = []

        def peek(action):
            def act(path):
                data = json.loads(self.session_file().read_text())
                seen.append(len(data["outcomes"]))
                return action(path)
            return act
        self.script = {"aaa-card": peek(self.passing()), "bbb-card": peek(self.failing()),
                       "ccc-card": peek(self.passing())}
        self.run_lab(a, b, c)
        self.assertEqual(seen, [0, 1, 2])
        self.assertFalse(any(p.name.endswith(".tmp") for p in self.paths.sessions.iterdir()))

    def test_crash_leaves_earlier_scenarios_on_disk(self):
        a, b = self.scen("aaa-card"), self.scen("bbb-card")

        def crash(path):
            raise RuntimeError("bug in the loop")
        self.script = {"aaa-card": self.passing(), "bbb-card": crash}
        with self.assertRaises(RuntimeError):
            self.run_lab(a, b)
        data = json.loads(self.session_file().read_text())
        self.assertEqual([o["card"] for o in data["outcomes"]], ["aaa-card"])
        self.assertIsNone(data["finished"])

    def test_all_order_and_path_restriction(self):
        self.scen("zzz-card", topic="b-topic")
        self.scen("yyy-card", topic="a-topic")
        self.scen("xxx-card", topic="b-topic")
        (self.paths.lab / "scenarios" / "a-topic" / "notes.txt").write_text("x")
        self.script = {n: self.passing(n) for n in ("xxx-card", "yyy-card", "zzz-card")}
        code, session, _out = self.run_lab(all_scenarios=True)
        self.assertEqual(code, 0)
        self.assertEqual(self.calls, ["yyy-card", "xxx-card", "zzz-card"])
        outside = self.root / "elsewhere.toml"
        outside.write_text("schema = 1\n")
        os.symlink(outside, self.paths.lab / "scenarios" / "a-topic" / "link.toml")
        with self.assertRaises(lab.LabError) as ctx:
            self.run_lab(all_scenarios=True)
        self.assertEqual(ctx.exception.code, 2)
        self.assertEqual(len(self.calls), 3)

    def test_destroy_stale_runs_once_first(self):
        a, b = self.scen("aaa-card"), self.scen("bbb-card")
        self.script = {"aaa-card": self.passing(), "bbb-card": self.passing()}
        _code, session, _out = self.run_lab(a, b)
        self.assertEqual(self.events, [("stale",), ("scenario", "aaa-card"),
                                       ("scenario", "bbb-card")])
        self.assertEqual(session["stale"], ["no stale vm dirs"])

    def test_report_is_deterministic_and_rewrites_its_file(self):
        a = self.scen("aaa-card")
        b = self.scen("bbb-card", alternatives="use the container target instead")
        self.script = {"aaa-card": self.passing(), "bbb-card": self.approval()}
        _code, _session, out = self.run_lab(a, b)
        first, second = lab.report(SID, root=self.root), lab.report(SID, root=self.root)
        self.assertEqual(first, second)
        self.assertEqual(first, out)
        self.assertEqual(self.report_file().read_text(), first)
        session = json.loads(self.session_file().read_text())
        self.assertEqual(lab.render_report(session), lab.render_report(session))

    def test_report_without_argument_picks_the_newest(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        self.run_lab(a)
        with mock.patch.object(lab, "SESSION_TOKEN", lambda: "00000000"):
            self.run_lab(a)
        older, newer = self.session_file(), self.session_file("20261206-00000000")
        os.utime(older, ns=(1, 1))
        self.assertIn("session 20261206-00000000", lab.report(root=self.root))
        os.utime(newer, ns=(1, 1))
        os.utime(older, ns=(2, 2))
        self.assertIn(f"session {SID}", lab.report(root=self.root))

    def test_symlinked_session_or_report_is_refused(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        self.run_lab(a)
        victim = self.root / "victim.txt"
        victim.write_text("keep\n")
        self.report_file().unlink()
        os.symlink(victim, self.report_file())
        with self.assertRaises(lab.LabError) as ctx:
            lab.report(SID, root=self.root)
        self.assertEqual(ctx.exception.code, 1)
        self.assertEqual(victim.read_text(), "keep\n")
        moved = self.root / "real-session.json"
        os.replace(self.session_file(), moved)
        os.symlink(moved, self.session_file())
        with self.assertRaises(lab.LabError) as ctx:
            lab.load_session(self.paths, SID)
        self.assertEqual(ctx.exception.code, 1)
        with self.assertRaises(lab.LabError) as ctx:
            lab.report(root=self.root)        # the link is never the newest session
        self.assertEqual(ctx.exception.code, 2)

    def test_symlinked_sessions_dir_is_refused(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        self.paths.cache.mkdir(parents=True, exist_ok=True)
        os.symlink(elsewhere, self.paths.sessions)
        with self.assertRaises(lab.LabError) as ctx:
            self.run_lab(a)
        self.assertEqual(ctx.exception.code, 1)
        self.assertEqual(list(elsewhere.iterdir()), [])
        self.assertEqual(self.calls, [])

    def test_guest_and_card_text_is_printable(self):
        a = self.scen("aaa-card", alternatives="alt\\u001b[31m text")

        def dirty(path):
            pair = self.pair(1, "fail", "card disagreement", "x")
            pair.reason = "guest \x1b[31msaid\x07 this"
            out = self.outcome(path, "aaa\x1bcard", [pair], "approval",
                               "STOP  x  needs approval: item\x1b", "item\x1b")
            out.notes = ["note \x1b[0m end"]
            return out
        self.script = {"aaa-card": dirty}
        _code, _session, out = self.run_lab(a)
        data = json.loads(self.session_file().read_text())

        def strings(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, dict):
                for item in value.values():
                    yield from strings(item)
            elif isinstance(value, list):
                for item in value:
                    yield from strings(item)
        for text in list(strings(data)) + [out, self.report_file().read_text()]:
            self.assertNotIn("\x1b", text)
            self.assertNotIn("\x07", text)
        self.assertIn("guest  [31msaid  this", out)
        self.assertIn("alternatives: alt [31m text", out)


# --- LB1-5c: apply, record, verify --bases, end-of-run cleanup

APPLY_SID = "20261206-0a0b0c0d"
DEB_RELEASE = ("debian13", "debian", "deb13")
THREE = (("rhel9", "rhel", "alma9"), ("sles15sp7", "sles", "leap"), DEB_RELEASE)


def _validator():
    import importlib
    return importlib.import_module("validate")


class ApplyCase(LabFilesCase):
    def setUp(self):
        super().setUp()
        patches = [mock.patch.object(subprocess, "Popen", side_effect=AssertionError("Popen")),
                   mock.patch.object(socket, "socket", side_effect=AssertionError("socket"))]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def card(self, *args, **kwargs):
        """The LabCase card with two symptoms, so the validator passes it."""
        card = super().card(*args, **kwargs)
        card.path.write_text(card.text.replace("symptoms: [x]\n", "symptoms: [x, y]\n"))
        return lib.load_card(card.path)

    def res(self, card, index, release, family, name, started=T0, **changes):
        row = lab.card_rows(card)[index]
        result = self.result(card=card, card_row=row, release=release, family=family,
                             name=name, started=started, stand_in=False)
        result.update(changes)
        lab.write_result(result, self.results)
        return result["run_id"]

    def apply(self, *cards, dry_run=False, refresh=False, session=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return lab.apply_cards(cards, dry_run, refresh, session, self.cards,
                                   self.results, self.root)

    def validate(self, card_path):
        validate = _validator()
        rep = validate.Report()
        card = lib.load_card(card_path)
        with mock.patch.object(validate, "LAB_RESULTS", self.results):
            validate.check_card(rep, card, {card.id, "other-card"})
        return rep

    def assert_valid(self, card_path):
        rep = self.validate(card_path)
        self.assertEqual(rep.errors, [])
        self.assertEqual([w for w in rep.warnings
                          if "lab_record" in w or "`lab`" in w], [])

    def assert_only_tag_bytes_changed(self, old, new):
        """Every line except Verified cells, `verified:` and `lab_record:` is
        byte-identical, in the same order."""
        def strip(text):
            return [l for l in text.split("\n")
                    if not l.startswith(("verified:", "lab_record:"))]
        old_lines, new_lines = strip(old), strip(new)
        self.assertEqual(len(old_lines), len(new_lines))
        for a, b in zip(old_lines, new_lines):
            if a != b:
                self.assertTrue(a.startswith("| ") and b.startswith("| "), (a, b))
                self.assertEqual(a.rsplit("|", 2)[0], b.rsplit("|", 2)[0])
        self.assertEqual(old.endswith("\n"), new.endswith("\n"))

    def fm(self, path):
        return lib.load_card(Path(path)).fm

    def make_session(self):
        session = {"schema": lab.SESSION_SCHEMA, "session": APPLY_SID,
                   "started": "2026-12-06T01:12:09Z", "finished": "2026-12-06T02:00:00Z",
                   "host": {"kernel": "k", "tool": lab.TOOL_VERSION}, "max_hours": 8,
                   "scenarios": [], "stale": [], "outcomes": [], "stop": None,
                   "requests": [], "tags": [], "tag_drops": 0, "elapsed_s": 10}
        lab.write_session(self.paths, session, create=True)
        return session


class ApplyTest(ApplyCase):
    def test_all_row_three_families_becomes_lab(self):
        card = self.card()
        old = card.path.read_text()
        ids = sorted(self.res(card, 0, *t) for t in THREE)
        code, lines = self.apply("test-card")
        self.assertEqual(code, 0)
        self.assertIn("TAGS  test-card row 1 man -> lab", lines)
        new = card.path.read_text()
        fm = self.fm(card.path)
        self.assertEqual(fm["lab_record"], ids)
        self.assertIn(f"lab_record: [{', '.join(ids)}]\n---\n", new)
        self.assertEqual(fm["updated"], "2026-12-01")
        self.assertEqual(fm["verified"], "unverified")
        self.assertEqual(lab.card_rows(lib.load_card(card.path))[0]["tag"], "lab")
        self.assert_only_tag_bytes_changed(old, new)
        self.assert_valid(card.path)
        # A second apply changes nothing.
        code, lines = self.apply("test-card")
        self.assertEqual(card.path.read_bytes(), new.encode())
        self.assertFalse(any(l.startswith("TAGS") for l in lines))

    def test_all_row_two_families_changes_nothing(self):
        card = self.card()
        old = card.path.read_bytes()
        self.res(card, 0, *THREE[0])
        self.res(card, 0, *THREE[2])
        code, lines = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(card.path.read_bytes(), old)
        self.assertFalse(any(l.startswith("TAGS") for l in lines))
        # With sles added (no CARD argument: found through the results) it tags.
        self.res(card, 0, *THREE[1])
        code, lines = self.apply()
        self.assertIn("TAGS  test-card row 1 man -> lab", lines)
        self.assertEqual(len(self.fm(card.path)["lab_record"]), 3)

    def test_family_row_and_verified_recomputed(self):
        card = self.card(tag3="man")
        old = card.path.read_text()
        run_id = self.res(card, 1, *DEB_RELEASE)
        code, lines = self.apply("test-card")
        self.assertEqual(lines[0], "TAGS  test-card row 2 unverified -> lab")
        fm = self.fm(card.path)
        self.assertEqual((fm["lab_record"], fm["verified"]), ([run_id], "man"))
        self.assert_only_tag_bytes_changed(old, card.path.read_text())
        self.assert_valid(card.path)

    def test_verified_recomputed_per_subject_tool(self):
        # ADR 0015: with `tool: rpm`, the `dpkg` helper row and the `cat`
        # helper row leave the subject value, so `verified` is the `man` of the
        # single rpm row, not the `unverified` of the helpers.
        card = self.card()
        card.path.write_text(card.text.replace("tools: [rpm]\n",
                                               "tools: [rpm]\ntool: rpm\n", 1))
        card = lib.load_card(card.path)
        old = card.path.read_text()
        run_id = self.res(card, 1, *DEB_RELEASE)
        code, lines = self.apply("test-card")
        self.assertEqual(lines[0], "TAGS  test-card row 2 unverified -> lab")
        fm = self.fm(card.path)
        self.assertEqual((fm["lab_record"], fm["verified"]), ([run_id], "man"))
        self.assert_only_tag_bytes_changed(old, card.path.read_text())
        self.assert_valid(card.path)

    def test_results_that_never_tag(self):
        cases = {
            "injected": {"fixture": "injected", "tag_eligible": False},
            "claim": {"goal": "claim", "claim": {"statement": "x", "sha256": "c" * 64},
                      "tag_eligible": False},
            "not eligible": {"tag_eligible": False},
            "failed": {"tag_eligible": False, "outcome": "fail", "class": "scenario bug"},
        }
        for name, changes in cases.items():
            with self.subTest(name=name):
                shutil.rmtree(self.results, ignore_errors=True)
                card = self.card()
                old = card.path.read_bytes()
                self.res(card, 1, *DEB_RELEASE, **changes)
                code, lines = self.apply("test-card")
                self.assertEqual(code, 0)
                self.assertEqual(card.path.read_bytes(), old)
                self.assertFalse(any(l.startswith("TAGS") for l in lines))
                skipped = "SKIP  test-card row 2  skipped injected" in lines
                self.assertEqual(skipped, name == "injected")

    def test_injected_newer_does_not_hide_a_natural_result(self):
        card = self.card()
        natural = self.res(card, 1, *DEB_RELEASE)
        self.res(card, 1, *DEB_RELEASE, started=T1, fixture="injected", tag_eligible=False)
        code, lines = self.apply("test-card")
        self.assertIn("TAGS  test-card row 2 unverified -> lab", lines)
        self.assertEqual(self.fm(card.path)["lab_record"], [natural])
        self.assert_valid(card.path)

    def test_injected_skip_line_from_results_that_are_not_eligible(self):
        skip = "SKIP  test-card row 2  skipped injected"
        tag = "TAGS  test-card row 2 unverified -> lab"
        # A passing injected result (tag_eligible false) gives SKIP, never a tag.
        card = self.card()
        old = card.path.read_bytes()
        self.res(card, 1, *DEB_RELEASE, fixture="injected", tag_eligible=False)
        code, lines = self.apply("test-card")
        self.assertEqual(code, 0)
        self.assertIn(skip, lines)
        self.assertNotIn(tag, lines)
        self.assertEqual(card.path.read_bytes(), old)
        # A natural eligible result for the same row in addition: tag, no SKIP.
        natural = self.res(card, 1, *DEB_RELEASE, started=T1)
        code, lines = self.apply("test-card")
        self.assertIn(tag, lines)
        self.assertNotIn(skip, lines)
        self.assertEqual(self.fm(card.path)["lab_record"], [natural])
        self.assert_valid(card.path)
        # A claim result alone never gives either line.
        shutil.rmtree(self.results, ignore_errors=True)
        card = self.card()
        old = card.path.read_bytes()
        self.res(card, 1, *DEB_RELEASE, goal="claim", tag_eligible=False,
                 claim={"statement": "x", "sha256": "c" * 64})
        code, lines = self.apply("test-card")
        self.assertEqual(code, 0)
        self.assertNotIn(skip, lines)
        self.assertNotIn(tag, lines)
        self.assertEqual(card.path.read_bytes(), old)

    def test_size_skip(self):
        card = self.card()
        base = card.path.read_text()
        filler = "- " + "x" * 10
        text = base.replace("- if x -> y.\n", "- if x -> y.\n" + filler + "\n")
        while lib.tokens(text) < 695:
            filler += "x"
            text = base.replace("- if x -> y.\n", "- if x -> y.\n" + filler + "\n")
        card.path.write_text(text)
        old = card.path.read_bytes()
        for t in THREE:
            self.res(lib.load_card(card.path), 0, *t)
        code, lines = self.apply("test-card")
        self.assertEqual(code, 0)
        self.assertEqual(card.path.read_bytes(), old)
        self.assertTrue(any(l.startswith("SKIP  test-card  skipped size") for l in lines))
        self.assertFalse(any(l.startswith("TAGS") for l in lines))

    def test_dry_run_writes_nothing(self):
        card = self.card()
        self.make_session()
        session_before = (self.paths.sessions / f"{APPLY_SID}.json").read_bytes()
        old = card.path.read_bytes()
        self.res(card, 1, *DEB_RELEASE)
        before = sorted(p.name for p in card.path.parent.iterdir())
        code, lines = self.apply("test-card", dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("TAGS  test-card row 2 unverified -> lab", lines)
        self.assertIn("dry run, nothing written", lines[-1])
        self.assertEqual(card.path.read_bytes(), old)
        self.assertEqual(sorted(p.name for p in card.path.parent.iterdir()), before)
        self.assertEqual((self.paths.sessions / f"{APPLY_SID}.json").read_bytes(),
                         session_before)

    def test_refresh_lowers_prunes_removes_and_never_raises(self):
        card = self.card()
        ids = [self.res(card, 0, *t) for t in THREE]
        deb = self.res(card, 1, *DEB_RELEASE, started=T1)
        self.apply("test-card")
        self.assertEqual(self.fm(card.path)["lab_record"], sorted(ids + [deb]))
        # A changed row 1: plain apply never lowers.
        text = card.path.read_text().replace("`rpm  -qf /bin/sh`", "`rpm -qf /bin/bash`")
        card.path.write_text(text)
        self.assertTrue(self.validate(card.path).errors)
        code, lines = self.apply("test-card")
        self.assertEqual(card.path.read_text(), text)
        self.assertFalse(any(l.startswith("DROP") for l in lines))
        # A result for row 3 exists; --refresh must not raise it.
        self.res(lib.load_card(card.path), 2, "rhel9", "rhel", "alma9")
        old = card.path.read_text()
        code, lines = self.apply("test-card", refresh=True)
        self.assertIn("DROP  test-card row 1 lab -> unverified", lines)
        self.assertFalse(any(l.startswith("TAGS") for l in lines))
        rows = lab.card_rows(lib.load_card(card.path))
        self.assertEqual([r["tag"] for r in rows], ["unverified", "lab", "unverified"])
        fm = self.fm(card.path)
        self.assertEqual(fm["lab_record"], [deb])
        self.assertEqual(fm["verified"], "unverified")
        self.assert_only_tag_bytes_changed(old, card.path.read_text())
        self.assert_valid(card.path)
        # The last lab row loses its result file: the key goes.
        (self.results / f"{deb}.json").unlink()
        code, lines = self.apply(refresh=True)        # no CARD: found by its lab tag
        self.assertIn("DROP  test-card row 2 lab -> unverified", lines)
        new = card.path.read_text()
        self.assertNotIn("lab_record", new)
        self.assertNotIn("| lab |", new)
        self.assert_valid(card.path)

    def test_refresh_prunes_an_unused_id(self):
        card = self.card()
        deb = self.res(card, 1, *DEB_RELEASE)
        other = self.res(card, 0, *THREE[0])
        self.apply("test-card")
        text = card.path.read_text().replace(f"lab_record: [{deb}]",
                                             f"lab_record: [{', '.join(sorted([deb, other]))}]")
        card.path.write_text(text)
        code, lines = self.apply("test-card", refresh=True)
        self.assertIn(f"PRUNE  test-card  run {other} leaves lab_record", lines)
        self.assertEqual(self.fm(card.path)["lab_record"], [deb])
        self.assert_valid(card.path)

    def test_symlinked_card_and_bad_lab_record_are_refused(self):
        card = self.card()
        self.res(card, 1, *DEB_RELEASE)
        real = self.root / "real-card.md"
        os.replace(card.path, real)
        os.symlink(real, card.path)
        before = real.read_bytes()
        code, lines = self.apply("test-card")
        self.assertEqual(code, 1)
        self.assertEqual(real.read_bytes(), before)
        self.assertTrue(card.path.is_symlink())
        card.path.unlink()
        card = self.card()
        card.path.write_text(card.path.read_text().replace(
            "updated: 2026-12-01\n", "updated: 2026-12-01\nlab_record: [bad]\n"))
        before = card.path.read_bytes()
        code, lines = self.apply("test-card")
        self.assertEqual(code, 1)
        self.assertEqual(card.path.read_bytes(), before)
        with self.assertRaises(lab.LabError) as ctx:
            self.apply("no-such-card")
        self.assertEqual(ctx.exception.code, 2)

    def test_tags_reach_the_session_and_the_report(self):
        card = self.card()
        self.make_session()
        self.res(card, 1, *DEB_RELEASE)
        code, out, _err = self.main_apply("test-card")
        self.assertEqual(code, 0)
        self.assertIn("TAGS  test-card row 2 unverified -> lab", out)
        session = lab.load_session(self.paths, APPLY_SID)
        self.assertEqual(session["tags"], ["test-card row 2 unverified -> lab"])
        text = lab.report(APPLY_SID, root=self.root)
        self.assertIn("TAGS  test-card row 2 unverified -> lab\n", text)
        self.assertIn("tags written 1", text)
        for path in self.results.glob("*.json"):
            path.unlink()
        code, out, _err = self.main_apply("--refresh", "--session", APPLY_SID)
        self.assertIn("DROP  test-card row 2 lab -> unverified", out)
        session = lab.load_session(self.paths, APPLY_SID)
        self.assertEqual(session["tag_drops"], 1)
        self.assertIn("tag_drops=1", lab.report(APPLY_SID, root=self.root))

    def main_apply(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lab.main(["apply", "--cards-dir", str(self.cards),
                             "--results-dir", str(self.results), *argv])
        return code, out.getvalue(), err.getvalue()


class RecordTest(ApplyCase):
    ARGS = dict(release="debian13", image_name="debian-13-genericcloud",
                kernel="6.12.48+deb13-amd64", date="2026-12-05",
                note="dpkg -S /bin/sh printed dash: /bin/sh as expected")

    def record(self, tty=(True, True), answer="yes", row=2, **changes):
        args = dict(self.ARGS, **changes)
        ttys = iter(tty)
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            return answer
        with mock.patch.object(lab, "ISATTY", lambda stream: next(ttys)), \
                mock.patch.object(lab, "INPUT", ask), \
                contextlib.redirect_stdout(io.StringIO()):
            path = lab.record("test-card", row, args["release"], args["image_name"],
                              args["kernel"], args["date"], args["note"],
                              cards_dir=self.cards, results_dir=self.results)
        return path, prompts

    def test_refuses_without_terminal_or_yes(self):
        self.card()
        for tty, answer in (((False, True), "yes"), ((True, False), "yes"),
                            ((True, True), "no"), ((True, True), "YES please")):
            with self.subTest(tty=tty, answer=answer):
                with self.assertRaises(lab.LabError) as ctx:
                    self.record(tty=tty, answer=answer)
                self.assertEqual(ctx.exception.code, 1)
                self.assertFalse(self.results.exists() and any(self.results.iterdir()))

    def test_bad_arguments(self):
        self.card(releases="[rhel9, debian13]")
        for changes in ({"release": "fedora40"}, {"release": "sles16"},
                        {"release": "rhel9"}, {"date": "2026-13-01"},
                        {"note": "too short"}, {"row": 9}):
            with self.subTest(changes=changes):
                with self.assertRaises(lab.LabError) as ctx:
                    self.record(**changes)
                self.assertEqual(ctx.exception.code, 2)

    def test_writes_a_hand_result_that_counts(self):
        card = self.card()
        path, prompts = self.record()
        self.assertEqual(len(prompts), 1)
        data = json.loads(path.read_text())
        self.assertEqual(lab.check_result(data), [])
        self.assertEqual(lib.load_lab_result(data["run_id"], self.results)["mode"], "hand")
        self.assertEqual((data["mode"], data["scenario"], data["outcome"],
                          data["tag_eligible"]), ("hand", None, "pass", True))
        self.assertEqual(data["checks"][0]["form"], "note")
        self.assertEqual(data["checks"][0]["spec"], self.ARGS["note"])
        self.assertEqual(data["target"]["family"], "debian")
        self.assertEqual(data["started"], "2026-12-05T00:00:00Z")
        self.assertEqual(data["row"]["fingerprint"], lab.card_rows(card)[1]["fingerprint"])
        # No tag is written by record.
        self.assertEqual(card.path.read_text(), lib.load_card(card.path).text)
        self.assertEqual(lab.card_rows(lib.load_card(card.path))[1]["tag"], "unverified")
        # apply then tags it and the validator accepts the hand result.
        code, lines = self.apply("test-card")
        self.assertIn("TAGS  test-card row 2 unverified -> lab", lines)
        self.assert_valid(card.path)

    def test_never_overwrites(self):
        self.card()
        path, _ = self.record()
        before = path.read_bytes()
        with self.assertRaises(lab.LabError) as ctx:
            self.record()
        self.assertEqual(ctx.exception.code, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_main_record_without_terminal(self):
        self.card()
        err = io.StringIO()
        with mock.patch.object(lab, "ISATTY", lambda stream: False), \
                mock.patch.object(lab, "INPUT", side_effect=AssertionError("asked")), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = lab.main(["record", "test-card", "--row", "2", "--release", "debian13",
                             "--image-name", "x", "--kernel", "k", "--date", "2026-12-05",
                             "--note", self.ARGS["note"], "--results-dir", str(self.results),
                             "--cards-dir", str(self.cards)])
        self.assertEqual(code, 1)
        self.assertIn("terminal", err.getvalue())


class OnlyWriterTest(ProtCase):
    """`apply` is the only code path that opens a card for writing."""

    def test_static_only_apply_calls_write_card(self):
        import ast
        tree = ast.parse((HERE / "lab").read_text(encoding="utf-8"))
        callers = set()
        for func in ast.walk(tree):
            if isinstance(func, ast.FunctionDef):
                for node in ast.walk(func):
                    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                            and node.func.id == "write_card"):
                        callers.add(func.name)
        self.assertEqual(callers, {"apply_cards"})

    def test_every_verb_write_target(self):
        cards = self.root / "cards"
        card_path = cards / "packages" / "test-card.md"
        card_path.parent.mkdir(parents=True)
        card_path.write_text(CARD.format(id="test-card", risk="read-only", confirm="",
                                         releases="[all]", tag3="unverified"))
        results = self.root / "results"
        card = lib.load_card(card_path)
        row = lab.card_rows(card)[1]
        result = self.result(card=card, card_row=row, release="debian13",
                                family="debian", name="deb13", stand_in=False)
        lab.write_result(result, results)
        targets = []
        real_open, real_io_open, real_os_open = open, io.open, os.open
        real_replace, real_rename, real_link = os.replace, os.rename, os.link

        def note(path, dir_fd=None):
            if isinstance(path, int):
                return
            targets.append(os.path.realpath(path) if dir_fd is None else f"fd:{path}")

        def w_open(file, mode="r", *a, **k):
            if any(c in mode for c in "wxa+"):
                note(file)
            return real_io_open(file, mode, *a, **k)

        def w_os_open(path, flags, *a, dir_fd=None, **k):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
                note(path, dir_fd)
            return real_os_open(path, flags, *a, dir_fd=dir_fd, **k)

        def w_move(real):
            def move(src, dst, *a, **k):
                note(dst, k.get("dst_dir_fd"))
                return real(src, dst, *a, **k)
            return move
        verbs = [["doctor"], ["fetch", "x"], ["base", "x", "--protect"], ["up", "x.toml"],
                 ["run", "--all"], ["snapshot", "vm1", "s"], ["revert", "vm1", "s"],
                 ["collect", "vm1"], ["verify", "--all", "--results-dir", str(results),
                                      "--cards-dir", str(cards)],
                 ["verify", "--bases"], ["report"], ["destroy", "--stale"],
                 ["destroy", "vm1"], ["list", "results"],
                 ["record", "test-card", "--row", "2", "--release", "debian13",
                  "--image-name", "x", "--kernel", "k", "--date", "2026-12-05",
                  "--note", "dpkg -S printed the owning package", "--results-dir",
                  str(results), "--cards-dir", str(cards)]]
        stale = lambda root=None: lab.StaleResult([], False)  # noqa: E731
        with mock.patch("builtins.open", w_open), mock.patch.object(io, "open", w_open), \
                mock.patch.object(os, "open", w_os_open), \
                mock.patch.object(os, "replace", w_move(real_replace)), \
                mock.patch.object(os, "rename", w_move(real_rename)), \
                mock.patch.object(os, "link", w_move(real_link)), \
                mock.patch.object(lab, "ISATTY", lambda stream: True), \
                mock.patch.object(lab, "INPUT", lambda prompt: "yes"), \
                mock.patch.object(lab, "destroy_stale", stale):
            for argv in verbs:
                with self.subTest(argv=argv):
                    with contextlib.suppress(Exception):
                        self.main(*argv)
            self.assertFalse([t for t in targets if t.startswith(str(real(cards)))])
            self.assertFalse([t for t in targets if t.endswith(".md") and "cards" in t])
            code, out, _err = self.main("apply", "--cards-dir", str(cards),
                                        "--results-dir", str(results))
        self.assertEqual(code, 0, out)
        self.assertIn(os.path.realpath(card_path), targets)
        self.assertIn("TAGS  test-card row 2 unverified -> lab", out)


class VerifyBasesTest(ProtCase):
    def bases(self):
        code, out, err = self.main("verify", "--bases")
        return code, out + err

    def registered(self):
        base = self.protect_file("sles16.qcow2", kind="registered")
        pristine = self.protect_file("sles16.pristine.qcow2", kind="pristine")
        return base, pristine

    def test_good(self):
        self.protect_file("alma9.qcow2")
        self.registered()
        code, out = self.bases()
        self.assertEqual(code, 0, out)
        self.assertIn("3 protected file(s), 0 problem(s)", out)

    def test_reads_only(self):
        base, pristine = self.registered()
        before = self.tree()
        self.bases()
        self.assertEqual(self.tree(), before)

    def problem(self, change, expect):
        base, pristine = self.registered()
        change(base, pristine)
        code, out = self.bases()
        self.assertEqual(code, 1, out)
        self.assertIn(expect, out)

    def test_missing_file(self):
        self.problem(lambda b, p: b.unlink(), "missing")

    def test_changed_size(self):
        def grow(b, p):
            b.chmod(0o644)
            with open(b, "ab") as handle:
                handle.write(b"x")
            b.chmod(0o444)
        self.problem(grow, "size")

    def test_changed_sha256(self):
        def flip(b, p):
            info = b.stat()
            data = bytearray(b.read_bytes())
            data[0] ^= 1
            b.chmod(0o644)
            with open(b, "r+b") as handle:
                handle.write(bytes(data))
            b.chmod(0o444)
            os.utime(b, ns=(info.st_atime_ns, info.st_mtime_ns))
        self.problem(flip, "sha256 differs")

    def test_writable_base(self):
        self.problem(lambda b, p: b.chmod(0o644), "write bit")

    def test_symlinked_base(self):
        def link(b, p):
            moved = b.with_name("moved.qcow2")
            os.replace(b, moved)
            os.symlink(moved, b)
        self.problem(link, "symbolic link")

    def test_missing_pristine(self):
        self.protect_file("sles16.qcow2", kind="registered")
        code, out = self.bases()
        self.assertEqual(code, 1)
        self.assertIn("pristine copy sles16.pristine.qcow2 missing", out)

    def test_pristine_differs(self):
        self.protect_file("sles16.qcow2", kind="registered")
        self.protect_file("sles16.pristine.qcow2", data=BASE_DATA + b"x", kind="pristine")
        code, out = self.bases()
        self.assertEqual(code, 1)
        self.assertIn("has another sha256", out)


class RunApplyTest(RunLoopCase, ApplyCase):
    """LB1b-7: `run --apply` writes the tags of this session's results
    through apply_cards before the report; without the flag no card byte
    changes. Scripted run_scenario writes real result files."""

    TAG = "TAGS  test-card row 2 unverified -> lab"

    def writes(self, card_id="test-card", index=1, release=DEB_RELEASE):
        def act(path):
            card = lib.load_card(self.cards / "packages" / f"{card_id}.md")
            run_id = self.res(card, index, *release)
            pair = self.pair(index + 1, "pass", target=release[2])
            pair.run_id, pair.written = run_id, self.results / f"{run_id}.json"
            return self.outcome(path, card_id, [pair])
        return act

    def notes_in(self, text):
        return [l for l in text.splitlines() if l.startswith("NOTE  ")]

    def test_apply_writes_tags_for_covered_rows(self):
        card = self.card()
        old = card.path.read_text()
        s = self.scen("test-card")
        self.script = {"test-card": self.writes()}
        code, session, out = self.run_lab(s, apply=True)
        self.assertEqual(code, 0)
        self.assertIn(self.TAG + "\n", out)
        self.assertIn("tag_drops=0", out)
        self.assertTrue(out.endswith("tags written 1\n"), out)
        self.assertEqual(self.notes_in(out), [])
        self.assertEqual(self.report_file().read_text(), out)
        data = json.loads(self.session_file().read_text())
        self.assertEqual(data["tags"], ["test-card row 2 unverified -> lab"])
        self.assertEqual(data["tag_drops"], 0)
        self.assertEqual(session["tags"], data["tags"])
        self.assertEqual(lab.card_rows(lib.load_card(card.path))[1]["tag"], "lab")
        self.assert_only_tag_bytes_changed(old, card.path.read_text())
        self.assert_valid(card.path)
        self.assertEqual(lab.report(SID, root=self.root), out)

    def test_without_apply_no_card_byte_changes(self):
        card = self.card()
        old = card.path.read_bytes()
        s = self.scen("test-card")
        self.script = {"test-card": self.writes()}
        code, session, out = self.run_lab(s)
        self.assertEqual(code, 0)
        self.assertEqual(card.path.read_bytes(), old)
        self.assertTrue(out.endswith("tags written 0\n"), out)
        self.assertNotIn("TAGS", out)
        self.assertEqual(self.notes_in(out), [])
        self.assertEqual(session["tags"], [])

    def test_host_stop_skips_apply(self):
        card = self.card()
        old = card.path.read_bytes()
        s, d = self.scen("test-card"), self.scen("ddd-card")
        self.script = {"test-card": self.writes(), "ddd-card": self.host()}
        with mock.patch.object(lab, "apply_cards", side_effect=AssertionError("apply")):
            code, session, out = self.run_lab(s, d, apply=True)
        self.assertEqual(code, 1)
        self.assertEqual(card.path.read_bytes(), old)
        note = "apply: skipped after a host stop; the environment is suspect"
        self.assertIn(note, session["notes"])
        self.assertEqual(self.notes_in(out), [f"NOTE  {note}"])
        self.assertTrue(out.endswith("tags written 0\n"), out)

    def test_protected_stop_skips_apply(self):
        card = self.card()
        old = card.path.read_bytes()
        s, p = self.scen("test-card"), self.scen("ppp-card")

        def protected(path):
            raise lab.ProtectedStop("dev/cache/lab/bases/x.qcow2", "snapshot")
        self.script = {"test-card": self.writes(), "ppp-card": protected}
        with mock.patch.object(lab, "apply_cards", side_effect=AssertionError("apply")):
            code, session, out = self.run_lab(s, p, apply=True)
        self.assertEqual(code, 1)
        self.assertEqual(card.path.read_bytes(), old)
        note = "apply: skipped after a protected stop; the environment is suspect"
        self.assertIn(note, json.loads(self.session_file().read_text())["notes"])
        self.assertEqual(self.notes_in(out), [f"NOTE  {note}"])

    def test_budget_stop_applies_results_already_written(self):
        card = self.card()
        s, b = self.scen("test-card"), self.scen("bbb-card")
        free = iter([100 * GIB, 1 * GIB])
        self.script = {"test-card": self.writes(), "bbb-card": self.passing("bbb-card")}
        with mock.patch.object(lab, "FREE_BYTES", lambda path: next(free)):
            code, session, out = self.run_lab(s, b, apply=True)
        self.assertEqual(code, 3)
        self.assertEqual(self.calls, ["test-card"])
        self.assertIn(self.TAG + "\n", out)
        self.assertTrue(out.endswith("tags written 1\n"), out)
        self.assertEqual(self.notes_in(out), [
            "NOTE  apply: the run ended on a budget stop; the results written before it "
            "are applied"])
        self.assertEqual(lab.card_rows(lib.load_card(card.path))[1]["tag"], "lab")
        self.assert_valid(card.path)

    def test_apply_error_is_a_note_and_keeps_the_exit_code(self):
        self.card()
        s, c = self.scen("test-card"), self.scen("ccc-card")
        self.script = {"test-card": self.writes(), "ccc-card": self.failing()}
        boom = lab.LabError(1, "card\x1b[31m broke")
        with mock.patch.object(lab, "apply_cards", side_effect=boom):
            code, session, out = self.run_lab(s, c, apply=True)
        self.assertEqual(code, 1)
        self.assertEqual(code, lab.run_exit(session))
        self.assertEqual(self.notes_in(out), ["NOTE  apply: card [31m broke"])
        self.assertNotIn("\x1b", out)
        self.assertEqual(self.report_file().read_text(), out)
        self.assertTrue(out.endswith("tags written 0\n"), out)

    def test_apply_os_error_is_a_note(self):
        card = self.card()
        old = card.path.read_bytes()
        s = self.scen("test-card")
        self.script = {"test-card": self.writes()}
        with mock.patch.object(lab, "write_card",
                               side_effect=PermissionError(13, "Permission denied")):
            code, session, out = self.run_lab(s, apply=True)
        self.assertEqual(code, 0)
        self.assertEqual(card.path.read_bytes(), old)
        notes = self.notes_in(out)
        self.assertEqual(len(notes), 1)
        self.assertTrue(notes[0].startswith("NOTE  apply: "), notes)
        self.assertIn("Permission denied", notes[0])
        self.assertTrue(self.report_file().exists())

    def test_only_cards_of_this_session_are_touched(self):
        card = self.card()
        other = self.card("other-card")
        self.res(other, 1, *DEB_RELEASE,         # an older result in the results folder
                 started=T0 - datetime.timedelta(days=1))
        other_old = other.path.read_bytes()
        s = self.scen("test-card")
        self.script = {"test-card": self.writes()}
        code, session, out = self.run_lab(s, apply=True)
        self.assertEqual(code, 0)
        self.assertEqual(other.path.read_bytes(), other_old)
        self.assertNotIn("other-card", out)
        self.assertEqual(lab.card_rows(lib.load_card(card.path))[1]["tag"], "lab")
        # The older result does count for a plain `apply` of that card.
        _code, lines = self.apply("other-card")
        self.assertIn("TAGS  other-card row 2 unverified -> lab", lines)

    def test_run_apply_writes_cards_only_through_apply_cards(self):
        self.card()
        s = self.scen("test-card")
        self.script = {"test-card": self.writes()}
        callers, real_write = [], lab.write_card

        def spy(path, text):
            callers.append(sys._getframe(1).f_code.co_name)
            return real_write(path, text)
        with mock.patch.object(lab, "write_card", spy):
            self.run_lab(s, apply=True)
        self.assertEqual(callers, ["apply_cards"])

    def test_help_shows_the_flag(self):
        code, out, _err = self.main("run", "--help")
        self.assertEqual(code, 0)
        self.assertIn("--apply", out)
        self.assertIn("never refreshes or lowers", " ".join(out.split()))


class EndCleanupTest(RunLoopTest):
    def test_cleanup_called_at_end_and_logged(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        calls = []

        def fake(root=None, at_end=False, reserve=0):
            calls.append((Path(root), at_end))
            self.events.append(("cleanup",))
            return lab.CleanupResult([("temp files", "vms/x/.tmp1")], False)
        with mock.patch.object(lab, "cleanup", fake):
            code, session, out = self.run_lab(a)
        self.assertEqual(code, 0)
        self.assertEqual(calls, [(self.root, True)])
        self.assertEqual(self.events[-1], ("cleanup",))
        self.assertEqual(session["notes"], ["cleanup: removed temp files: vms/x/.tmp1"])
        data = json.loads(self.session_file().read_text())
        self.assertEqual(data["notes"], session["notes"])
        self.assertTrue(self.report_file().exists())

    def test_cleanup_error_is_only_a_note(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}

        def broken(root=None, at_end=False, reserve=0):
            raise PermissionError(13, "Permission denied")
        with mock.patch.object(lab, "cleanup", broken):
            code, session, out = self.run_lab(a)
        self.assertEqual(code, 0)
        self.assertTrue(session["notes"][0].startswith("cleanup: failed"))
        self.assertTrue(self.report_file().exists())

    def test_real_cleanup_runs_in_the_temporary_root(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        code, session, _out = self.run_lab(a)
        self.assertEqual(code, 0)
        self.assertEqual(session["notes"], ["cleanup: nothing to remove"])


# --- LB1b-10, finding 6: stop signals. The handler is called directly; no
# signal is ever sent, and SET_SIGNAL is a recorder (LabCase.setUp).

class InterruptStateTest(LabCase):
    def test_handler_records_the_first_signal_and_counts_the_rest(self):
        self.assertIsNone(lab.interrupted())
        self.assertIsNone(lab.request_interrupt(signal.SIGHUP, None))
        self.assertEqual(lab.interrupted(), "SIGHUP")
        lab.request_interrupt(signal.SIGTERM)
        lab.request_interrupt(signal.SIGINT)
        self.assertEqual((lab.interrupted(), lab._INT.count), ("SIGHUP", 3))
        lab.interrupt_reset()
        lab.request_interrupt(99999)                    # not a signal number
        self.assertEqual(lab.interrupted(), "signal 99999")

    def test_the_handler_does_nothing_but_record(self):
        # no process, no file, no raise: only the record changes
        with mock.patch.object(lab, "RUN", Recorder()), mock.patch.object(lab, "SPAWN", Recorder()), \
                mock.patch.object(lab, "SIGNAL", Recorder()), \
                mock.patch.object(lab, "stop_vm", Recorder()), \
                mock.patch.object(lab, "write_session", Recorder()):
            lab.request_interrupt(signal.SIGTERM)
            lab.request_interrupt(signal.SIGTERM)
        self.assertEqual(os.listdir(self.root), [])

    def test_check_interrupt_raises_once_at_the_safe_point(self):
        lab.check_interrupt()                           # no signal: quiet
        lab.request_interrupt(signal.SIGTERM)
        with self.assertRaises(lab.Interrupted) as ctx:
            lab.check_interrupt()
        self.assertEqual(ctx.exception.signal_name, "SIGTERM")
        self.assertEqual(str(ctx.exception), "signal SIGTERM")
        lab.check_interrupt()                           # the cleanups run undisturbed
        lab.request_interrupt(signal.SIGINT)            # a second signal: a record only
        lab.check_interrupt()
        self.assertEqual((lab.interrupted(), lab._INT.count), ("SIGTERM", 2))

    def test_cleanup_scope_holds_the_raise_back_and_nests(self):
        lab.request_interrupt(signal.SIGHUP)
        with lab.cleanup_scope():
            lab.check_interrupt()
            with lab.cleanup_scope():
                lab.check_interrupt()
            lab.check_interrupt()
            self.assertEqual(lab._INT.depth, 1)
        self.assertEqual(lab._INT.depth, 0)
        with self.assertRaises(lab.Interrupted):
            lab.check_interrupt()                       # still pending after the scope

    def test_cleanup_scope_closes_when_the_body_raises(self):
        with self.assertRaises(ValueError):
            with lab.cleanup_scope():
                raise ValueError("x")
        self.assertEqual(lab._INT.depth, 0)

    def test_interrupted_is_not_swallowed_by_the_usual_handlers(self):
        self.assertTrue(issubclass(lab.Interrupted, BaseException))
        self.assertFalse(issubclass(lab.Interrupted, (Exception, lab.LabError, OSError)))

    def test_handlers_are_installed_for_three_signals_and_restored(self):
        with lab.interrupt_handlers():
            installed = list(self.set_signal_calls)
            lab.request_interrupt(signal.SIGTERM)
        self.assertEqual([(int(sig), h) for sig, h in installed],
                         [(int(signal.SIGTERM), lab.request_interrupt),
                          (int(signal.SIGHUP), signal.SIG_IGN),         # the probe
                          (int(signal.SIGHUP), lab.request_interrupt),
                          (int(signal.SIGINT), lab.request_interrupt)])
        restored = self.set_signal_calls[4:]
        self.assertEqual(sorted((int(s), h) for s, h in restored),
                         sorted((int(s), f"old-{int(s)}") for s in lab.INTERRUPT_SIGNALS))
        self.assertIsNone(lab.interrupted())            # the record is cleared at exit

    def test_handlers_are_restored_after_an_error_and_a_none_old_handler(self):
        calls = []

        def set_signal(sig, handler):
            calls.append((sig, handler))
            return None                                 # not installed from Python
        with mock.patch.object(lab, "SET_SIGNAL", set_signal):
            with self.assertRaises(KeyError):
                with lab.interrupt_handlers():
                    raise KeyError("x")
        self.assertEqual([h for _s, h in calls[4:]], [signal.SIG_DFL] * 3)

    def test_a_sighup_inherited_as_ignored_is_kept_ignored(self):
        # nohup: SIGHUP arrives as SIG_IGN; a terminal close must not stop the run.
        calls = []

        def set_signal(sig, handler):
            calls.append((int(sig), handler))
            return signal.SIG_IGN if sig == signal.SIGHUP else f"old-{int(sig)}"
        with mock.patch.object(lab, "SET_SIGNAL", set_signal):
            with lab.interrupt_handlers():
                during = list(calls)
                lab.request_interrupt(signal.SIGTERM)
        self.assertIn((int(signal.SIGTERM), lab.request_interrupt), during)
        self.assertIn((int(signal.SIGINT), lab.request_interrupt), during)
        self.assertNotIn((int(signal.SIGHUP), lab.request_interrupt), calls)
        self.assertEqual([h for s, h in calls if s == int(signal.SIGHUP)],
                         [signal.SIG_IGN])      # only the no-op probe: never installed or restored
        self.assertEqual(sorted(calls[len(during):]),
                         sorted((int(s), f"old-{int(s)}")
                                for s in (signal.SIGTERM, signal.SIGINT)))
        self.assertIsNone(lab.interrupted())

    def test_sigterm_and_sigint_are_handled_whatever_they_were_inherited_as(self):
        calls = []

        def set_signal(sig, handler):
            calls.append((int(sig), handler))
            return signal.SIG_IGN                       # every signal inherited ignored
        with mock.patch.object(lab, "SET_SIGNAL", set_signal):
            with lab.interrupt_handlers():
                pass
        self.assertEqual(calls,
                         [(int(signal.SIGTERM), lab.request_interrupt),
                          (int(signal.SIGHUP), signal.SIG_IGN),
                          (int(signal.SIGINT), lab.request_interrupt),
                          (int(signal.SIGINT), signal.SIG_IGN),
                          (int(signal.SIGTERM), signal.SIG_IGN)])   # restored to the old

    def test_a_sighup_with_another_old_handler_is_installed_and_restored(self):
        calls = []
        old_hup = object()

        def set_signal(sig, handler):
            calls.append((int(sig), handler))
            return old_hup if sig == signal.SIGHUP else signal.SIG_DFL
        with mock.patch.object(lab, "SET_SIGNAL", set_signal):
            with lab.interrupt_handlers():
                during = list(calls)
        self.assertIn((int(signal.SIGHUP), lab.request_interrupt), during)
        self.assertEqual(calls[-2], (int(signal.SIGHUP), old_hup))

    def test_the_signals_are_exactly_term_hup_int_for_run_and_up(self):
        self.assertEqual(set(lab.INTERRUPT_SIGNALS),
                         {signal.SIGTERM, signal.SIGHUP, signal.SIGINT})
        self.assertEqual(lab.INTERRUPT_VERBS, ("run", "up"))


class InterruptMainTest(ProtCase):
    def installed(self):
        return [(int(sig), handler) for sig, handler in self.set_signal_calls]

    def test_run_installs_the_handlers_and_restores_them(self):
        seen = []

        def fake_run(*args, **kwargs):
            seen.append(len(self.set_signal_calls))     # installed while it runs
            return 0, {}
        with mock.patch.object(lab, "run", fake_run):
            code, _out, err = self.main("run", "x.toml")
        self.assertEqual((code, seen), (0, [4]), err)
        calls = self.installed()
        self.assertEqual(calls[:4], [(int(signal.SIGTERM), lab.request_interrupt),
                                     (int(signal.SIGHUP), signal.SIG_IGN),      # the probe
                                     (int(signal.SIGHUP), lab.request_interrupt),
                                     (int(signal.SIGINT), lab.request_interrupt)])
        self.assertEqual(sorted(calls[4:]), sorted((int(s), f"old-{int(s)}")
                                                   for s in lab.INTERRUPT_SIGNALS))

    def test_up_installs_the_handlers_and_restores_them(self):
        handle = types.SimpleNamespace(vm_id="up-1", port=10022)
        with mock.patch.object(lab, "up", lambda *a, **k: handle):
            code, out, err = self.main("up", "x.toml")
        self.assertEqual((code, out), (0, "vm up-1 port 10022\n"), err)
        self.assertEqual(len(self.set_signal_calls), 7)
        self.assertEqual({sig for sig, _h in self.installed()[:4]},
                         {int(s) for s in lab.INTERRUPT_SIGNALS})

    def test_no_other_verb_installs_a_handler(self):
        for argv in (("list",), ("destroy", "--stale"), ("doctor",), ("report",),
                     ("verify", "--bases"), ("apply", "--dry-run"), ("fetch",),
                     ("destroy", "vm1"), ("list", "vms")):
            with self.subTest(argv=argv):
                self.main(*argv)
                self.assertEqual(self.set_signal_calls, [])

    def test_handlers_are_restored_when_the_verb_fails(self):
        with mock.patch.object(lab, "up", side_effect=lab.LabError(2, "bad scenario")):
            code, _out, err = self.main("up", "x.toml")
        self.assertEqual(code, 2)
        self.assertEqual(len(self.set_signal_calls), 7)

    def test_interrupted_up_is_exit_1_with_a_line_and_releases_the_own_lock(self):
        self.paths.cache.mkdir(parents=True, exist_ok=True)
        self.paths.registered_lock.write_text(f"up-1 {os.getpid()}\n")

        def up(*args, **kwargs):
            lab.request_interrupt(signal.SIGTERM)
            lab.check_interrupt()
        with mock.patch.object(lab, "up", up):
            code, out, err = self.main("up", "x.toml")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("lab: interrupted: signal SIGTERM", err)
        self.assertFalse(self.paths.registered_lock.exists())
        self.assertEqual(len(self.set_signal_calls), 7)
        self.assertIsNone(lab.interrupted())

    def test_a_lock_of_another_process_is_left_alone(self):
        self.paths.registered_lock.write_text("up-1 1\n")
        self.assertFalse(lab.release_own_lock(self.root))
        self.assertEqual(self.paths.registered_lock.read_text(), "up-1 1\n")
        self.paths.registered_lock.write_text(f"up-2 {os.getpid()}\n")
        self.assertTrue(lab.release_own_lock(self.root))
        self.assertFalse(self.paths.registered_lock.exists())
        self.assertFalse(lab.release_own_lock(self.root))           # none: nothing
        self.paths.registered_lock.symlink_to(self.root / "nowhere")
        self.assertFalse(lab.release_own_lock(self.root))           # a link is never followed


class InterruptRunTest(RunLoopCase):
    """The `run` loop after a stop signal: report, session file, exit code,
    lock release and the order of the end of the run."""

    def interrupting(self, signum=signal.SIGTERM, partial=None):
        def act(path):
            lab.request_interrupt(signum)
            try:
                lab.check_interrupt()
            except lab.Interrupted as exc:
                if partial is not None:
                    exc.outcome = partial(path)
                raise
        return act

    def stop_lines(self, text):
        return [l for l in text.splitlines() if l.startswith(("FAIL", "STOP"))]

    def test_report_session_and_exit_after_a_signal_in_a_scenario(self):
        a, b, c = self.scen("aaa-card"), self.scen("bbb-card"), self.scen("ccc-card")
        self.script = {"aaa-card": self.passing(),
                       "bbb-card": self.interrupting(
                           partial=lambda path: self.outcome(
                               path, "bbb-card", [self.pair(1, "skipped", reason="interrupted",
                                                            positive=False)])),
                       "ccc-card": self.passing()}
        code, session, out = self.run_lab(a, b, c)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, ["aaa-card", "bbb-card"])      # ccc never starts
        self.assertEqual(self.stop_lines(out)[0], "STOP interrupted: signal SIGTERM")
        self.assertEqual(out.splitlines()[2], "STOP interrupted: signal SIGTERM")
        self.assertIn("PASS  aaa-card row 2 deb13 run", out)
        self.assertEqual(self.report_file().read_text(), out)
        data = json.loads(self.session_file().read_text())
        self.assertEqual(data["stop"]["kind"], "interrupted")
        self.assertEqual(data["stop"]["reason"], "STOP interrupted: signal SIGTERM")
        self.assertEqual([r["scenario"] for r in data["outcomes"]],
                         ["dev/lab/scenarios/packages/aaa-card.toml",
                          "dev/lab/scenarios/packages/bbb-card.toml"])
        self.assertIsNotNone(data["finished"])
        self.assertEqual(session["stop"]["kind"], "interrupted")
        self.assertEqual(lab.run_exit({"outcomes": []}), 0)         # 0 without a stop
        self.assertEqual(lab.run_exit(session), 1)

    def test_signal_name_is_in_the_line(self):
        for signum, name in ((signal.SIGHUP, "SIGHUP"), (signal.SIGINT, "SIGINT")):
            with self.subTest(name=name):
                lab.interrupt_reset()
                self.script = {"aaa-card": self.interrupting(signum)}
                code, session, out = self.run_lab(self.scen("aaa-card"))
                self.assertEqual(code, 1)
                self.assertIn(f"STOP interrupted: signal {name}\n", out)
                for path in (self.paths.sessions, self.paths.reports):
                    for f in path.iterdir():
                        f.unlink()
                self.calls.clear()

    def test_signal_without_a_partial_outcome_still_reports(self):
        self.script = {"aaa-card": self.interrupting()}
        code, session, out = self.run_lab(self.scen("aaa-card"))
        self.assertEqual(code, 1)
        self.assertEqual(session["outcomes"], [])
        self.assertIn("STOP interrupted: signal SIGTERM\n", out)

    def test_a_signal_seen_between_scenarios_ends_the_loop(self):
        a, b = self.scen("aaa-card"), self.scen("bbb-card")

        def pass_then_signal(path):
            lab.request_interrupt(signal.SIGTERM)       # arrives while it finishes
            return self.passing()(path)
        self.script = {"aaa-card": pass_then_signal, "bbb-card": self.passing()}
        code, session, out = self.run_lab(a, b)
        self.assertEqual(code, 1)
        self.assertEqual(self.calls, ["aaa-card"])
        self.assertEqual(len(session["outcomes"]), 1)           # a's result is kept
        self.assertEqual(self.stop_lines(out)[0], "STOP interrupted: signal SIGTERM")

    def test_a_signal_before_the_first_scenario(self):
        lab.request_interrupt(signal.SIGHUP)
        self.script = {"aaa-card": self.passing()}
        code, session, out = self.run_lab(self.scen("aaa-card"))
        self.assertEqual((code, self.calls), (1, []))
        self.assertIn("STOP interrupted: signal SIGHUP\n", out)

    def test_order_lock_cleanup_session_report(self):
        self.paths.registered_lock.write_text(f"vm1 {os.getpid()}\n")
        order = []

        def wrap(name):
            real = getattr(lab, name)

            def call(*args, **kwargs):
                order.append(name)
                return real(*args, **kwargs)
            return mock.patch.object(lab, name, call)

        with wrap("release_own_lock"), wrap("end_cleanup"), wrap("write_session"), \
                wrap("render_report"):
            self.script = {"aaa-card": self.interrupting()}
            self.run_lab(self.scen("aaa-card"))
        at = order.index("release_own_lock")
        self.assertEqual(order[at:], ["release_own_lock", "end_cleanup", "write_session",
                                      "render_report"])
        self.assertFalse(self.paths.registered_lock.exists())

    def test_a_lock_of_another_owner_survives_the_run(self):
        self.paths.registered_lock.write_text("vm1 1\n")
        self.script = {"aaa-card": self.interrupting()}
        self.run_lab(self.scen("aaa-card"))
        self.assertEqual(self.paths.registered_lock.read_text(), "vm1 1\n")

    def test_a_second_signal_during_the_end_is_harmless(self):
        real_cleanup = lab.end_cleanup
        entered = []

        def end_cleanup(paths, session):
            entered.append(1)
            lab.request_interrupt(signal.SIGINT)        # a second signal while cleaning
            lab.check_interrupt()                       # a safe point inside: quiet
            lab.request_interrupt(signal.SIGHUP)
            return real_cleanup(paths, session)

        self.script = {"aaa-card": self.interrupting(signal.SIGTERM)}
        with mock.patch.object(lab, "end_cleanup", end_cleanup):
            code, session, out = self.run_lab(self.scen("aaa-card"))
        self.assertEqual((code, entered), (1, [1]))     # one cleanup, one report
        self.assertEqual(out.count("lab report "), 1)
        self.assertEqual(out.count("STOP interrupted"), 1)
        self.assertIn("STOP interrupted: signal SIGTERM\n", out)      # the first signal
        self.assertEqual(lab._INT.count, 3)
        self.assertEqual(self.report_file().read_text(), out)

    def test_apply_is_skipped_after_a_signal(self):
        called = []
        a, b = self.scen("aaa-card"), self.scen("bbb-card")

        def pass_with_run(path):
            out = self.passing()(path)
            out.pairs[0].written = Path("x")
            return out
        self.script = {"aaa-card": pass_with_run, "bbb-card": self.interrupting()}
        with mock.patch.object(lab, "apply_cards", lambda *a, **k: called.append(1)):
            code, session, out = self.run_lab(a, b, apply=True)
        self.assertEqual((code, called), (1, []))
        self.assertIn("NOTE  apply: skipped after a stop signal", out)

    def test_no_signal_changes_nothing(self):
        a = self.scen("aaa-card")
        self.script = {"aaa-card": self.passing()}
        code, session, out = self.run_lab(a)
        self.assertEqual(code, 0)
        self.assertNotIn("interrupted", out)
        self.assertIsNone(session["stop"])

    def test_the_report_text_of_an_interrupted_run_is_stable(self):
        self.script = {"aaa-card": self.interrupting()}
        _code, session, out = self.run_lab(self.scen("aaa-card"))
        self.assertEqual(lab.render_report(session), out)
        self.assertEqual(out.splitlines()[1], "STOP interrupted: signal SIGTERM")


if __name__ == "__main__":
    unittest.main()

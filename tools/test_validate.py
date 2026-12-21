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

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
TOOL_FILES = ["validate.py", "_lib.py", "build.py", "export.py"]


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="validate-")
        self.root = Path(self.tmp.name)
        (self.root / "tools").mkdir()
        for name in TOOL_FILES:
            shutil.copyfile(TOOLS / name, self.root / "tools" / name)
        shutil.copytree(ROOT / "deck" / "cards", self.root / "deck" / "cards")
        results = ROOT / "dev" / "lab" / "results"
        if results.is_dir():
            shutil.copytree(results, self.root / "dev" / "lab" / "results")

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

    def pad_to_tokens(self, rel, target):
        # Insert a filler bullet before `## Commands` so the whole file is
        # exactly `target` tokens (characters / 3.5, rounded up).
        path = self.root / "deck" / "cards" / rel
        text = path.read_text(encoding="utf-8")
        need = int(target * 3.5) - len(text) - len("\n- \n")
        self.assertGreater(need, 0, f"fixture drift: {rel} already too long")
        filler = "- " + ("padding " * (need // 8 + 1))[:need]
        path.write_text(text.replace("\n## Commands", f"\n{filler}\n\n## Commands", 1),
                        encoding="utf-8")

    def test_tokens_between_600_and_700_is_quiet(self):
        self.pad_to_tokens("vmcore/task-struct-state-field-rename.md", 650)
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("task-struct-state-field-rename.md: ~", result.stdout)
        self.assertNotIn("budget", result.stdout)

    def test_tokens_over_700_still_errors(self):
        self.pad_to_tokens("vmcore/task-struct-state-field-rename.md", 701)
        self.assert_fails_with("~701 tokens exceeds the hard limit 700")

    def test_defect_pipe_inside_cell(self):
        # Seed the defect in the first Commands data row whatever tag it
        # carries, so the test does not depend on a card's tag value.
        path = (self.root / "deck" / "cards"
                / "kernel-log" / "oops-address-to-source-line.md")
        text = path.read_text(encoding="utf-8")
        head, sep, tail = text.partition("## Commands")
        mutated, count = re.subn(
            r"(?m)^(\| [^|\n]+ \| `[^`\n]*`) \| ([^|\n]+) \|$",
            r"\1 | grep . | \2 |", tail, count=1)
        self.assertEqual(count, 1, "fixture drift: no Commands data row")
        path.write_text(head + sep + mutated, encoding="utf-8")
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

    def write_card(self, rel, text):
        path = self.root / "deck" / "cards" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def topic_fixture(self, ident, topic):
        return f"""---
id: {ident}
title: A minimal card for the topic vocabulary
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

# A minimal card for the topic vocabulary

## Summary
This card exists only to prove that the validator accepts the topic named in its front matter and that the topic equals the folder it is stored in. It carries no command, so its verified field stays none.

## Details
- The card works on the data the topic names, and a reader reaches it by the folder and the topic together.
- if the topic and the folder differ -> the validator rejects the card, because retrieval filters by both.
- if the topic is not in the vocabulary -> the validator rejects the card before it can enter the deck.
"""

    def test_every_topic_in_its_folder_passes(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import _lib
        finally:
            sys.path.remove(str(TOOLS))
        for topic in _lib.TOPICS:
            self.write_card(f"{topic}/sample-{topic}-card.md",
                            self.topic_fixture(f"sample-{topic}-card", topic))
        result = self.run_validator()
        for topic in _lib.TOPICS:
            with self.subTest(topic=topic):
                self.assertNotIn(f"ERROR deck/cards/{topic}/sample-{topic}-card.md",
                                 result.stdout)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_defect_unknown_topic(self):
        self.write_card("performance/sample-performance-card.md",
                        self.topic_fixture("sample-performance-card",
                                           "nonsense"))
        self.assert_fails_with("`topic` must equal the folder name and be one of")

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

    def test_artifact_live_accepted(self):
        self.mutate("vmcore/kdump-failure-modes.md",
                    "artifacts: [vmcore]", "artifacts: [live]")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_defect_unknown_artifact(self):
        self.mutate("vmcore/kdump-failure-modes.md",
                    "artifacts: [vmcore]", "artifacts: [journal]")
        self.assert_fails_with("`artifacts` must be a non-empty subset of")

    # Lints (T011): each warns, never errors.

    def test_placeholder_used_before_defined_warns(self):
        self.mutate("vmcore/read-kernel-release-from-vmcore.md",
                    "| all | `crash --osrelease <VMCORE>` | man |",
                    "| all | `crash --osrelease <DUMPFILE>` | man |")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("placeholder <DUMPFILE> is used before it is defined",
                      result.stdout)

    def test_placeholder_defined_before_use_is_quiet(self):
        # crash-bootstrap-and-symbol-check defines <VMLINUX> and <VMCORE> in
        # its Details definition list before any command row uses them.
        result = self.run_validator()
        self.assertNotIn(
            "crash-bootstrap-and-symbol-check.md: placeholder", result.stdout)

    def test_placeholder_defined_in_commands_text_before_table_is_quiet(self):
        # nfs-hang defines <PID> on a line of the Commands section that comes
        # before the table; removing that line must make the lint warn.
        card = "kernel-log/nfs-hang-d-state-and-killable-waits.md"
        result = self.run_validator()
        self.assertNotIn(f"{card}: placeholder <PID>", result.stdout)
        self.mutate(card, "`<PID>` is the process ID of a task shown in `D`.\n", "")
        result = self.run_validator()
        self.assertIn(f"{card}: placeholder <PID> is used before it is defined",
                      result.stdout)

    def test_placeholder_defined_by_bullet_list_is_quiet(self):
        # oops-saved-log-decode-script defines five placeholders on one bullet
        # that starts with a placeholder and has no definition word.
        result = self.run_validator()
        self.assertNotIn(
            "oops-saved-log-decode-script.md: placeholder", result.stdout)

    def test_log_notation_placeholder_outside_commands_is_quiet(self):
        # nvme text shows <REQ> and <QID> as log-line notation, not as values
        # the reader fills into a command.
        result = self.run_validator()
        self.assertNotIn(
            "nvme-timeout-and-reset-lines.md: placeholder", result.stdout)

    def test_man_tag_with_path_warns(self):
        self.mutate("vmcore/vmcoreinfo-note-contents.md",
                    "| all | `crash --osrelease <VMCORE>` | man |",
                    "| all | `crash --osrelease /var/crash/<VMCORE>` | man |")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("row tagged man names a path or a session; "
                      "the brief says unverified", result.stdout)

    def test_man_tag_without_path_or_session_is_quiet(self):
        result = self.run_validator()
        self.assertNotIn(
            "crash-bootstrap-and-symbol-check.md: row tagged man", result.stdout)

    def test_state_change_without_confirm_warns(self):
        self.mutate("vmcore/kdump-failure-modes.md",
                    "| all | `cat /proc/cmdline` | unverified |",
                    "| all | `cat /proc/cmdline` | unverified |\n"
                    "| all | `sysctl -w vm.test=1` | unverified |")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("command may change state; no CONFIRM WITH HUMAN "
                      "line before it (heuristic, check)", result.stdout)

    def test_state_change_after_confirm_is_quiet(self):
        # hung-task-knobs puts its CONFIRM line above the `sysctl -w` row.
        result = self.run_validator()
        self.assertNotIn(
            "hung-task-knobs-and-live-d-state-evidence.md: command may change state",
            result.stdout)

    def test_state_changing_heuristic_matches_verbs_not_patterns(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        for command in ("sudo -n /sbin/rmmod foo", "sysctl -w vm.x=1",
                        "echo 3 > /proc/sys/vm/drop_caches", "umount /mnt",
                        "journalctl --vacuum-size=1G", "dmesg -c",
                        "systemctl restart kdump", "mount -o ro /dev/x /mnt"):
            self.assertTrue(validate.state_changing(command), command)
        for command in ("grep -i kill /var/log/messages",
                        'journalctl -b -g "shutdown"', "mount | grep nfs",
                        "cat /proc/sys/vm/drop_caches", "sysctl vm.swappiness",
                        "systemctl status kdump", "dmesg -T"):
            self.assertFalse(validate.state_changing(command), command)

    def test_placeholder_closing_bracket_is_not_a_redirect(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        for command in ("cat /proc/<PID>/syscall",
                        "cat /proc/<PID>/stack | head -n 5",
                        "ls /sys/<DEVICE>/block"):
            self.assertFalse(validate.state_changing(command), command)
        # A real redirect after a placeholder is still detected.
        self.assertTrue(validate.state_changing(
            "cat /proc/<PID>/syscall > /sys/foo/bar"))

    def test_real_redirects_into_proc_or_sys_still_flagged(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        for command in ("echo 1 > /proc/sys/vm/drop_caches",
                        "echo x>/sys/foo/bar",
                        "echo 1 >> /proc/sys/kernel/printk",
                        "printf 1 > /sys/kernel/mm/x",
                        "tee /proc/sys/vm/drop_caches",
                        "echo 3 >/proc/sys/vm/drop_caches"):
            self.assertTrue(validate.state_changing(command), command)

    def test_modprobe_dump_modversions_is_read_only(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        for command in ("modprobe --dump-modversions <KO>",
                        "sudo modprobe --dump-modversions ./foo.ko"):
            self.assertFalse(validate.state_changing(command), command)

    def test_modprobe_load_and_remove_still_state_changing(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        for command in ("modprobe <MODULE>", "modprobe -r <MODULE>",
                        "sudo modprobe -r foo"):
            self.assertTrue(validate.state_changing(command), command)

    def test_lints_warn_without_changing_the_exit_code(self):
        self.mutate("vmcore/read-kernel-release-from-vmcore.md",
                    "| all | `crash --osrelease <VMCORE>` | man |",
                    "| all | `crash --osrelease <DUMPFILE>` | man |")
        self.mutate("vmcore/vmcoreinfo-note-contents.md",
                    "| all | `crash --osrelease <VMCORE>` | man |",
                    "| all | `crash --osrelease /var/crash/<VMCORE>` | man |")
        self.mutate("vmcore/kdump-failure-modes.md",
                    "| all | `cat /proc/cmdline` | unverified |",
                    "| all | `cat /proc/cmdline` | unverified |\n"
                    "| all | `sysctl -w vm.test=1` | unverified |")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)
        self.assertIn("placeholder <DUMPFILE> is used before it is defined",
                      result.stdout)
        self.assertIn("row tagged man names a path or a session", result.stdout)
        self.assertIn("command may change state", result.stdout)


LAB_CARD = """---
id: lab-sample-card
title: A sample card for the lab tag rules
topic: packages
type: howto
families: [all]
releases: {releases}
arch: [x86_64]
tools: {tools}
{tool_line}artifacts: [live]
symptoms: [one sample, a second sample]
verified: {verified}
risk: read-only
updated: 2026-12-05
{lab_record}---

# A sample card for the lab tag rules

## Summary
This card exists only to exercise the validator rules for the `lab` tag: every row tagged `lab` must rest on result files named in `lab_record` that match the row text and cover the families the row names.

## Details
- The fingerprint of a row joins its family cell and its normalized command cell.
- if the command cell changes -> the fingerprint changes and the tag loses its evidence.
- if a family has no passing result -> the row is no longer covered.

## Commands
| Family | Command | Verified |
| - | - | - |
{rows}
"""


class LabRecordTest(unittest.TestCase):
    """The `lab` tag rules of dev/lab.md 7 (a)(b), run in process against a
    temporary card and a temporary results folder."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(TOOLS))
        try:
            import _lib
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        cls.lib, cls.validate = _lib, validate

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="validate-lab-")
        self.root = Path(self.tmp.name)
        self.results = self.root / "results"
        self.results.mkdir()
        self.saved = self.validate.LAB_RESULTS
        self.validate.LAB_RESULTS = self.results
        self.serial = 0

    def tearDown(self):
        self.validate.LAB_RESULTS = self.saved
        self.tmp.cleanup()

    def result(self, family_cell, command_cell, release, card="lab-sample-card",
               started="2026-12-06T01:00:00Z", **extra):
        """Write one passing result file and return its run id."""
        import json
        self.serial += 1
        run_id = f"20261206-{self.serial:08x}"
        data = {
            "schema": 1, "run_id": run_id, "mode": "lab", "goal": "command",
            "card": card,
            "row": {"family": family_cell, "command": command_cell,
                    "fingerprint": self.lib.row_fingerprint(family_cell, command_cell)},
            "target": {"name": "t", "kind": "container",
                       "family": self.lib.RELEASES[release], "release": release,
                       "image": "img", "image_digest": "sha256:" + "b" * 64,
                       "stand_in": True, "stand_in_for": release},
            "scenario": {"path": "packages/lab-sample-card.toml", "sha256": "c" * 64},
            "guest": {"kernel": None, "os_release_id": "almalinux", "version_id": "9.4"},
            "started": started, "network": "off", "fixture": "natural",
            "checks": [{"form": "regex", "spec": "^bash-[0-9]", "passed": True,
                        "detail": "line 1"}],
            "guard": {"positive_check": True, "passed": True},
            "outcome": "pass", "class": None,
            "tag_eligible": True, "previous_tag": "man",
        }
        data.update(extra)
        (self.results / f"{run_id}.json").write_text(json.dumps(data), encoding="utf-8")
        return run_id

    def check(self, rows, ids=None, releases="[all]", verified="lab", tool=None,
              tools="[rpm]"):
        lab_record = "" if ids is None else f"lab_record: [{', '.join(ids)}]\n"
        tool_line = "" if tool is None else f"tool: {tool}\n"
        text = LAB_CARD.format(releases=releases, verified=verified,
                               lab_record=lab_record, rows="\n".join(rows),
                               tool_line=tool_line, tools=tools)
        path = self.root / "packages" / "lab-sample-card.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        rep = self.validate.Report()
        card = self.lib.load_card(path)
        self.validate.check_card(rep, card, {card.id})
        return rep

    def three(self, family="all", command="`rpm -qf /bin/sh`"):
        return [self.result(family, command, rel) for rel in ("rhel9", "sles15sp7", "debian13")]

    def assert_clean(self, rep):
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def assert_error(self, rep, needle):
        self.assertTrue(any(needle in e for e in rep.errors), rep.errors)
        for err in rep.errors:
            self.assertTrue(err.endswith("run `tools/lab apply --refresh`"), err)

    def test_good_card(self):
        self.assert_clean(self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three()))

    def test_changed_command_cell(self):
        ids = self.three()
        rep = self.check(["| all | `rpm -qf /bin/bash` | lab |"], ids)
        self.assert_error(rep, "no result in `lab_record` carries this row's fingerprint")
        self.assertEqual(len(rep.warnings), 3, rep.warnings)

    def test_check_man_kept_lab_but_row_changed(self):
        # tools/check-man keeps an existing `lab` tag when it rewrites a row;
        # the validator still catches the changed text.
        ids = self.three()
        rep = self.check(["| all | `rpm -qf  /bin/sh --whatprovides` | lab |"], ids)
        self.assert_error(rep, "fingerprint")

    def test_formatting_only_change_keeps_coverage(self):
        self.assert_clean(self.check(["| all | rpm  -qf `/bin/sh` | lab |"], self.three()))

    def test_hand_set_lab_without_result_file(self):
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ["20261206-deadbeef"])
        self.assert_error(rep, "result file missing")

    def test_hand_set_lab_without_lab_record(self):
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"])
        self.assert_error(rep, "`lab` tags require `lab_record`")

    def test_bad_json_and_schema(self):
        bad = "20261206-0000abcd"
        (self.results / f"{bad}.json").write_text("{not json", encoding="utf-8")
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three() + [bad])
        self.assert_error(rep, "bad JSON")
        schema = self.result("all", "`rpm -qf /bin/sh`", "rhel9", previous_tag="bogus")
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three() + [schema])
        self.assert_error(rep, "previous_tag must be a command tag")

    def test_result_for_another_card(self):
        ids = self.three()
        other = self.result("all", "`rpm -qf /bin/sh`", "rhel9", card="other-card")
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids + [other])
        self.assert_error(rep, "is a result for card `other-card`")

    def test_result_with_another_fingerprint(self):
        ids = [self.result("all", "`rpm -qa`", rel) for rel in ("rhel9", "sles15sp7", "debian13")]
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids)
        self.assert_error(rep, "fingerprint")
        self.assertTrue(all("is used by no `lab` row" in w for w in rep.warnings))

    def test_stand_in_coverage_by_release(self):
        alma = [self.result("rhel9", "`rpm -qf /bin/sh`", "rhel9")]
        self.assert_clean(self.check(["| rhel9 | `rpm -qf /bin/sh` | lab |",
                                      "| sles | `rpm -qa` | man |",
                                      "| debian | `dpkg -l` | man |"],
                                     alma, verified="man"))
        alma = [self.result("rhel", "`rpm -qf /bin/sh`", "rhel9")]
        self.assert_clean(self.check(["| rhel | `rpm -qf /bin/sh` | lab |",
                                      "| sles | `rpm -qa` | man |",
                                      "| debian | `dpkg -l` | man |"],
                                     alma, verified="man"))
        # The rhel9 result has the fingerprint of a `rhel` row, so it can
        # never stand for a `sles` row.
        rep = self.check(["| rhel | `rpm -qf /bin/sh` | man |",
                          "| sles | `rpm -qf /bin/sh` | lab |",
                          "| debian | `dpkg -S /bin/sh` | man |"], alma, verified="man")
        self.assert_error(rep, "`lab` row `sles`")

    def test_release_outside_card_releases(self):
        ids = self.three()
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids,
                         releases="[rhel8, sles15sp7, debian13]")
        self.assert_error(rep, "lab coverage lost, no passing result for rhel")

    def test_all_row_two_of_three_families(self):
        ids = self.three()[:2]
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids)
        self.assert_error(rep, "lab coverage lost, no passing result for debian")

    def test_all_row_three_families(self):
        self.assert_clean(self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three()))

    def test_unused_run_id_warns(self):
        extra = self.result("all", "`rpm -qa`", "rhel9")
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three() + [extra])
        self.assertEqual(rep.errors, [])
        self.assertEqual(len(rep.warnings), 1)
        self.assertIn(f"`lab_record` run `{extra}` is used by no `lab` row", rep.warnings[0])

    def test_malformed_run_id(self):
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], self.three() + ["2026-12-06"])
        self.assertTrue(any("`lab_record` item `2026-12-06` is not a run id" in e
                            for e in rep.errors), rep.errors)

    def test_repeated_run_id(self):
        ids = self.three()
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids + [ids[0]])
        self.assertTrue(any(f"`lab_record` repeats run id `{ids[0]}`" in e
                            for e in rep.errors), rep.errors)

    def test_lab_record_not_a_list_or_empty(self):
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], None)
        path = self.root / "packages" / "lab-sample-card.md"
        for value, needle in (("one line of evidence", "must be an inline list"),
                              ("[]", "must not be empty")):
            text = path.read_text(encoding="utf-8").replace(
                "updated: 2026-12-05\n", f"updated: 2026-12-05\nlab_record: {value}\n", 1)
            path.write_text(text, encoding="utf-8")
            rep = self.validate.Report()
            card = self.lib.load_card(path)
            self.validate.check_card(rep, card, {card.id})
            self.assertTrue(any(needle in e for e in rep.errors), rep.errors)
            path.write_text(text.replace(f"lab_record: {value}\n", ""), encoding="utf-8")

    def test_lab_record_without_lab_row_warns(self):
        ids = self.three()
        rep = self.check(["| all | `rpm -qa` | man |"], ids, verified="man")
        self.assertEqual(rep.errors, [])
        self.assertEqual(len(rep.warnings), 1)
        self.assertIn("`lab_record` is present but no row is tagged `lab`", rep.warnings[0])

    def test_verified_must_equal_lowest_tag(self):
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |",
                          "| all | `rpm -qa` | man |"], self.three())
        self.assertTrue(any("must equal the lowest tag used (`man`)" in e
                            for e in rep.errors), rep.errors)

    # --- ADR 0015: the five checks of decision 6

    def test_tool_must_be_one_of_the_tools(self):
        # `tool` present and not in `tools`.
        rep = self.check(["| all | `rpm -qa` | man |",
                          "| all | `dpkg -l` | unverified |"],
                         tool="dpkg", verified="unverified")
        self.assertTrue(any("`tool: dpkg` must be one of the card's `tools`" in e
                            for e in rep.errors), rep.errors)

    def test_tool_absent_when_no_command_rows(self):
        # A lone `n/a:` row is not a command row, so `tool` must be absent.
        rep = self.check(["| all | n/a: no command here | none |"],
                         tool="rpm", verified="unverified")
        self.assertTrue(any("`tool` must be absent when the card has no command rows" in e
                            for e in rep.errors), rep.errors)

    def test_tool_absent_uses_every_row(self):
        # Without `tool`, a helper row still counts down to the lowest tag.
        rep = self.check(["| all | `rpm -qa` | man |",
                          "| all | `cat /etc/os-release` | unverified |"],
                         verified="man")
        self.assertTrue(any("must equal the lowest tag used (`unverified`)" in e
                            for e in rep.errors), rep.errors)

    def test_tool_present_reads_subject_rows_only(self):
        rows = ["| all | `rpm -qa` | man |",
                "| all | `cat /etc/os-release` | unverified |"]
        # The `cat` helper row does not hold the card down: valid at `man`.
        self.assert_clean(self.check(rows, tool="rpm", verified="man"))
        rep = self.check(rows, tool="rpm", verified="unverified")
        self.assertTrue(any("must equal the lowest tag of the rows of `tool: rpm` (`man`)" in e
                            for e in rep.errors), rep.errors)

    def test_tool_with_no_row_led_by_it_is_unverified(self):
        # The strace shape: the subject runs in no row, so `man` is an error.
        rows = ["| all | `grep oops trace.txt` | man |",
                "| all | `tail trace.txt` | man |"]
        rep = self.check(rows, tool="rpm", verified="man")
        self.assertTrue(any("must be `unverified`: no command row runs `tool: rpm`" in e
                            for e in rep.errors), rep.errors)
        self.assert_clean(self.check(rows, tool="rpm", verified="unverified"))

    def test_tool_precedence_over_code_lines(self):
        # `tool: drgn` on `from drgn...` code lines has no led row: `unverified`.
        rows = ["| all | `from drgn.helpers.linux import *` | man |",
                "| all | `print(task.comm)` | man |"]
        rep = self.check(rows, tool="drgn", verified="man", tools="[drgn]")
        self.assertTrue(any("must be `unverified`: no command row runs `tool: drgn`" in e
                            for e in rep.errors), rep.errors)
        self.assert_clean(self.check(rows, tool="drgn", verified="unverified",
                                     tools="[drgn]"))

    def test_tool_skips_na_rows(self):
        # An `n/a:` row is not a command row for subject selection or the value.
        self.assert_clean(self.check(["| all | `rpm -qa` | man |",
                                      "| all | n/a: not applicable | none |"],
                                     tool="rpm", verified="man"))

    # --- tag_eligible needs the guard and checks behind it (LB1 finding 10)

    ROW = ("all", "`rpm -qf /bin/sh`")
    REGEX = {"form": "regex", "spec": "^bash-[0-9]", "passed": True, "detail": "line 1"}
    FIELD = {"form": "field", "spec": "^v=(?P<v>[0-9]+)$ equals 1", "passed": True,
             "detail": "line 1"}
    EXIT = {"form": "exit_code", "spec": "0", "passed": True, "detail": "exit 0"}
    ABSENT = {"form": "absent", "spec": "error", "passed": True, "detail": "no match"}

    def load(self, **extra):
        """Write one rhel9 result and load it through the shared check."""
        run_id = self.result(*self.ROW, "rhel9", **extra)
        return self.lib.load_lab_result(run_id, self.results)

    def assert_rejected(self, needle, **extra):
        with self.assertRaises(self.lib.LabResultError) as ctx:
            self.load(**extra)
        self.assertIn(needle, str(ctx.exception))

    def hand(self, note, checks=None):
        return dict(mode="hand", scenario=None, guard={"positive_check": False, "passed": True},
                    checks=checks if checks is not None else
                    [{"form": "note", "spec": note, "passed": True,
                      "detail": "hand-recorded observation"}])

    def test_eligible_empty_checks_rejected(self):
        self.assert_rejected("checks is not a non-empty list", checks=[])

    def test_eligible_only_exit_code_rejected(self):
        self.assert_rejected("no passing regex or field check", checks=[self.EXIT])

    def test_eligible_only_absent_rejected(self):
        self.assert_rejected("no passing regex or field check", checks=[self.ABSENT])

    def test_eligible_failing_positive_check_rejected(self):
        failing = dict(self.REGEX, passed=False)
        self.assert_rejected("no passing regex or field check", checks=[failing])
        self.assert_rejected("a check in checks did not pass",
                             checks=[self.REGEX, dict(self.EXIT, passed=False)])

    def test_eligible_guard_without_positive_check_rejected(self):
        self.assert_rejected("guard is not", guard={"positive_check": False, "passed": True})
        self.assert_rejected("guard is not", guard=None)

    def test_eligible_injected_fixture_rejected(self):
        self.assert_rejected("fixture is injected", fixture="injected")

    def test_eligible_correct_regex_and_field_pass(self):
        self.assertEqual(self.load(checks=[self.REGEX, self.EXIT])["mode"], "lab")
        self.assertEqual(self.load(checks=[self.FIELD, self.ABSENT])["mode"], "lab")

    def test_not_eligible_needs_no_guard(self):
        data = self.load(tag_eligible=False, checks=[], guard=None, fixture="injected")
        self.assertFalse(data["tag_eligible"])

    def test_hand_note_length_and_count(self):
        self.assertEqual(self.load(**self.hand("x" * 25))["mode"], "hand")
        self.assert_rejected("exactly one note check", **self.hand("x" * 10))
        note = {"form": "note", "spec": "y" * 25, "passed": True, "detail": "d"}
        self.assert_rejected("exactly one note check", **self.hand("", [note, note]))
        self.assert_rejected("scenario null",
                             **dict(self.hand("x" * 25), scenario={"path": "p", "sha256": "c" * 64}))

    def test_coverage_ignores_result_failing_eligibility(self):
        import json
        family, command = self.ROW
        good = [json.loads((self.results / f"{i}.json").read_text(encoding="utf-8"))
                for i in self.three()]
        self.assertTrue(self.lib.lab_coverage(["all"], family, command, good,
                                              "lab-sample-card")["covered"])
        for bad in (dict(checks=[self.EXIT]), dict(checks=[]), dict(fixture="injected"),
                    dict(guard={"positive_check": False, "passed": False})):
            broken = [dict(good[0], **bad)] + good[1:]
            cov = self.lib.lab_coverage(["all"], family, command, broken, "lab-sample-card")
            self.assertEqual(cov["missing"], ["rhel"], bad)

    NULL_GUESTS = (
        {"kernel": None, "os_release_id": None, "version_id": "9.4"},
        {"kernel": None, "os_release_id": None, "version_id": None},
        {"kernel": None, "os_release_id": "almalinux", "version_id": None},
        {"kernel": None},
        {},
        None,
    )

    def test_eligible_null_guest_identity_rejected(self):
        for guest in self.NULL_GUESTS:
            with self.subTest(guest=guest):
                needle = ("guest.version_id is null" if guest and guest.get("os_release_id")
                          else "guest.os_release_id is null")
                with self.assertRaises(self.lib.LabResultError) as ctx:
                    self.load(guest=guest)
                # a guest that is not an object fails the schema first; the others the guard
                self.assertTrue("tag_eligible is true but " in str(ctx.exception)
                                or "guest must be an object" in str(ctx.exception))
                if isinstance(guest, dict):
                    self.assertIn(needle, str(ctx.exception))

    def test_not_eligible_with_null_guest_identity_is_fine(self):
        for guest in self.NULL_GUESTS[:3]:
            data = self.load(tag_eligible=False, guest=guest)
            self.assertFalse(data["tag_eligible"])

    def test_hand_result_null_guest_identity_is_unaffected(self):
        guest = {"kernel": "5.14.0-427.el9.x86_64", "os_release_id": None, "version_id": None}
        data = self.load(guest=guest, **self.hand("x" * 25))
        self.assertEqual((data["mode"], data["tag_eligible"]), ("hand", True))
        self.assertEqual(self.lib._check_lab_eligible(dict(data)), [])

    def test_coverage_ignores_result_with_null_guest_identity(self):
        import json
        family, command = self.ROW
        good = [json.loads((self.results / f"{i}.json").read_text(encoding="utf-8"))
                for i in self.three()]
        for guest in self.NULL_GUESTS[:3] + self.NULL_GUESTS[4:]:
            broken = [dict(good[0], guest=guest)] + good[1:]
            self.assertTrue(self.lib._check_lab_eligible(broken[0]), guest)
            cov = self.lib.lab_coverage(["all"], family, command, broken, "lab-sample-card")
            self.assertEqual(cov["missing"], ["rhel"], guest)
        broken = [{k: v for k, v in good[0].items() if k != "guest"}] + good[1:]
        cov = self.lib.lab_coverage(["all"], family, command, broken, "lab-sample-card")
        self.assertEqual(cov["missing"], ["rhel"])

    def test_validator_rejects_eligible_result_with_null_guest_id(self):
        ids = self.three()
        bad = self.result(*self.ROW, "rhel9",
                          guest={"kernel": None, "os_release_id": None, "version_id": "9.4"})
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids[1:] + [bad])
        self.assert_error(rep, "tag_eligible is true but guest.os_release_id is null")
        self.assert_error(rep, "lab coverage lost, no passing result for rhel")

    def test_validator_reports_eligibility_error(self):
        ids = self.three()
        bad = self.result(*self.ROW, "rhel9", checks=[self.EXIT])
        rep = self.check(["| all | `rpm -qf /bin/sh` | lab |"], ids[1:] + [bad])
        self.assert_error(rep, "no passing regex or field check")
        self.assert_error(rep, "lab coverage lost, no passing result for rhel")


class LeadingBinaryTest(unittest.TestCase):
    """The leading-binary rule of ADR 0015 decision 4 (tools/_lib.py)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(TOOLS))
        try:
            import _lib
        finally:
            sys.path.remove(str(TOOLS))
        cls.lib = _lib

    def test_backticks_removed(self):
        self.assertEqual(self.lib.leading_binary("`rpm -qf /bin/sh`"), "rpm")

    def test_sudo_prefix_dropped(self):
        self.assertEqual(self.lib.leading_binary("sudo dmesg -T"), "dmesg")

    def test_env_with_u_and_assignment_dropped(self):
        self.assertEqual(self.lib.leading_binary("env -u http_proxy BAR=1 strace ls"),
                         "strace")

    def test_bare_assignment_dropped(self):
        self.assertEqual(self.lib.leading_binary("FOO=bar rpm -q bash"), "rpm")

    def test_session_prompt_trailing_gt(self):
        self.assertEqual(self.lib.leading_binary("crash> bt"), "crash")
        self.assertEqual(self.lib.leading_binary("gdb> info files"), "gdb")

    def test_path_reduced_to_last_component(self):
        self.assertEqual(self.lib.leading_binary("<KERNEL_SRC>/scripts/faddr2line 0x1"),
                         "faddr2line")

    def test_placeholder_program_has_no_binary(self):
        self.assertIsNone(self.lib.leading_binary("./<BIN> --flag"))

    def test_pipeline_uses_first_command(self):
        self.assertEqual(self.lib.leading_binary("journalctl -k | grep oops"),
                         "journalctl")

    def test_shell_wrapper_counts_as_itself(self):
        self.assertEqual(self.lib.leading_binary("bash -c 'echo hi'"), "bash")

    def test_code_lines_have_no_binary(self):
        for line in ("from drgn.helpers.linux import task",
                     "print(task.comm)",
                     "while true; do x; done",
                     "for f in a b; do echo $f; done",
                     "t=$(cat /proc/uptime)"):
            with self.subTest(line=line):
                self.assertIsNone(self.lib.leading_binary(line))

    def test_each_code_keyword_has_no_binary(self):
        # ADR 0015 open detail 5: pin every word of the code keyword list.
        # A first token that would otherwise be a leading binary (it matches
        # ^[a-z][a-z0-9_.+-]*$) must give no binary when it is a keyword.
        lines = {
            "from": "from drgn.helpers.linux import task",
            "import": "import os",
            "for": "for f in a b; do echo $f; done",
            "while": "while true; do x; done",
            "if": "if x:",
            "print": "print x",
            "do": "do work",
            "done": "done",
            "then": "then",
        }
        self.assertEqual(sorted(lines), sorted(self.lib.CODE_KEYWORDS))
        for keyword, line in sorted(lines.items()):
            with self.subTest(keyword=keyword):
                self.assertIsNone(self.lib.leading_binary(line))

    def test_subject_verified(self):
        rows = [("rpm -qa", "man"), ("cat /etc/os-release", "unverified")]
        self.assertEqual(self.lib.subject_verified(rows, None), "unverified")
        self.assertEqual(self.lib.subject_verified(rows, "rpm"), "man")
        self.assertEqual(self.lib.subject_verified(
            [("grep oops x", "man")], "rpm"), "unverified")
        self.assertEqual(self.lib.subject_verified([], None), "none")


class IndexFreshnessTest(unittest.TestCase):
    """check_index, run in process against a temporary root with a copy of
    deck/cards and an index generated by export.render()."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(TOOLS))
        try:
            import export
            import validate
        finally:
            sys.path.remove(str(TOOLS))
        cls.export, cls.validate = export, validate

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="validate-index-")
        self.root = Path(self.tmp.name)
        cards = self.root / "deck" / "cards"
        shutil.copytree(ROOT / "deck" / "cards", cards)
        _, content = self.export.render(str(cards))
        self.index = self.root / "deck" / "index.jsonl"
        self.index.write_bytes(content.encode("utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def errors(self):
        rep = self.validate.Report()
        self.validate.check_index(rep, self.root)
        return rep.errors

    def test_fresh_index_passes(self):
        self.assertEqual(self.errors(), [])

    def test_mutated_index_fails(self):
        data = bytearray(self.index.read_bytes())
        data[0] = ord("x") if data[0] != ord("x") else ord("y")
        self.index.write_bytes(bytes(data))
        errors = self.errors()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("deck/index.jsonl", errors[0])
        self.assertIn("out of date", errors[0])
        self.assertIn("tools/export.py", errors[0])

    def test_missing_index_fails(self):
        self.index.unlink()
        errors = self.errors()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("deck/index.jsonl", errors[0])
        self.assertIn("missing", errors[0])


if __name__ == "__main__":
    unittest.main()

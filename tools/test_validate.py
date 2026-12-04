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
TOOL_FILES = ["validate.py", "_lib.py", "build.py"]


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="validate-")
        self.root = Path(self.tmp.name)
        (self.root / "tools").mkdir()
        for name in TOOL_FILES:
            shutil.copyfile(TOOLS / name, self.root / "tools" / name)
        shutil.copytree(ROOT / "deck" / "cards", self.root / "deck" / "cards")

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

    def test_topic_performance_in_its_folder_passes(self):
        self.write_card("performance/sample-performance-card.md",
                        self.topic_fixture("sample-performance-card",
                                           "performance"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_topic_live_system_in_its_folder_passes(self):
        self.write_card("live-system/sample-live-system-card.md",
                        self.topic_fixture("sample-live-system-card",
                                           "live-system"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_topic_packages_in_its_folder_passes(self):
        self.write_card("packages/sample-packages-card.md",
                        self.topic_fixture("sample-packages-card",
                                           "packages"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_topic_time_dns_tls_in_its_folder_passes(self):
        self.write_card("time-dns-tls/sample-time-dns-tls-card.md",
                        self.topic_fixture("sample-time-dns-tls-card",
                                           "time-dns-tls"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_topic_ha_cluster_in_its_folder_passes(self):
        self.write_card("ha-cluster/sample-ha-cluster-card.md",
                        self.topic_fixture("sample-ha-cluster-card",
                                           "ha-cluster"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_topic_hardware_in_its_folder_passes(self):
        self.write_card("hardware/sample-hardware-card.md",
                        self.topic_fixture("sample-hardware-card",
                                           "hardware"))
        result = self.run_validator()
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


if __name__ == "__main__":
    unittest.main()

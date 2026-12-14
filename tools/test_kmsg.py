#!/usr/bin/env python3
"""Tests for tools/check-kmsg against a synthetic source tree."""

import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("check_kmsg", str(HERE / "check-kmsg"))
spec = importlib.util.spec_from_loader(loader.name, loader)
kmsg = importlib.util.module_from_spec(spec)
loader.exec_module(kmsg)

# The second literal of a split printk, quotes included, as the kernel writes it.
NEW_END = ('"Killed process %d (%s) total-vm:%lukB, anon-rss:%lukB, file-rss:%lukB, '
           'shmem-rss:%lukB, UID:%u pgtables:%lukB oom_score_adj:%hd\\n"')
OLD_END = ('"Killed process %d (%s) total-vm:%lukB, anon-rss:%lukB, file-rss:%lukB, '
           'shmem-rss:%lukB\\n"')


class KmsgTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        kmsg.CACHE = self.root / "cache"
        self.sources = kmsg.load_sources()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, tag, path, text):
        target = kmsg.CACHE / tag / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def test_found(self):
        self.write("v6.1", "mm/oom_kill.c",
                   "static void x(void)\n{\n\tpr_info(\"Out of memory: \" " + NEW_END + ");\n}\n")
        message = "Out of memory: Killed process 4242 (java) total-vm:1000kB, " \
                  "anon-rss:500kB, file-rss:100kB, shmem-rss:0kB, UID:1000 " \
                  "pgtables:100kB oom_score_adj:0"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)

    def test_changed_when_the_ending_differs(self):
        self.write("v4.18", "mm/oom_kill.c",
                   "static void x(void)\n{\n\tpr_info(\"Out of memory: \" " + OLD_END + ");\n}\n")
        message = "Out of memory: Killed process 4242 (java) total-vm:1000kB, " \
                  "anon-rss:500kB, file-rss:100kB, shmem-rss:0kB, UID:1000 " \
                  "pgtables:100kB oom_score_adj:0"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v4.18", offline=True)
        self.assertEqual(result, "changed", detail)

    def test_absent(self):
        self.write("v6.1", "mm/oom_kill.c", "static void x(void)\n{\n\treturn;\n}\n")
        message = "Killed process 99 (foo) total-vm:1kB"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)

    def test_not_checkable_without_mapping(self):
        message = "some vendor driver said something odd at 12:00"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "not-checkable", detail)

    def test_not_checkable_without_cache(self):
        message = "Killed process 99 (foo) total-vm:1kB"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "not-checkable", detail)
        self.assertIn("no cached source", detail)

    def test_command_is_not_a_message(self):
        for text in ("journalctl -k -b -1 --no-pager", "from drgn.helpers.linux.pid import for_each_task",
                     "crash --osrelease <VMCORE>", "/proc/sys/kernel/tainted"):
            self.assertFalse(kmsg.is_message(text), text)
        for text in ("BUG: unable to handle kernel paging request at ffffffffa0b0c1d0",
                     "INFO: task java:4242 blocked for more than 120 seconds.",
                     "kernel: [ 1234.567890] segfault at 0 ip 00007f sp 00007ff error 4"):
            self.assertTrue(kmsg.is_message(text), text)

    def test_symptom_phrases_are_not_messages(self):
        self.assertFalse(kmsg.is_symptom_text("kernel panic left no dump"))
        self.assertFalse(kmsg.is_symptom_text("no vmcore after panic"))
        self.assertTrue(kmsg.is_symptom_text("Tainted P W O"))
        self.assertTrue(kmsg.is_symptom_text("BUG: unable to handle kernel paging request"))

    def make_card(self, topic, card_id, body):
        return kmsg.lib.Card(path=Path("/cards") / topic / f"{card_id}.md",
                             text="", fm={"id": card_id}, body=body)

    def test_placeholder_spans_are_messages(self):
        for text in (
            "EXT4-fs error (device <DEV>): <FUNC>:<LINE>: comm <COMM>: <REASON>",
            "I/O tag <T> (<CID>) opcode 0x<OP> (<OPNAME>) QID <QID> timeout, "
            "aborting req_op:<NAME>(<N>) size:<N>",
        ):
            self.assertTrue(kmsg.is_message(text), text)

    def test_arrow_and_pipe_command_forms_are_still_rejected(self):
        for text in (
            "error text -> another place",
            "I/O error on <DEV> | tee out.txt",
            "copy <DEV> -> /tmp/out",
        ):
            self.assertFalse(kmsg.is_message(text), text)

    def test_mapped_kernel_log_span_without_keyword_is_a_candidate(self):
        body = "The kernel says `nf_conntrack: table full, dropping packet` here."
        card = self.make_card("kernel-log", "nf", body)
        texts = [item["text"] for item in kmsg.card_candidates([card], self.sources)]
        self.assertIn("nf_conntrack: table full, dropping packet", texts)

    def test_mapped_system_log_span_without_keyword_is_a_candidate(self):
        body = "Text `<FUNC>: <N> callbacks suppressed` in a service log."
        card = self.make_card("system-log", "svc", body)
        texts = [item["text"] for item in kmsg.card_candidates([card], self.sources)]
        self.assertIn("<FUNC>: <N> callbacks suppressed", texts)

    def test_unmapped_kernel_log_span_still_needs_the_keyword_gate(self):
        body = "Text `some vendor message with no family row` in the log."
        card = self.make_card("kernel-log", "vendor", body)
        self.assertEqual(kmsg.card_candidates([card], self.sources), [])

    def test_mapped_span_on_another_topic_is_not_a_candidate(self):
        body = "See `nf_conntrack: table full, dropping packet` in the dump."
        card = self.make_card("vmcore", "dump", body)
        self.assertEqual(kmsg.card_candidates([card], self.sources), [])

    def test_signature_cuts_at_a_variable(self):
        sig = kmsg.signature("BUG: unable to handle kernel paging request at ffffffffa0b0c1d0")
        self.assertEqual(sig, "BUG: unable to handle kernel paging request at")
        self.assertIsNone(kmsg.signature("short text"))

    # -- B4: one check per distinct tag -------------------------------------

    def test_checks_are_keyed_by_distinct_tag(self):
        tag_groups = kmsg.distinct_tags(kmsg.load_releases())
        self.assertEqual(len(tag_groups), 7)
        self.assertEqual(dict(tag_groups)["v6.12"], ["rhel10", "sles16", "debian13"])
        self.assertEqual(dict(tag_groups)["v6.4"], ["sles15sp6", "sles15sp7"])
        records = kmsg.check_messages(
            [{"id": "c", "where": "body", "text": "Killed process 99 (foo) total-vm:1kB"}],
            self.sources, tag_groups, offline=True)
        self.assertEqual(len(records[0]["checks"]), 7)
        self.assertEqual([check["tag"] for check in records[0]["checks"]],
                         ["v4.18", "v5.14", "v6.12", "v6.4", "v6.1", "v5.15", "v6.8"])

    def test_markdown_lists_shared_releases_in_one_cell(self):
        tag_groups = kmsg.distinct_tags(kmsg.load_releases())
        records = kmsg.check_messages(
            [{"id": "c", "where": "body", "text": "Killed process 99 (foo) total-vm:1kB"}],
            self.sources, tag_groups, offline=True)
        text = kmsg.render_markdown(records, kmsg.load_releases(), tag_groups)
        self.assertIn("| rhel10, sles16, debian13 | v6.12 |", text)
        self.assertIn("| sles15sp6, sles15sp7 | v6.4 |", text)
        self.assertIn("7 distinct tags over 10 release bases", text)

    # -- B5: fixture input ---------------------------------------------------

    def test_fixture_kernel_line_is_stripped_and_checked(self):
        line = ("2026-12-01T03:22:11.114002+00:00 host-a kernel: [ 4820.114002] "
                "Out of memory: Killed process 4242 (java) total-vm:1000kB, "
                "anon-rss:500kB, file-rss:100kB, shmem-rss:0kB, UID:1000 "
                "pgtables:100kB oom_score_adj:0")
        kind, text = kmsg.parse_fixture_line(line)
        self.assertEqual(kind, "kernel")
        self.assertNotIn("host-a", text)
        self.assertNotIn("kernel:", text)
        self.assertTrue(text.startswith("[ 4820.114002] "))
        self.write("v6.1", "mm/oom_kill.c",
                   "static void x(void)\n{\n\tpr_info(\"Out of memory: \" " + NEW_END + ");\n}\n")
        records = kmsg.check_fixtures(
            [{"fixture": "fx", "line": 1, "where": kind, "text": text}],
            self.sources, [("v6.1", ["debian12"])], offline=True)
        self.assertEqual(records[0]["checks"][0]["result"], "found",
                         records[0]["checks"][0]["detail"])

    def test_userspace_fixture_line_is_listed_unchecked(self):
        line = "2026-12-01T03:22:12.441002+00:00 host-a app[6220]: report text: run it"
        kind, text = kmsg.parse_fixture_line(line)
        self.assertEqual(kind, "userspace")
        self.assertEqual(text, "app[6220]: report text: run it")
        records = kmsg.check_fixtures(
            [{"fixture": "fx", "line": 2, "where": kind, "text": text}],
            self.sources, [("v6.1", ["debian12"])], offline=True)
        self.assertEqual(records[0]["checks"][0]["result"], "unchecked")
        text_md = kmsg.render_markdown([], kmsg.load_releases(),
                                       [("v6.1", ["debian12"])], records)
        self.assertIn("| unchecked |", text_md)

    def test_fixture_lines_reads_log_txt(self):
        folder = self.root / "logs" / "fx"
        folder.mkdir(parents=True)
        (folder / "log.txt").write_text(
            "2026-12-01T03:22:11.114002+00:00 host-a kernel: [ 1.000000] nf_conntrack: "
            "table full, dropping packet\n"
            "2026-12-01T03:22:12.441002+00:00 host-a systemd[1]: Started Application daemon.\n",
            encoding="utf-8")
        lines = kmsg.fixture_lines(self.root / "logs")
        self.assertEqual([line["where"] for line in lines], ["kernel", "userspace"])
        self.assertEqual(lines[0]["text"], "[ 1.000000] nf_conntrack: table full, dropping packet")


if __name__ == "__main__":
    unittest.main()

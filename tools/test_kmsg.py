#!/usr/bin/env python3
"""Tests for tools/check-kmsg against a synthetic source tree."""

import importlib.machinery
import importlib.util
import json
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

    # -- N11: word-window fallback (T167 fix B3) -----------------------------

    BUG_C = (
        'static void report_bug(unsigned long bugaddr)\n{\n'
        '\tpr_crit("Kernel BUG at %pB [verbose debug info unavailable]\\n",\n'
        '\t\t(void *)bugaddr);\n}\n')

    FAULT_418 = (
        'static void no_context(struct pt_regs *regs, unsigned long error_code,\n'
        '\t\t       unsigned long address)\n{\n'
        '\tpr_alert("BUG: unable to handle kernel %s at %px\\n",\n'
        '\t\t address < PAGE_SIZE ? "NULL pointer dereference" : "paging request",\n'
        '\t\t (void *)address);\n}\n')

    FAULT_514 = (
        'static void no_context(struct pt_regs *regs, unsigned long error_code,\n'
        '\t\t       unsigned long address)\n{\n'
        '\tpr_alert("BUG: unable to handle page fault for address: %px\\n",\n'
        '\t\t (void *)address);\n}\n')

    SHOW_SIGNAL = (
        'static void show_signal(struct task_struct *tsk, struct pt_regs *regs)\n{\n'
        '\tpr_info("%s[%d] %s%s ip:%lx sp:%lx error:%lx",\n'
        '\t\ttsk->comm, 0, type, desc, regs->ip, regs->sp, error_code);\n}\n')

    GATE = {"match": "x", "path": "mm/oom_kill.c", "note": ""}

    def test_bug_headline_words_are_found_in_the_literal(self):
        self.write("v6.1", "lib/bug.c", self.BUG_C)
        source = kmsg.pick_source("Kernel BUG at verbose debug info unavailable", self.sources)
        result, detail = kmsg.check_message(
            "Kernel BUG at verbose debug info unavailable", source, "v6.1", offline=True)
        self.assertEqual(result, "found-words", detail)
        result, detail = kmsg.check_message(
            "Kernel BUG at <SYMBOL> [verbose debug info unavailable]", source, "v6.1",
            offline=True)
        self.assertEqual(result, "found", detail)

    def test_fault_headlines_fill_a_string_argument(self):
        self.write("v4.18", "arch/x86/mm/fault.c", self.FAULT_418)
        self.write("v5.14", "arch/x86/mm/fault.c", self.FAULT_514)
        for message in ("BUG: unable to handle kernel paging request at",
                        "BUG: unable to handle kernel NULL pointer dereference at"):
            source = kmsg.pick_source(message, self.sources)
            result, detail = kmsg.check_message(message, source, "v4.18", offline=True)
            self.assertEqual(result, "found-words", detail)
            self.assertIn("filled in", detail)
            result, detail = kmsg.check_message(message, source, "v5.14", offline=True)
            self.assertEqual(result, "changed", detail)

    def test_string_macro_joined_to_a_literal_is_found(self):
        filler = "".join(f"\t/* line {number} */\n" for number in range(60))
        text = (
            '#define GPFSTR "general protection fault"\n\n'
            'static void exc_general_protection(struct pt_regs *regs)\n{\n'
            '\tchar desc[sizeof(GPFSTR) + 50 + 2*sizeof(unsigned long) + 1] = GPFSTR;\n'
            + filler
            + '\t\tsnprintf(desc, sizeof(desc), "segment-related " GPFSTR);\n'
            '}\n')
        message = "segment-related general protection fault"
        source = kmsg.pick_source(message, self.sources)
        self.write("v6.1", "arch/x86/kernel/traps.c", text)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)

        self.write("v6.1", "arch/x86/kernel/traps.c",
                   text.replace('#define GPFSTR "general protection fault"\n\n', ""))
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)

        self.write("v6.1", "arch/x86/kernel/traps.c",
                   '#define GPFSTR "general protection fault"\n'
                   'static void x(void)\n{\n'
                   '\tchar d[] = "segment-related ";\n'
                   '\tchar e[] = GPFSTR;\n}\n')
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)

    def test_truncated_head_is_unchecked_when_not_a_literal(self):
        self.write("v6.1", "arch/x86/kernel/traps.c", self.SHOW_SIGNAL)
        for message in ("general protection fault ip:...",
                        "<COMM>[<PID>] general protection fault ip:..."):
            source = kmsg.pick_source(message, self.sources)
            result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
            self.assertEqual(result, "unchecked", detail)
            self.assertIn("truncated", detail)
            # A placeholder-led head has no literal signature (C-1); before C-1
            # the literal "<COMM>[<PID>]" head gave changed or absent for it.
            self.assertTrue(any(word in detail for word in
                                ("changed", "absent", "too generic to have a signature")),
                            detail)

        self.write("v6.1", "arch/x86/kernel/traps.c",
                   'static void show_signal(void)\n{\n'
                   '\tpr_info("%s general protection fault ip:%lx sp:%lx",\n'
                   '\t\tcomm, regs->ip, regs->sp);\n}\n')
        source = kmsg.pick_source("general protection fault ip:...", self.sources)
        result, detail = kmsg.check_message("general protection fault ip:...", source,
                                            "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertTrue(detail.startswith("head only"), detail)

    def test_drift_rows_do_not_flip_to_found_words(self):
        self.write("v4.18", "arch/x86/mm/fault.c",
                   'static void no_context(unsigned long address)\n{\n'
                   '\tpr_alert("BUG: unable to handle kernel %s at %px\\n",\n'
                   '\t\t (void *)address);\n'
                   '\tpaging = "paging request";\n}\n')
        message = "BUG: unable to handle kernel paging request at"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v4.18", offline=True)
        self.assertEqual(result, "changed", detail)

        self.write("v4.18", "drivers/net/bonding/bond_main.c",
                   'pr_info("link status definitely up for interface %s, %u Mbps %s duplex\\n",\n'
                   '\tslave->dev->name, slave->speed, slave->duplex ? "full" : "half");\n')
        message = "link status definitely up, %u Mbps %s duplex"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v4.18", offline=True)
        self.assertEqual(result, "changed", detail)

        self.write("v5.14", "fs/xfs/xfs_fsops.c",
                   'xfs_alert(mp, "Log I/O Error (0x%x) detected at %pS (%s:%d). '
                   'Shutting down filesystem", error, __this_address, __func__, __LINE__);\n')
        message = "Log I/O Error Detected.  Shutting down filesystem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v5.14", offline=True)
        self.assertEqual(result, "changed", detail)

        self.write("v6.8", "net/sched/sch_generic.c",
                   'pr_err("NETDEV WATCHDOG: CPU: %d: transmit queue %u timed out %u ms\\n",\n'
                   '\tq->dev->cpu, q->dev->qdisc->limit, jiffies_to_msecs(jiffies - dev->trans_start));\n')
        message = "NETDEV WATCHDOG: %s (%s): transmit queue %u timed out"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.8", offline=True)
        self.assertEqual(result, "absent", detail)

        self.write("v6.1", "mm/oom_kill.c",
                   '/* alpha/beta gamma delta */\nstatic void x(void)\n{\n\treturn;\n}\n')
        result, detail = kmsg.check_message("alpha beta gamma delta", self.GATE, "v6.1",
                                            offline=True)
        self.assertEqual(result, "absent", detail)

        self.write("v6.1", "mm/oom_kill.c",
                   'static void x(void)\n{\n\tpr_info("alpha beta");\n'
                   '\tpr_info("gamma delta");\n}\n')
        result, detail = kmsg.check_message("alpha beta gamma delta", self.GATE, "v6.1",
                                            offline=True)
        self.assertEqual(result, "absent", detail)

    def test_fewer_than_four_words_gets_no_fallback(self):
        self.write("v6.1", "mm/oom_kill.c", 'pr_info("alpha beta gamma delta\\n");\n')
        result, detail = kmsg.check_message("0x1000 alpha beta gamma", self.GATE, "v6.1",
                                            offline=True)
        self.assertEqual(result, "not-checkable", detail)
        result, detail = kmsg.check_message("0x1000 alpha beta gamma delta", self.GATE,
                                            "v6.1", offline=True)
        self.assertEqual(result, "found-words", detail)

    def test_no_signature_quote_gets_the_fallback(self):
        self.write("v6.1", "mm/oom_kill.c",
                   'pr_warn("%s invoked oom-killer: gfp_mask=%#x(%pGg), order=%d, '
                   'oom_score_adj=%hd\\n", current->comm, gfp_mask, order, ...);\n')
        message = "<COMM> invoked oom-killer: gfp_mask=<MASK>, order=<ORDER>"
        source = kmsg.pick_source(kmsg.strip_prefix(message), self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found-words", detail)
        result, detail = kmsg.check_message(message, source, "v4.18", offline=True)
        self.assertEqual(result, "not-checkable", detail)
        result, detail = kmsg.check_message(message, self.GATE, "v5.14", offline=True)
        self.assertEqual(result, "not-checkable", detail)
        result, detail = kmsg.check_message(message, None, "v6.1", offline=True)
        self.assertEqual(result, "not-checkable", detail)

    def test_a_found_quote_never_downgrades(self):
        self.write("v6.1", "mm/oom_kill.c",
                   "static void x(void)\n{\n\tpr_info(\"Out of memory: \" " + NEW_END + ");\n}\n")
        message = "Out of memory: Killed process 4242 (java) total-vm:1000kB, " \
                  "anon-rss:500kB, file-rss:100kB, shmem-rss:0kB, UID:1000 " \
                  "pgtables:100kB oom_score_adj:0"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)

    def test_quote_words_keep_literals_and_drop_data(self):
        self.assertEqual(kmsg.quote_words("BUG: unable to handle kernel <ADDR> at"),
                         ["bug", "unable", "to", "handle", "kernel", "at"])
        self.assertEqual(kmsg.quote_words("%s: Failing path %s."), ["failing", "path"])
        self.assertEqual(kmsg.quote_words("process 4242 killed"), ["process", "killed"])
        self.assertEqual(kmsg.quote_words("I/O segment-related Kernel BUG"),
                         ["i", "o", "segment", "related", "kernel", "bug"])

    def test_source_words_drop_specifiers_and_escapes(self):
        self.assertEqual(
            kmsg.words("Kernel BUG at %pB [verbose debug info unavailable]\\n"),
            ["kernel", "bug", "at", "verbose", "debug", "info", "unavailable"])
        self.assertEqual(kmsg.words("0x%lx"), [])
        self.assertEqual(kmsg.words("100%% done\\tnow"), ["100", "done", "now"])

    def test_cut_at_ellipsis(self):
        self.assertEqual(kmsg.cut_at_ellipsis("general protection fault...: <ERR>"),
                         ("general protection fault", True))
        self.assertEqual(kmsg.cut_at_ellipsis("fault…: x"), ("fault", True))
        self.assertEqual(kmsg.cut_at_ellipsis("error message received from ..."),
                         ("error message received from", True))
        self.assertEqual(kmsg.cut_at_ellipsis("no ellipsis"), ("no ellipsis", False))

    def test_source_statements(self):
        self.assertEqual(kmsg.source_statements('f("a" "b");'), [["ab"]])
        self.assertEqual(kmsg.source_statements('f("a"); g("b");'), [["a"], ["b"]])
        self.assertEqual(kmsg.source_statements('f("a" /* c */ "b");'), [["ab"]])
        self.assertEqual(kmsg.source_statements('f("a;b");'), [["a;b"]])
        self.assertEqual(kmsg.source_statements('/* "a"\n b */ f("c");'), [["c"]])
        self.assertEqual(kmsg.source_statements('f("a" + "b");'), [["a", "b"]])

    def test_source_statements_comment_after_text(self):
        self.assertEqual(kmsg.source_statements('f("a", /* c */ "b");'), [["a", "b"]])

    def test_fixture_text_with_ellipsis_is_not_cut(self):
        self.write("v6.1", "arch/x86/kernel/traps.c",
                   'pr_info("%s general protection fault ip:%lx sp:%lx",\n'
                   '\tcomm, regs->ip, regs->sp);\n')
        records = kmsg.check_fixtures(
            [{"fixture": "fx", "line": 1, "where": "kernel",
              "text": "general protection fault ip:... more"}],
            self.sources, [("v6.1", ["debian12"])], offline=True)
        self.assertEqual(records[0]["checks"][0]["result"], "changed",
                         records[0]["checks"][0]["detail"])

    def test_report_shows_found_words_and_unchecked(self):
        tag_groups = [("v6.1", ["debian12"])]
        records = [{"id": "c", "where": "body", "text": "quote", "source": "lib/bug.c",
                    "checks": [{"tag": "v6.1", "releases": ["debian12"],
                                "result": "found-words",
                                "detail": "Kernel BUG at ...; full quote: changed"}]}]
        fixtures = [{"fixture": "fx", "line": 1, "where": "kernel", "text": "quote",
                     "checks": [{"tag": "v6.1", "releases": ["debian12"],
                                 "result": "unchecked",
                                 "detail": "truncated phrase (...)"}]}]
        text = kmsg.render_markdown(records, kmsg.load_releases(), tag_groups, fixtures)
        self.assertIn("- found-words: 1", text)
        self.assertIn("- unchecked: 1", text)
        self.assertIn("| found-words |", text)
        self.assertIn('"result": "found-words"', json.dumps(records))

    # -- N13: B6 rows for strings confirmed in the cache ---------------------

    N13_ROWS = [
        ("link status up again after", "drivers/net/bonding/bond_main.c"),
        ("now running without any active interface!", "drivers/net/bonding/bond_main.c"),
        ("link becomes ready", "net/ipv6/addrconf.c"),
        ("PF: error_code", "arch/x86/mm/fault.c"),
        ("kernel tried to execute NX-protected page", "arch/x86/mm/fault.c"),
        ("unable to execute userspace code (SMEP?)", "arch/x86/mm/fault.c"),
        ("IDT:", "arch/x86/mm/fault.c"),
        ("Log I/O Error", "fs/xfs/xfs_fsops.c"),
        ("Corruption of in-memory data", "fs/xfs/xfs_fsops.c"),
        ("Metadata I/O Error", "fs/xfs/xfs_fsops.c"),
        ("Block device removal", "fs/xfs/xfs_fsops.c"),
        ("PCI_STATUS read failed", "drivers/nvme/host/pci.c"),
    ]

    def test_n13_rows_parse_with_a_cache_note(self):
        by_match = {row["match"]: row for row in self.sources}
        for match, path in self.N13_ROWS:
            self.assertIn(match, by_match, match)
            self.assertEqual(by_match[match]["path"], path, match)
            self.assertIn("confirmed in cache at", by_match[match]["note"], match)

    def test_n13_rows_are_found_in_a_matching_source(self):
        for match, path in self.N13_ROWS:
            message = match + " extra words here"
            self.write("v6.1", path, f'pr_info("{message}\\n");\n')
            source = kmsg.pick_source(message, self.sources)
            self.assertIsNotNone(source, match)
            self.assertEqual(source["path"], path, match)
            result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
            self.assertEqual(result, "found", f"{match}: {detail}")

    def test_longest_match_prefers_the_specific_n13_row(self):
        source = kmsg.pick_source("XFS (dm-0): Corruption of in-memory data (0x1)",
                                  self.sources)
        self.assertIsNotNone(source)
        self.assertEqual(source["match"], "Corruption of in-memory data")
        self.assertEqual(source["path"], "fs/xfs/xfs_fsops.c")
        general = kmsg.pick_source("XFS (dm-0): a plain prefix only", self.sources)
        self.assertEqual(general["path"], "fs/xfs/xfs_message.c")

    def test_deferred_strings_have_no_row_and_are_not_checkable(self):
        for message in ("TCP: out of memory",):
            self.assertIsNone(kmsg.pick_source(message, self.sources), message)
            result, detail = kmsg.check_message(message, None, "v6.1", offline=True)
            self.assertEqual(result, "not-checkable", detail)

    # -- N15: the martian and TCP memory rows point at the formatting file -----

    N15_ROWS = [
        ("martian source", "net/ipv4/route.c"),
        ("consider tuning tcp_mem", "net/ipv4/tcp.c"),
        ("too many orphaned sockets", "net/ipv4/tcp.c"),
    ]

    def test_n15_rows_parse_with_a_cache_note_and_are_found(self):
        by_match = {row["match"]: row for row in self.sources}
        for match, path in self.N15_ROWS:
            self.assertIn(match, by_match, match)
            self.assertEqual(by_match[match]["path"], path, match)
            self.assertIn("confirmed in cache at", by_match[match]["note"], match)
            message = match + " extra words here"
            self.write("v6.1", path, f'pr_info("{message}\\n");\n')
            source = kmsg.pick_source(message, self.sources)
            self.assertIsNotNone(source, match)
            result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
            self.assertEqual(result, "found", f"{match}: {detail}")

    def test_n15_rows_do_not_shadow_existing_records(self):
        # The re-pointed rows help the three messages and leave every other
        # mapped family on the row it resolved to before.
        cases = {
            "TCP: out of memory -- consider tuning tcp_mem": "net/ipv4/tcp.c",
            "TCP: too many orphaned sockets": "net/ipv4/tcp.c",
            "martian source 10.0.0.1 from 10.0.0.2, on dev eth0": "net/ipv4/route.c",
            "Out of memory: Killed process 4242 (java) total-vm:1000kB":
                "mm/oom_kill.c",
            "Memory cgroup out of memory: Killed process 1 (x)":
                "mm/oom_kill.c",
            "TCP: request_sock_TCP: Possible SYN flooding on port 80":
                "net/ipv4/tcp_minisocks.c",
            "time wait bucket table overflow": "net/ipv4/tcp_minisocks.c",
        }
        for message, path in cases.items():
            source = kmsg.pick_source(message, self.sources)
            self.assertIsNotNone(source, message)
            self.assertEqual(source["path"], path, message)


    # -- C-1: pr_fmt prefix and placeholder signatures ------------------------

    TCP_PR_FMT = ('#define pr_fmt(fmt) "TCP: " fmt\n\n'
                  'static void x(void)\n{\n'
                  '\tpr_err("out of memory -- consider tuning tcp_mem\\n");\n}\n')

    NVME = {"match": "x", "path": "drivers/nvme/host/pci.c", "note": ""}

    def test_pr_fmt_prefix_is_stripped_before_the_check(self):
        self.write("v6.1", "net/ipv4/tcp.c", self.TCP_PR_FMT)
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        self.assertEqual(source["path"], "net/ipv4/tcp.c")
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_pr_fmt_prefix_is_not_stripped_when_it_differs(self):
        self.write("v6.1", "net/ipv4/tcp.c", self.TCP_PR_FMT.replace('"TCP: "', '"UDP: "'))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('#define pr_fmt(fmt) "TCP: " fmt\n\n', ""))
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)

    def test_pr_fmt_longer_macro_and_literal_prefix(self):
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        # A longer macro is not a match for the shorter quoted prefix: no strip, no false hit.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('"TCP: "', '"TCP: memory: "'))
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)
        # No pr_fmt, but the prefix is a literal in the string: still found, nothing stripped.
        self.write("v6.1", "net/ipv4/tcp.c",
                   'static void x(void)\n{\n'
                   '\tpr_err("TCP: out of memory -- consider tuning tcp_mem\\n");\n}\n')
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertNotIn("stripped", detail)

    # C-2 limitation, P-1: the strip applies only at a pr_* or net_*_ratelimited call.

    def test_pr_fmt_bare_printk_is_not_stripped(self):
        # C-2 stub: printk(KERN_ERR ...) in a pr_fmt("TCP: ") file. Was found before P-1.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('\tpr_err("out of memory -- consider tuning tcp_mem\\n");',
                                           '\tprintk(KERN_ERR "out of memory -- consider tuning tcp_mem\\n");'))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_pr_info_call_site_is_stripped(self):
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace("pr_err(", "pr_info("))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_pr_fmt_net_ratelimited_call_site_is_stripped(self):
        # The real tcp.c line at every tag (net_info_ratelimited, not pr_info).
        self.write("v6.1", "net/ipv4/tcp.c",
                   '#define pr_fmt(fmt) "TCP: " fmt\n\n'
                   'static void x(void)\n{\n'
                   '\tif (out_of_socket_memory)\n'
                   '\t\tnet_info_ratelimited("out of memory -- consider tuning tcp_mem\\n");\n}\n')
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_pr_fmt_dev_err_call_site_is_not_stripped(self):
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('\tpr_err("out of memory -- consider tuning tcp_mem\\n");',
                                           '\tdev_err(dev, "out of memory -- consider tuning tcp_mem\\n");'))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_strip_needs_an_applying_call_in_the_file(self):
        # A bare printk of the same text does not block a pr_err of it: the pr_err applies.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT + 'static void y(void)\n{\n'
                   '\tprintk(KERN_ERR "out of memory -- consider tuning tcp_mem\\n");\n}\n')
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    # -- P-FX: a closed call stops owning literals; a directive line resets --

    P2_CASE1 = ('\tdev_err(dev, "%s", pr_state(x) ? '
                '"out of memory -- consider tuning tcp_mem\\n" : "z");\n')

    P2_CASE2 = ('#define LOG() pr_err(fmt)\n'
                'static const char *m = "out of memory -- consider tuning tcp_mem\\n";\n')

    def test_pr_fmt_nested_pr_state_inside_dev_err_is_not_stripped(self):
        # P-2 case 1: the nested pr_state( must not hand the literal to pr_*.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('\tpr_err("out of memory -- consider tuning tcp_mem\\n");',
                                           self.P2_CASE1))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_closed_define_call_does_not_own_the_next_literal(self):
        # P-2 case 2: a #define body's pr_err must not carry over to the next statement.
        self.write("v6.1", "net/ipv4/tcp.c",
                   '#define pr_fmt(fmt) "TCP: " fmt\n\n' + self.P2_CASE2)
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)
        # No pr_fmt at all: the literal is not prefixed, so it is checked as written.
        self.write("v6.1", "net/ipv4/tcp.c", self.P2_CASE2)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_unclosed_define_call_does_not_carry_over(self):
        self.write("v6.1", "net/ipv4/tcp.c",
                   '#define pr_fmt(fmt) "TCP: " fmt\n\n'
                   '#define LOG(x) pr_err(x\n'
                   'static const char *m = "out of memory -- consider tuning tcp_mem\\n";\n')
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_positive_controls_stay_found(self):
        # pr_info and net_info_ratelimited still apply the prefix: found, with the note.
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        for call in ('\tpr_info("out of memory -- consider tuning tcp_mem\\n");\n',
                     '\tnet_info_ratelimited("out of memory -- consider tuning tcp_mem\\n");\n'):
            self.write("v6.1", "net/ipv4/tcp.c",
                       self.TCP_PR_FMT.replace('\tpr_err("out of memory -- consider tuning tcp_mem\\n");\n',
                                               call))
            result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
            self.assertEqual(result, "found", detail)
            self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_pr_fmt_outer_pr_call_owns_a_nested_call_literal(self):
        # The outermost call decides: pr_info is open around helper(x), so LIT is its.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace(
                       '\tpr_err("out of memory -- consider tuning tcp_mem\\n");\n',
                       '\tpr_info("%s", helper(x) ? '
                       '"out of memory -- consider tuning tcp_mem\\n" : "z");\n'))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_preprocessor_if_line_does_not_reset_an_open_call(self):
        # An #if inside an open pr_info argument list keeps pr_info for the literal after it.
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace(
                       '\tpr_err("out of memory -- consider tuning tcp_mem\\n");\n',
                       '\tpr_info("%s",\n#if DEBUG\n\t\tdev_name,\n#endif\n'
                       '\t\t"out of memory -- consider tuning tcp_mem\\n");\n'))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        result, detail = kmsg.check_message(message, source, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    # -- K-1b: character literals are tokens, not parentheses --------------------

    def check_tcp_call(self, call):
        """Stub tcp.c with one call line in place of the pr_err, return the verdict."""
        self.write("v6.1", "net/ipv4/tcp.c",
                   self.TCP_PR_FMT.replace('\tpr_err("out of memory -- consider tuning tcp_mem\\n");\n',
                                           call))
        message = "TCP: out of memory -- consider tuning tcp_mem"
        source = kmsg.pick_source(message, self.sources)
        return kmsg.check_message(message, source, "v6.1", offline=True)

    def test_pr_fmt_char_literal_close_paren_does_not_hide_nested_pr_state(self):
        # P-2b residual: the ')' char argument must not pop dev_err early, so the
        # literal under pr_state( still belongs to dev_err and is not stripped.
        result, detail = self.check_tcp_call(
            '\tdev_err(d, "%c%s", \')\', pr_state(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_pr_fmt_char_literal_open_paren_keeps_the_outer_call(self):
        # '(' is a char constant, not a call: the outer dev_err is still the open
        # call that owns the literal, so absent is the truthful verdict.
        result, detail = self.check_tcp_call(
            '\tdev_err(d, "%c%s", \'(\', pr_state(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)
        # The same char in a pr_info call: the outer pr_info owns the literal: found.
        result, detail = self.check_tcp_call(
            '\tpr_info("%c%s", \'(\', helper(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_pr_fmt_escaped_quote_char_literal_does_not_break_the_next_literal(self):
        # '\'' is one char literal; the real literal after it is still seen under pr_info.
        result, detail = self.check_tcp_call(
            '\tpr_info("%c%s", \'\\\'\', "out of memory -- consider tuning tcp_mem\\n");\n')
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    def test_literal_call_groups_skip_char_literals(self):
        self.assertEqual(
            kmsg.literal_call_groups('dev_err(d, "%c%s", \')\', pr_state(x ? "b" : "z"));'),
            [["dev_err", "%c%s"], ["dev_err", "b"], ["dev_err", "z"]])
        self.assertEqual(kmsg.literal_call_groups("f('\\'', \"a\"); pr_err(\"b\");"),
                         [["f", "a"], ["pr_err", "b"]])
        self.assertEqual(kmsg.literal_call_groups("f('\\\\', '\\x41', '(') ; \"c\";"),
                         [[None, "c"]])

    def test_literal_call_groups_outermost_open_call_decides(self):
        self.assertEqual(kmsg.literal_call_groups('pr_info("a", f(x) ? "b" : "c");'),
                         [["pr_info", "a"], ["pr_info", "b"], ["pr_info", "c"]])
        self.assertEqual(kmsg.literal_call_groups('dev_err(d, "%s", g(x) ? "b" : "c");'),
                         [["dev_err", "%s"], ["dev_err", "b"], ["dev_err", "c"]])
        self.assertEqual(kmsg.literal_call_groups('if (x) pr_info("a");'),
                         [["pr_info", "a"]])
        self.assertEqual(kmsg.literal_call_groups('#define M(x) pr_err(x)\n"b";'),
                         [[None, "b"]])

    def test_literal_call_groups_name_the_format_call(self):
        self.assertEqual(kmsg.literal_call_groups('pr_err("a" "b"); dev_err(d, "c");'),
                         [["pr_err", "ab"], ["dev_err", "c"]])
        self.assertEqual(kmsg.literal_call_groups('net_info_ratelimited("x\\n");'),
                         [["net_info_ratelimited", "x\\n"]])
        self.assertEqual(kmsg.literal_call_groups('f("a" /* pr_info( */ "b");'),
                         [["f", "ab"]])

    def test_placeholder_is_substituted_in_the_signature(self):
        self.assertEqual(kmsg.signature("Abort status: 0x<STATUS>"), "Abort status")
        self.assertEqual(
            kmsg.signature("controller is down; will reset: CSTS=0x<CSTS>, PCI_STATUS=0x<STATUS>"),
            "controller is down; will reset")
        self.assertIsNone(kmsg.signature("I/O <REQ> QID <QID> timeout, aborting"))

    def test_placeholder_false_absent_is_now_found(self):
        self.write("v6.1", "drivers/nvme/host/pci.c",
                   'static void x(void)\n{\n'
                   '\tpr_err("Abort status: 0x%x\\n", status);\n}\n')
        message = "Abort status: 0x<STATUS>"
        result, detail = kmsg.check_message(message, self.NVME, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)

        self.write("v6.1", "drivers/nvme/host/pci.c",
                   'static void x(void)\n{\n'
                   '\tpr_err("controller is down; will reset: CSTS=0x%x, PCI_STATUS=0x%hx\\n",\n'
                   '\t\tcsts, pci_status);\n}\n')
        message = "controller is down; will reset: CSTS=0x<CSTS>, PCI_STATUS=0x<STATUS>"
        result, detail = kmsg.check_message(message, self.NVME, "v6.1", offline=True)
        self.assertEqual(result, "found", detail)

    def test_genuinely_absent_placeholder_message_stays_absent(self):
        self.write("v6.1", "drivers/nvme/host/pci.c",
                   'static void x(void)\n{\n'
                   '\tpr_err("Command status: 0x%x\\n", status);\n}\n')
        result, detail = kmsg.check_message("Abort status: 0x<STATUS>", self.NVME, "v6.1",
                                            offline=True)
        self.assertEqual(result, "absent", detail)


    # -- N14: user-space tool messages and command starts ---------------------

    CRASH_WARNING = "WARNING: kernel version inconsistency between vmlinux and dumpfile"

    def test_userspace_tool_message_gets_one_unchecked_check(self):
        card = self.make_card("vmcore", "crash", f"Text `{self.CRASH_WARNING}` here.")
        messages = kmsg.card_candidates([card], self.sources)
        self.assertEqual([item["text"] for item in messages], [self.CRASH_WARNING])
        tag_groups = kmsg.distinct_tags(kmsg.load_releases())
        records = kmsg.check_messages(messages, self.sources, tag_groups, offline=True)
        checks = records[0]["checks"]
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0]["tag"], "n/a")
        self.assertEqual(checks[0]["releases"], [])
        self.assertEqual(checks[0]["result"], "unchecked")
        self.assertIn("user-space tool (crash)", checks[0]["detail"])
        text = kmsg.render_markdown(records, kmsg.load_releases(), tag_groups)
        self.assertIn("user-space tool", text)

    def test_load_and_memcheck_commands_are_not_messages(self):
        for text in ("stress-ng --cpu <N> --timeout <T>",
                     "stress-ng --vm <N> --vm-bytes <SIZE> --timeout <T>",
                     "valgrind -q --leak-check=full --track-origins=yes "
                     "--error-exitcode=9 ."):
            self.assertFalse(kmsg.is_message(text), text)

    # -- CK-1: the 4 command records, the splitter and prefixed literals ------

    # The three stress-ng rows of performance/stress-ng-load-generation-and-safety-
    # limits and the valgrind row of process-core/valgrind-memcheck-report-decode,
    # as the whole-deck report of 2026-12-14 recorded them.
    COMMAND_RECORDS = (
        "stress-ng --cpu <N> --timeout <T>",
        "stress-ng --vm <N> --vm-bytes <SIZE> --timeout <T>",
        "stress-ng --hdd <N> --temp-path <DIR> --timeout <T>",
        "valgrind -q --leak-check=full --track-origins=yes --error-exitcode=9 ./<BIN>",
    )

    def test_the_four_command_records_are_not_message_candidates(self):
        # After: each card row is a command, so no record and no not-checkable noise.
        stress = "\n".join(f"Text `{text}` here." for text in self.COMMAND_RECORDS[:3])
        cards = [self.make_card("performance", "stress-ng-load-generation-and-safety-limits",
                                stress),
                 self.make_card("process-core", "valgrind-memcheck-report-decode",
                                f"Text `{self.COMMAND_RECORDS[3]}` here.")]
        self.assertEqual(kmsg.card_candidates(cards, self.sources), [])
        # Before: without the two names the `timeout` and `error` keywords made each
        # row a message, and the whole-deck report held 4 unmapped not-checkable records.
        saved = kmsg.COMMAND_STARTS
        kmsg.COMMAND_STARTS = tuple(name for name in saved
                                    if name not in ("stress-ng", "valgrind"))
        try:
            for text in self.COMMAND_RECORDS:
                self.assertTrue(kmsg.is_message(text), text)
        finally:
            kmsg.COMMAND_STARTS = saved
        self.assertEqual(len(kmsg.card_candidates(cards, self.sources)), 0)

    def test_char_literal_semicolon_does_not_split_a_statement(self):
        self.assertEqual(kmsg.source_statements('f("a", \';\', "b");'), [["a", "b"]])
        self.assertEqual(kmsg.source_statements('case \';\': f("a" "b"); break;'),
                         [["ab"]])
        self.assertEqual(kmsg.source_statements('switch (c) { case \'{\': f("a" "b"); }'),
                         [["ab"]])
        # A real statement boundary still splits.
        self.assertEqual(kmsg.source_statements('f(\';\', "a"); g("b");'),
                         [["a"], ["b"]])

    def test_char_literal_semicolon_keeps_the_fill_in_one_statement(self):
        # The `%s` fill needs the format and the argument in one statement; a `;`
        # character literal between them must not split that statement.
        self.write("v6.1", "mm/oom_kill.c",
                   'static void x(struct device *d, char c)\n{\n'
                   '\tdev_warn(d, "device %s timed out", c == \';\' ? \'?\' : \'!\',\n'
                   '\t\t "alpha beta gamma delta");\n}\n')
        result, detail = kmsg.check_message("device alpha beta gamma delta timed out",
                                            self.GATE, "v6.1", offline=True)
        self.assertEqual(result, "found-words", detail)
        self.assertIn("filled in", detail)
        # A real `;` still splits the two literals into two statements: no fill.
        self.write("v6.1", "mm/oom_kill.c",
                   'static void x(struct device *d, char c)\n{\n'
                   '\tdev_warn(d, "device %s timed out", c);\n'
                   '\tdev_warn(d, "alpha beta gamma delta");\n}\n')
        result, detail = kmsg.check_message("device alpha beta gamma delta timed out",
                                            self.GATE, "v6.1", offline=True)
        self.assertEqual(result, "absent", detail)

    def test_prefixed_and_multi_character_literals_are_consumed(self):
        # The prefix and every character are part of the one token.
        self.assertEqual(kmsg.literal_call_groups('f(L\'x\', U\'y\', u8\'z\', "a");'),
                         [["f", "a"]])
        # A paren inside a multi-character constant belongs to the constant.
        self.assertEqual(kmsg.literal_call_groups("f(')x', \"a\");"), [["f", "a"]])
        self.assertEqual(kmsg.literal_call_groups("f(L')x', \"a\");"), [["f", "a"]])
        self.assertEqual(kmsg.literal_call_groups("f(u8')x', \"a\");"), [["f", "a"]])
        self.assertEqual(kmsg.source_statements("case L')': f(\"a\" \"b\");"),
                         [["ab"]])
        # Five or more characters stay unmatched, as before.
        self.assertEqual(kmsg.source_statements("x = 'abcdef'; f(\"a\");"), [["a"]])

    def test_prefixed_multichar_literal_keeps_the_pr_fmt_call(self):
        # P-2b shape with a prefixed multi-character constant: `)` is not a pop.
        result, detail = self.check_tcp_call(
            '\tpr_info("%c%s", L\')x\', helper(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)
        result, detail = self.check_tcp_call(
            '\tpr_info("%c%s", \')x\', helper(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    # -- CK-1b: the multi-character body is character components ---------------

    def test_whitespace_is_not_a_character_constant_body(self):
        # Review CK-2: `''` is not a literal, so the two quotes around ` , ` are
        # not one either. Before, the second quote of `''` paired with the quote
        # that opens `')'`, the body ` , ` matched as a 3-character constant and
        # the real `)` came out bare, popping dev_err: false found. Grouped as
        # HEAD: the literal under pr_state( stays with the outer dev_err.
        groups = kmsg.literal_call_groups(
            'dev_err(d, "%c%s", \'\' , \')\', pr_state(x ? LIT : "z"))')
        self.assertEqual(groups, [["dev_err", "%c%s"], ["dev_err", "z"]])
        result, detail = self.check_tcp_call(
            '\tdev_err(d, "%c%s", \'\' , \')\', pr_state(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_whitespace_body_quotes_hide_no_argument_and_split_no_statement(self):
        # A whitespace body (` , `, ` ; `) is not a character constant: the real
        # `;` after it still ends a statement, and the literal after it keeps the
        # call. Before, `' ; '` was consumed whole and swallowed that `;`.
        self.assertEqual(
            kmsg.literal_call_groups(
                'dev_err(d, "%c%s", \' , \', \')\', pr_state(x ? LIT : "z"))'),
            [["dev_err", "%c%s"], ["dev_err", "z"]])
        self.assertEqual(kmsg.source_statements('f("a" \'\' ; \'x\' "b"); g("c");'),
                         [["a"], ["b"], ["c"]])
        self.assertEqual(kmsg.source_statements('f("a" \'\' { \'x\' "b"); g("c");'),
                         [["a"], ["b"], ["c"]])
        # A real `';'` literal still ends nothing, as CK-1 fixed it.
        self.assertEqual(kmsg.source_statements('f("a" \'\' , \';\' "b"); g("c");'),
                         [["a", "b"], ["c"]])

    def test_multi_character_literal_with_an_escape_component_is_consumed(self):
        # A component is an escape or one non-quote, non-backslash, non-space
        # character: `'a\tb'` is one token, and a `)` inside it is no pop.
        self.assertEqual(kmsg.literal_call_groups("f('a\\tb', \"a\");"), [["f", "a"]])
        self.assertEqual(kmsg.literal_call_groups("f('a\\tb)', \"a\"); g(\"b\");"),
                         [["f", "a"], ["g", "b"]])
        result, detail = self.check_tcp_call(
            '\tpr_info("%c%s", \'a\\tb\', helper(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "found", detail)
        self.assertIn("pr_fmt prefix 'TCP: ' stripped", detail)

    # -- CK-1c: the escape unit is lazy, so it cannot eat a closing quote -----

    def test_escape_then_quote_char_literals_are_not_one_token(self):
        # Review CK-2b: a greedy escape unit read `'\n', '` as one token, so the
        # real `)` came out bare, popped dev_err and pr_state owned "z": false
        # found. The escape is lazy, so each quote pair closes its own literal.
        self.assertEqual(
            kmsg.literal_call_groups(
                'dev_err(d, "%c%s", \'\\n\', \')\', pr_state(x ? LIT : "z"))'),
            [["dev_err", "%c%s"], ["dev_err", "z"]])
        result, detail = self.check_tcp_call(
            '\tdev_err(d, "%c%s", \'\\n\', \')\', pr_state(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)
        # No space after the comma: the same two literals, the same verdict.
        self.assertEqual(
            kmsg.literal_call_groups(
                'dev_err(d, "%c%s", \'\\n\',\')\', pr_state(x ? LIT : "z"))'),
            [["dev_err", "%c%s"], ["dev_err", "z"]])
        result, detail = self.check_tcp_call(
            '\tdev_err(d, "%c%s", \'\\n\',\')\', pr_state(x ? '
            '"out of memory -- consider tuning tcp_mem\\n" : "z"));\n')
        self.assertEqual(result, "absent", detail)
        self.assertNotIn("stripped", detail)

    def test_escape_before_a_semicolon_keeps_the_call_and_the_split(self):
        # The `;` after the escape is the statement boundary, not the escape's
        # own character: `f` still owns "a", and the next statement is apart.
        self.assertEqual(kmsg.literal_call_groups('f(\'\\n\', \';\', "a");'),
                         [["f", "a"]])
        self.assertEqual(kmsg.source_statements('f(\'\\n\', \';\', "a"); g("b");'),
                         [["a"], ["b"]])


REAL_CACHE = kmsg.lib.ROOT / "dev" / "cache" / "kmsg-check"


@unittest.skipUnless(
    (REAL_CACHE / "v4.18" / "arch/x86/mm/fault.c").is_file()
    and (REAL_CACHE / "v5.14" / "arch/x86/kernel/traps.c").is_file()
    and (REAL_CACHE / "v6.12" / "lib/bug.c").is_file(),
    "the real check-kmsg cache is not present")
class RealCacheTest(unittest.TestCase):
    """The five false cases and the known drift rows, against the real cache."""

    def setUp(self):
        self.saved_cache = kmsg.CACHE
        kmsg.CACHE = REAL_CACHE
        self.sources = kmsg.load_sources()
        self.tags = [tag for tag, _ in kmsg.distinct_tags(kmsg.load_releases())]

    def tearDown(self):
        kmsg.CACHE = self.saved_cache

    def results(self, message):
        source = kmsg.pick_source(kmsg.strip_prefix(message), self.sources)
        return {tag: kmsg.check_message(message, source, tag, offline=True)
                for tag in self.tags}

    def test_bug_headline_is_found_words_at_every_tag(self):
        for tag, (result, detail) in self.results(
                "Kernel BUG at verbose debug info unavailable").items():
            self.assertEqual(result, "found-words", f"{tag}: {detail}")

    def test_fault_headlines_fill_the_argument_at_4_18_only(self):
        for message in ("BUG: unable to handle kernel paging request at",
                        "BUG: unable to handle kernel NULL pointer dereference at"):
            results = self.results(message)
            self.assertEqual(results["v4.18"][0], "found-words", results["v4.18"][1])
            for tag in ("v5.14", "v6.12", "v6.4", "v6.1", "v5.15", "v6.8"):
                self.assertNotIn(results[tag][0], ("found", "found-words"),
                                 f"{message} at {tag}: {results[tag][1]}")

    def test_macro_join_finds_the_segment_line(self):
        results = self.results("segment-related general protection fault")
        self.assertEqual(results["v4.18"][0], "absent", results["v4.18"][1])
        for tag in ("v5.14", "v6.12", "v6.4", "v6.1", "v5.15", "v6.8"):
            self.assertEqual(results[tag][0], "found", f"{tag}: {results[tag][1]}")

    def test_truncated_gpf_line_is_unchecked_at_every_tag(self):
        for message in ("general protection fault ip:...",
                        "<COMM>[<PID>] general protection fault ip:..."):
            for tag, (result, detail) in self.results(message).items():
                self.assertEqual(result, "unchecked", f"{tag}: {detail}")
                self.assertIn("truncated", detail)

    def test_invalid_opcode_truncated_stays_found(self):
        for tag, (result, detail) in self.results(
                "invalid opcode: <ERR> [#<N>] ...").items():
            self.assertEqual(result, "found", f"{tag}: {detail}")
            self.assertTrue(detail.startswith("head only"), f"{tag}: {detail}")

    def test_known_drift_rows_keep_the_class_they_had(self):
        self.assertEqual(self.results("BUG: kernel NULL pointer dereference, address:")["v4.18"][0],
                         "absent")
        self.assertEqual(
            self.results("link status definitely up, %u Mbps %s duplex")["v4.18"][0], "changed")
        for tag in ("v6.8", "v6.12"):
            self.assertEqual(
                self.results("NETDEV WATCHDOG: %s (%s): transmit queue %u timed out")[tag][0],
                "absent")
        self.assertIn(self.results("Log I/O Error Detected.  Shutting down filesystem")["v5.14"][0],
                      ("changed", "absent"))
        self.assertEqual(self.results("%s: Failing path %s.")["v4.18"][0], "absent")
        for tag, (result, detail) in self.results(
                "segfault at %lx ip %px sp %px error %lx").items():
            self.assertEqual(result, "found", f"{tag}: {detail}")

    def test_n13_rows_point_at_the_named_cached_file(self):
        cases = {
            "link status up again after": "drivers/net/bonding/bond_main.c",
            "now running without any active interface!": "drivers/net/bonding/bond_main.c",
            "link becomes ready": "net/ipv6/addrconf.c",
            "kernel tried to execute NX-protected page": "arch/x86/mm/fault.c",
            "unable to execute userspace code (SMEP?)": "arch/x86/mm/fault.c",
            "IDT:": "arch/x86/mm/fault.c",
            "Log I/O Error": "fs/xfs/xfs_fsops.c",
            "Corruption of in-memory data": "fs/xfs/xfs_fsops.c",
            "Metadata I/O Error": "fs/xfs/xfs_fsops.c",
            "Block device removal": "fs/xfs/xfs_fsops.c",
            "PCI_STATUS read failed": "drivers/nvme/host/pci.c",
        }
        for message, path in cases.items():
            source = kmsg.pick_source(message, self.sources)
            self.assertIsNotNone(source, message)
            self.assertEqual(source["path"], path, message)

    def test_n13_real_lines_are_found_at_every_tag(self):
        for message in (
            "link status up again after",
            "now running without any active interface!",
            "link becomes ready",
            "kernel tried to execute NX-protected page - exploit attempt? (uid: 1000)",
            "unable to execute userspace code (SMEP?) (uid: 1000)",
            "Log I/O Error",
            "Corruption of in-memory data",
            "PCI_STATUS read failed",
        ):
            for tag, (result, detail) in self.results(message).items():
                self.assertIn(result, ("found", "found-words"),
                              f"{message} at {tag}: {detail}")

    def test_n15_real_lines_are_found_at_every_tag(self):
        # The source literal, without the TCP: pr_fmt prefix the tool cannot know.
        cases = {
            "martian source %pI4 from %pI4, on dev %s": "net/ipv4/route.c",
            "out of memory -- consider tuning tcp_mem": "net/ipv4/tcp.c",
            "too many orphaned sockets": "net/ipv4/tcp.c",
        }
        for message, path in cases.items():
            source = kmsg.pick_source(kmsg.strip_prefix(message), self.sources)
            self.assertIsNotNone(source, message)
            self.assertEqual(source["path"], path, message)
            for tag, (result, detail) in self.results(message).items():
                self.assertIn(result, ("found", "found-words"),
                              f"{message} at {tag}: {detail}")


if __name__ == "__main__":
    unittest.main()

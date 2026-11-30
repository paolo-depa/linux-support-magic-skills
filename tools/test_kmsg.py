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

    def test_signature_cuts_at_a_variable(self):
        sig = kmsg.signature("BUG: unable to handle kernel paging request at ffffffffa0b0c1d0")
        self.assertEqual(sig, "BUG: unable to handle kernel paging request at")
        self.assertIsNone(kmsg.signature("short text"))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for tools/kgrep against a tiny fake cache in a temporary directory."""

import contextlib
import importlib.machinery
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("kgrep", str(HERE / "kgrep"))
spec = importlib.util.spec_from_loader(loader.name, loader)
kgrep = importlib.util.module_from_spec(spec)
loader.exec_module(kgrep)

OOM_LINE = '\t\tpr_info("Memory cgroup out of memory");\n'


class KgrepTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cache = Path(self.tmp.name) / "cache"
        # v4.18 has the string twice, v5.14 has the file without it, v6.1 has no file.
        self.write("v4.18", "mm/oom_kill.c",
                   "line one\n" + OOM_LINE + "other text\n" + OOM_LINE)
        self.write("v5.14", "mm/oom_kill.c", "line one\nline two\n")
        self.write("v5.14", "drivers/nvme/host/core.c", "unrelated\n")
        # v6.1 is cached, but without mm/oom_kill.c.
        self.write("v6.1", "drivers/nvme/host/core.c", "unrelated\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, tag, path, text):
        target = self.cache / tag / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def call(self, *argv):
        """Run main() with the fake cache and capture stdout and stderr."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = kgrep.main(["--cache", str(self.cache)] + list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_fixed_string_hit_and_miss(self):
        code, out, _ = self.call("Memory cgroup out of memory", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v4.18 present 2", out)
        self.assertIn("v5.14 present 0", out)

    def test_file_absent_at_a_tag(self):
        code, out, _ = self.call("Memory cgroup out of memory", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v6.1 absent 0", out)

    def test_regex_mode(self):
        code, out, _ = self.call("-E", r"Memory cgroup out of memor(y|ies)", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v4.18 present 2", out)
        self.assertIn("v5.14 present 0", out)
        # The same expression must not match as a fixed string.
        code, out, _ = self.call("-F", r"Memory cgroup out of memor(y|ies)", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v4.18 present 0", out)

    def test_tags_restriction(self):
        code, out, _ = self.call("--tags", "v4.18", "Memory cgroup out of memory", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v4.18 present 2", out)
        self.assertNotIn("v5.14", out)
        self.assertNotIn("v6.1", out)

    def test_lines_output(self):
        code, out, _ = self.call("--lines", "Memory cgroup out of memory", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        self.assertIn("v4.18 present 2", out)
        self.assertIn("  lines: 2, 4", out)
        self.assertNotIn("  lines:", out.split("v5.14")[1].split("v6.1")[0])

    def test_missing_cache_exits_2(self):
        missing = Path(self.tmp.name) / "no-such-cache"
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = kgrep.main(["--cache", str(missing), "x", "mm/oom_kill.c"])
        self.assertEqual(code, 2)
        self.assertIn("cache directory not found", err.getvalue())
        self.assertFalse(missing.exists(), "the tool must never create the cache")

    def test_summary_says_a_boundary_is_not_provable(self):
        code, out, _ = self.call("Memory cgroup out of memory", "mm/oom_kill.c")
        self.assertEqual(code, 0)
        summary = out.strip().split("\n")[-1]
        self.assertTrue(summary.startswith("summary:"), summary)
        self.assertIn("hit at v4.18", summary)
        self.assertIn("absent at v6.1", summary)
        self.assertIn("a boundary between two cached tags is not provable", summary)

    def test_output_is_stable(self):
        first = self.call("Memory cgroup out of memory", "mm/oom_kill.c")[1]
        second = self.call("Memory cgroup out of memory", "mm/oom_kill.c")[1]
        self.assertEqual(first, second)
        tags = [line.split()[0] for line in first.split("\n") if line and not line.startswith((" ", "summary"))]
        self.assertEqual(tags, ["v4.18", "v5.14", "v6.1"])

    def test_path_may_not_escape_the_cache(self):
        code, _, err = self.call("x", "../etc/passwd")
        self.assertEqual(code, 2)
        self.assertIn("relative to the kernel tree", err)

    def test_source_has_no_network_or_subprocess_code(self):
        source = (HERE / "kgrep").read_text(encoding="utf-8")
        for forbidden in ("urllib", "http", "socket", "subprocess"):
            self.assertNotIn(forbidden, source, f"{forbidden} appears in tools/kgrep")


if __name__ == "__main__":
    unittest.main()

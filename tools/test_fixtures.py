#!/usr/bin/env python3
"""Tests for tools/fixtures/build.py: list logic, manifest, clean guard, build."""

import contextlib
import importlib.machinery
import importlib.util
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("fixtures_build", str(HERE / "fixtures" / "build.py"))
spec = importlib.util.spec_from_loader(loader.name, loader)
build = importlib.util.module_from_spec(spec)
loader.exec_module(build)

PLAIN = [
    "plain-nopie", "plain-nopie-g", "plain-pie", "plain-pie-g",
    "plain-nopie.stripped", "plain-nopie-g.stripped",
    "plain-pie.stripped", "plain-pie-g.stripped",
]


def quiet(argv):
    """Run main(argv) and return (exit code, stdout text)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = build.main(argv)
    return code, out.getvalue()


class FixtureBuildTest(unittest.TestCase):
    def setUp(self):
        self._which = build.which

    def tearDown(self):
        build.which = self._which

    def test_list_all_missing_reports_every_group_skipped(self):
        # No tool is found: each group is skipped and the list still exits 0.
        build.which = lambda name: None
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        code, text = quiet(["--list", "--out", self.tmp.name])
        self.assertEqual(code, 0, text)
        for group in build.GROUPS:
            self.assertIn(f"group {group}: SKIPPED", text)
        for name in PLAIN:
            self.assertIn(f"missing  {name}", text)

    def test_manifest_states_one_host_warning(self):
        text = build.manifest_text()
        self.assertIn(build.ONE_HOST_WARNING, text)
        self.assertIn("never for a distro family", text)
        self.assertIn("gcc:", text)
        self.assertIn("gdb:", text)
        self.assertIn("objcopy:", text)

    def test_clean_refuses_a_directory_outside_fixtures(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        victim = Path(tmp) / "keep.txt"
        victim.write_text("keep", encoding="utf-8")
        code, _ = quiet(["--clean", "--out", tmp])
        self.assertNotEqual(code, 0)
        self.assertTrue(victim.exists(), "a file outside dev/cache/fixtures was deleted")

    def test_clean_removes_kit_names_and_keeps_others(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        root = Path(tmp) / "fixtures"
        root.mkdir()
        (root / "plain-nopie").write_text("x", encoding="utf-8")
        (root / build.MANIFEST).write_text("x", encoding="utf-8")
        stranger = root / "someone-elses-file"
        stranger.write_text("keep", encoding="utf-8")
        original = build.DEFAULT_OUT
        build.DEFAULT_OUT = root
        try:
            code, _ = quiet(["--clean"])
        finally:
            build.DEFAULT_OUT = original
        self.assertEqual(code, 0)
        self.assertFalse((root / "plain-nopie").exists())
        self.assertFalse((root / build.MANIFEST).exists())
        self.assertTrue(stranger.exists(), "clean deleted a file it did not create")

    def test_plain_group_builds_and_strips_symbols(self):
        if shutil.which("gcc") is None:
            self.skipTest("gcc not found")
        if shutil.which("objcopy") is None:
            self.skipTest("objcopy not found")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        code, text = quiet(["--out", tmp.name, "--group", "plain"])
        self.assertEqual(code, 0, text)
        for name in PLAIN:
            self.assertTrue((Path(tmp.name) / name).is_file(), name)
        readelf = shutil.which("readelf")
        if readelf is None:
            self.skipTest("readelf not found; cannot check .symtab")
        proc = subprocess.run([readelf, "-S", str(Path(tmp.name) / "plain-nopie-g.stripped")],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn(".symtab", proc.stdout)


if __name__ == "__main__":
    unittest.main()

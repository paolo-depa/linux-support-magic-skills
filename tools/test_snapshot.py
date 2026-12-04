#!/usr/bin/env python3
"""Tests for tools/snapshot against a temporary repository.

The destination folders are created under /tmp/opencode/ and removed in
tearDown; if /tmp/opencode does not exist the tests skip. No test uses the
network or git.

Usage: tools/test_snapshot.py [-v]
"""

import hashlib
import importlib.machinery
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "snapshot"
OPENCODE = Path("/tmp/opencode")


def load_tool():
    loader = importlib.machinery.SourceFileLoader("snapshot_tool", str(TOOL))
    spec = importlib.util.spec_from_loader("snapshot_tool", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class Sink:
    """Stand-in for sys.stdout with the `buffer` attribute the tool uses."""

    def __init__(self):
        self.buffer = io.BytesIO()

    def write(self, text):
        self.buffer.write(text.encode("utf-8"))

    def flush(self):
        pass


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        if not OPENCODE.is_dir():
            self.skipTest("/tmp/opencode does not exist")
        self.tmp = tempfile.TemporaryDirectory(prefix="snapshot-")
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self.dests = []

    def tearDown(self):
        self.dests.append(self.root)
        self.tmp.cleanup()
        for dest in self.dests:
            shutil.rmtree(dest, ignore_errors=True)

    # -- helpers ----------------------------------------------------------

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def make_dest(self, prefix="wf4-2-snap-"):
        path = Path(tempfile.mkdtemp(dir=str(OPENCODE), prefix=prefix))
        self.dests.append(path)
        return path

    def run_tool(self, *args, env=None):
        base = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if env:
            base.update(env)
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, env=base)

    def sums_map(self, dest):
        result = {}
        for line in (dest / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            digest, _, rel = line.partition("  ")
            result[rel] = digest
        return result

    # -- acceptance 1: two files, one a card ------------------------------

    def test_1_copy_card_and_file(self):
        card = self.write("deck/cards/vmcore/crash-bt-basics.md",
                          "---\nid: crash-bt-basics\n---\nbody\n")
        audit = self.write("dev/AUDIT.md", "audit\n")
        dest = self.make_dest()
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(dest),
            "deck/cards/vmcore/crash-bt-basics.md", "dev/AUDIT.md",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (dest / "deck/cards/vmcore/crash-bt-basics.md").read_bytes(),
            card.read_bytes(),
        )
        self.assertEqual((dest / "dev/AUDIT.md").read_bytes(),
                         audit.read_bytes())
        lines = (dest / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual([line.partition("  ")[2] for line in lines], [
            "deck/cards/vmcore/crash-bt-basics.md",
            "dev/AUDIT.md",
        ])
        for rel, digest in self.sums_map(dest).items():
            actual = hashlib.sha256((dest / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, digest)
        self.assertIn("2 files in", result.stdout)
        self.assertIn("sums ok, compare ok", result.stdout)

    # -- acceptance 2: destination checks ---------------------------------

    def test_2_destination_checks(self):
        self.write("x.md", "x\n")
        args = ["--root", str(self.root), "x.md"]

        outside = Path(tempfile.mkdtemp(dir="/tmp", prefix="wf4-2-out-"))
        self.dests.append(outside)
        result = self.run_tool(*args, "--dest", str(outside / "snap"))
        self.assertEqual(result.returncode, 1)
        self.assertFalse((outside / "snap").exists())

        self.assertEqual(
            self.run_tool(*args, "--dest", "/tmp/opencode").returncode, 1
        )

        base = self.make_dest()
        through = base / ".." / ".." / f"wf4-2-evil-{os.getpid()}"
        self.dests.append(through)
        self.assertEqual(
            self.run_tool(*args, "--dest", str(through)).returncode, 1
        )
        self.assertFalse(through.exists())

        linkdir = self.make_dest()
        target = Path(tempfile.mkdtemp(dir="/tmp", prefix="wf4-2-link-"))
        self.dests.append(target)
        os.symlink(str(target), str(linkdir / "link"))
        self.assertEqual(
            self.run_tool(*args, "--dest", str(linkdir / "link" / "snap"))
            .returncode, 1
        )
        self.assertFalse((target / "snap").exists())

        nonempty = self.make_dest()
        (nonempty / "keep").write_text("keep", encoding="utf-8")
        self.assertEqual(
            self.run_tool(*args, "--dest", str(nonempty)).returncode, 1
        )
        self.assertEqual((nonempty / "keep").read_text(encoding="utf-8"),
                         "keep")

        empty = self.make_dest()
        self.assertEqual(
            self.run_tool(*args, "--dest", str(empty)).returncode, 0
        )

    # -- acceptance 3: --into-existing ------------------------------------

    def test_3_into_existing(self):
        self.write("a.md", "AAA\n")
        self.write("b.md", "BBB\n")
        dest = self.make_dest()
        (dest / "a.md").write_text("AAA\n", encoding="utf-8")
        old = "0" * 64 + "  old/file.txt\n"
        (dest / "SHA256SUMS").write_text(old, encoding="utf-8")
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(dest),
            "--into-existing", "a.md", "b.md",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SKIP  a.md  already present, identical", result.stdout)
        text = (dest / "SHA256SUMS").read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.assertIn(self_sha("b.md", "BBB\n"), text)
        self.assertIn(self_sha("a.md", "AAA\n"), text)

        other = self.make_dest()
        (other / "a.md").write_text("XXX\n", encoding="utf-8")
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(other),
            "--into-existing", "a.md",
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual((other / "a.md").read_text(encoding="utf-8"),
                         "XXX\n")
        self.assertFalse((other / "b.md").exists())

        clash = self.make_dest()
        (clash / "SHA256SUMS").write_text(
            "0" * 64 + "  b.md\n", encoding="utf-8"
        )
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(clash),
            "--into-existing", "b.md",
        )
        self.assertEqual(result.returncode, 1)
        self.assertFalse((clash / "b.md").exists())

    # -- acceptance 4: source refusals ------------------------------------

    def test_4_source_refusals(self):
        self.write("real.md", "real\n")
        (self.root / "dir").mkdir()
        os.symlink("real.md", str(self.root / "link.md"))
        self.write("vmcore.txt", "dump\n")
        self.write(".git/x", "git\n")
        outside = Path(self.tmp.name) / "out.md"
        outside.write_text("out\n", encoding="utf-8")
        self.write("deck/cards/t1/dup.md", "---\n---\n")
        self.write("deck/cards/t2/dup.md", "---\n---\n")

        cases = [
            ["nope.md"],
            ["dir"],
            ["link.md"],
            [str(outside)],
            ["vmcore.txt"],
            [".git/x"],
            ["--card", "nosuch"],
            ["--card", "dup"],
        ]
        for index, case in enumerate(cases):
            dest = self.make_dest() / f"case{index}"
            result = self.run_tool(
                "--root", str(self.root), "--dest", str(dest), *case
            )
            self.assertEqual(result.returncode, 1, (case, result.stderr))
            self.assertFalse(dest.exists(), case)
        # The outside file is inside the temporary folder but not the root.
        self.assertTrue(outside.is_file())

    # -- acceptance 4b: debug artifact names ------------------------------

    def test_4b_debug_names(self):
        refused = ["vmcore", "vmcore-5.14.0", "vmlinux", "vmlinux-5.14.0-1",
                   "core", "core.4242", "app.debug"]
        kept = ["notes.md", "scoreboard.md", "mycore", "a.debug.md", "corefile"]
        for index, name in enumerate(refused):
            with self.subTest(name=name):
                self.write(name, "dump\n")
                dest = self.make_dest() / f"refused{index}"
                result = self.run_tool(
                    "--root", str(self.root), "--dest", str(dest), name
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertFalse(dest.exists())
                self.assertIn("debug artifact name", result.stderr)
        for index, name in enumerate(kept):
            with self.subTest(name=name):
                self.write(name, "data\n")
                dest = self.make_dest() / f"kept{index}"
                result = self.run_tool(
                    "--root", str(self.root), "--dest", str(dest), name
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((dest / name).read_text(encoding="utf-8"),
                                 "data\n")

    # -- acceptance 5: a copy changed after the copy step -----------------

    def test_5_changed_copy_fails(self):
        self.write("x.md", "hello world\n")
        dest = self.make_dest()
        module = load_tool()
        original = module.copy_file

        def flipped(target, data):
            with open(target, "xb") as handle:
                handle.write(data[:-1] + bytes([data[-1] ^ 0xFF]))

        module.copy_file = flipped
        sink = Sink()
        old_stdout = sys.stdout
        sys.stdout = sink
        try:
            code = module.main([
                "--root", str(self.root), "--dest", str(dest), "x.md",
            ])
        finally:
            sys.stdout = old_stdout
            module.copy_file = original
        self.assertEqual(code, 1)
        text = sink.buffer.getvalue().decode("utf-8")
        self.assertIn("FAIL", text)
        self.assertTrue((dest / "x.md").exists())

    # -- acceptance 6: --max-files and usage ------------------------------

    def test_6_limits_and_usage(self):
        self.write("a.md", "a\n")
        self.write("b.md", "b\n")

        dest = self.make_dest() / "max"
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(dest),
            "--max-files", "1", "a.md", "b.md",
        )
        self.assertEqual(result.returncode, 3)
        self.assertFalse(dest.exists())

        self.assertEqual(
            self.run_tool("--root", str(self.root),
                          "--dest", str(self.make_dest() / "none")).returncode,
            2,
        )
        self.assertEqual(
            self.run_tool("--root", str(self.root),
                          "--dest", str(self.make_dest() / "dup"),
                          "a.md", "a.md").returncode,
            2,
        )
        self.assertEqual(
            self.run_tool("--root", str(self.root),
                          "--dest", str(self.make_dest() / "zero"),
                          "--max-files", "0", "a.md").returncode,
            2,
        )

    # -- acceptance 7: never deletes --------------------------------------

    def test_7_never_deletes(self):
        self.write("a.md", "a\n")
        dest = self.make_dest()
        extra = dest / "extra.bin"
        extra.write_bytes(b"keep me")
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(dest),
            "--into-existing", "a.md",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(extra.read_bytes(), b"keep me")

    # -- acceptance 8: no git, source unchanged ---------------------------

    def test_8_no_git_and_read_only(self):
        self.write("a.md", "a\n")
        stub_dir = Path(self.tmp.name) / "stub"
        stub_dir.mkdir()
        marker = stub_dir / "called"
        stub = stub_dir / "git"
        stub.write_text(
            f"#!/bin/sh\necho called > '{marker}'\nexit 1\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        before = {p: p.read_bytes() for p in self.root.rglob("*")
                  if p.is_file()}
        env = {"PATH": str(stub_dir) + os.pathsep + os.environ.get("PATH", "")}
        dest = self.make_dest()
        result = self.run_tool(
            "--root", str(self.root), "--dest", str(dest), "a.md", env=env
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*")
                                  if p.is_file()})

    # -- review additions (WF4-R1) ----------------------------------------

    def test_9_refusals_write_nothing(self):
        """Every refusal happens before the first byte is written, no traceback."""
        self.write("a.md", "a\n")
        self.write("dev/b.md", "b\n")
        self.write("SHA256SUMS", "own sums file of the repository\n")
        self.write("deck/cards/t/c.md", "c\n")
        unreadable = self.write("dev/locked.md", "locked\n")
        unreadable.chmod(0)
        self.write("x\ny.md", "newline in the name\n")
        self.write("x\udcffy.md", "bad utf-8 name\n")
        long_name = "dev/" + "a" * 5000

        def one(case, dest, *extra):
            result = self.run_tool("--root", str(self.root), "--dest", str(dest),
                                   *extra, *case)
            self.assertNotIn("Traceback", result.stderr, (case, result.stderr))
            return result

        refused = [
            ["SHA256SUMS", "a.md"],              # source named like the sums file
            ["x\ny.md"],                         # a newline cannot be one line
            ["x\udcffy.md"],                     # not UTF-8
            [long_name],                         # file name too long
        ]
        for index, case in enumerate(refused):
            dest = self.make_dest() / f"r{index}"
            result = one(case, dest)
            self.assertEqual(result.returncode, 1, (case, result.stderr))
            self.assertFalse(dest.exists(), case)
            if len(case[0]) < 100:      # the refusal names the rule, not "no file"
                self.assertNotIn("not a regular file", result.stderr, case)

        # A file where the target needs a folder: no copy at all, exit 1.
        dest = self.make_dest()
        (dest / "dev").write_text("a file", encoding="utf-8")
        result = one(["deck/cards/t/c.md", "dev/b.md"], dest, "--into-existing")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(sorted(p.name for p in dest.iterdir()), ["dev"])
        self.assertEqual((dest / "dev").read_text(encoding="utf-8"), "a file")

        # An unreadable source is a usage error (exit 2), nothing written.
        if not os.access(str(unreadable), os.R_OK):   # not when running as root
            dest = self.make_dest() / "locked"
            result = one(["dev/locked.md"], dest)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(dest.exists())

        # /tmp/opencode itself is refused even with --into-existing (the
        # "not empty" rule alone must not be what stops it).
        result = one(["a.md"], OPENCODE, "--into-existing")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("strictly inside", result.stderr)

        # Sources outside the root: refused with the rule named, no traceback.
        outside = Path(self.tmp.name) / "out.md"
        outside.write_text("out\n", encoding="utf-8")
        for case in ([str(outside)], ["../" + outside.name], ["dev/../../x"]):
            dest = self.make_dest() / "outside"
            result = one(case, dest)
            self.assertEqual(result.returncode, 1, (case, result.stderr))
            self.assertIn("outside the repository", result.stderr, case)
            self.assertFalse(dest.exists())

        # One colliding target stops the whole run before the first copy.
        dest = self.make_dest()
        (dest / "b.md").write_text("other bytes\n", encoding="utf-8")
        self.write("b.md", "b\n")
        result = one(["a.md", "b.md"], dest, "--into-existing")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse((dest / "a.md").exists())
        self.assertFalse((dest / "SHA256SUMS").exists())
        self.assertEqual((dest / "b.md").read_text(encoding="utf-8"), "other bytes\n")

        # A symlink inside an --into-existing destination is never followed.
        away = self.make_dest()
        dest = self.make_dest()
        os.symlink(str(away), str(dest / "deck"))
        result = one(["deck/cards/t/c.md"], dest, "--into-existing")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(list(away.iterdir()), [])
        dest = self.make_dest()
        os.symlink(str(away / "dangling.md"), str(dest / "a.md"))
        result = one(["a.md"], dest, "--into-existing")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("symlink", result.stderr)     # the rule, not the O_EXCL backstop
        self.assertEqual(list(away.iterdir()), [])
        self.assertFalse((dest / "SHA256SUMS").exists())

        # SHA256SUMS lists the paths sorted whatever the order of the call.
        dest = self.make_dest()
        result = one(["dev/b.md", "deck/cards/t/c.md", "a.md"], dest)
        self.assertEqual(result.returncode, 0, result.stderr)
        listed = [line.partition("  ")[2] for line in
                  (dest / "SHA256SUMS").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(listed, ["a.md", "deck/cards/t/c.md", "dev/b.md"])

        # A destination that is too long is a refusal, not a traceback.
        result = one(["a.md"], OPENCODE / ("b" * 5000))
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_10_sums_file_is_read_back(self):
        """`sums ok` means the SHA256SUMS file was read and matches the copies."""
        self.write("a.md", "AAA\n")
        dest = self.make_dest()
        module = load_tool()
        original = module.parse_sums
        calls = []

        def wrong(path):
            calls.append(path)
            text, found = original(path)
            return text, {rel: "0" * 64 for rel in found}

        module.parse_sums = wrong
        sink = Sink()
        old_stdout = sys.stdout
        sys.stdout = sink
        try:
            code = module.main(["--root", str(self.root), "--dest", str(dest),
                                "a.md"])
        finally:
            sys.stdout = old_stdout
            module.parse_sums = original
        text = sink.buffer.getvalue().decode("utf-8")
        self.assertTrue(calls)
        self.assertEqual(code, 1, text)
        self.assertIn("FAIL  a.md  sums:", text)
        self.assertNotIn("sums ok", text)
        self.assertTrue((dest / "a.md").exists())


def self_sha(rel, text):
    """The `SHA256SUMS` line of a small file written by a test."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest() + "  " + rel


if __name__ == "__main__":
    unittest.main()

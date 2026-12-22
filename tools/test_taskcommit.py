#!/usr/bin/env python3
"""Tests for tools/taskcommit against temporary git repositories.

Every case builds its own repository under a temporary directory with stub
`tools/` scripts, and puts a recording `git` wrapper first on PATH. A test can
then assert that the tool never pushes, fetches, pulls or clones, that every
subcommand it ran is whitelisted, and that it never stages with `git add -A` or
`git add .`. No test writes to the real tree.

Usage: tools/test_taskcommit.py [-v]
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "taskcommit"
GIT = shutil.which("git")

STUBS = {
    "export.py": "print('stub: export')\n",
    "build.py": "print('stub: build')\n",
    "validate.py": "print('stub: validate: 0 errors')\n",
    "eval.py": "print('stub: eval')\n",
}
GIT_WHITELIST = {"status", "diff", "add", "commit", "rev-parse", "ls-files", "log"}
GIT_REMOTE = {"push", "fetch", "pull", "clone"}
GIT_BANNED = {"--no-verify", "--amend", "-a", "-A", "-u"}

# A recording wrapper: it logs the arguments, then runs the real git.
WRAPPER = """#!/usr/bin/env python3
import os, sys
record = os.environ.get("GIT_RECORD")
if record:
    with open(record, "a", encoding="utf-8") as handle:
        handle.write("\\t".join(sys.argv[1:]) + "\\n")
os.execv({real!r}, [{real!r}] + sys.argv[1:])
"""


def log_text(name="E1", status="STATUS: DONE", cost="cost: in=10 out=20"):
    return f"# {name}\n\nWork done.\n\n{status}\n{cost}\n"


class TaskCommitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="taskcommit-")
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.record = self.base / "git-record.txt"
        self.manifests = self.base / "manifests"
        self.manifests.mkdir()
        self.input_root = self.base / "input"
        self.input_root.mkdir()
        wrapper = self.bin / "git"
        wrapper.write_text(WRAPPER.format(real=GIT), encoding="utf-8")
        wrapper.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    # -- fixtures ---------------------------------------------------------

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def git(self, root, *args):
        proc = subprocess.run([GIT, *args], cwd=str(root), capture_output=True, text=True)
        if proc.returncode != 0:
            raise AssertionError(f"git {' '.join(args)}: {proc.stderr}")
        return proc.stdout

    def make_repo(self, name, files=None, stubs=None):
        """A repository with the tool, stub checks, `files`, and one base commit."""
        root = self.base / name
        (root / "tools").mkdir(parents=True)
        shutil.copyfile(TOOL, root / "tools" / "taskcommit")
        (root / "tools" / "taskcommit").chmod(0o755)
        shutil.copyfile(HERE / "_lib.py", root / "tools" / "_lib.py")
        for filename, text in dict(STUBS, **(stubs or {})).items():
            self.write(root / "tools" / filename, text)
        for rel, text in (files or {}).items():
            self.write(root / rel, text)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "T192 test")
        self.git(root, "config", "user.email", "t192@example.invalid")
        self.git(root, "add", "--", ".")
        self.git(root, "commit", "-q", "-m", "base")
        return root

    def run_tool(self, root, manifest, *args, name="m"):
        path = self.manifests / f"{name}.txt"
        self.write(path, manifest)
        self.record.write_text("", encoding="utf-8")
        env = dict(os.environ)
        env["PATH"] = f"{self.bin}{os.pathsep}{env.get('PATH', '')}"
        env["GIT_RECORD"] = str(self.record)
        command = [sys.executable, "-B", "tools/taskcommit", str(path),
                   "--input-root", str(self.input_root), *args]
        return subprocess.run(command, cwd=str(root), capture_output=True,
                              text=True, env=env)

    def calls(self):
        if not self.record.exists():
            return []
        return [line.split("\t") for line in self.record.read_text().splitlines() if line]

    # -- helpers ----------------------------------------------------------

    def head(self, root):
        return self.git(root, "rev-parse", "HEAD").strip()

    def staged(self, root):
        out = self.git(root, "diff", "--cached", "--name-only")
        return [line for line in out.split("\n") if line]

    def commit_files(self, root, ref):
        out = self.git(root, "show", "--name-only", "--format=", ref)
        return sorted(line for line in out.split("\n") if line)

    def commit_files_no_renames(self, root, ref):
        out = self.git(root, "show", "--no-renames", "--name-only", "--format=", ref)
        return sorted(line for line in out.split("\n") if line)

    def files_of(self, root):
        result = {}
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if ".git" in path.relative_to(root).parts:
                continue
            result[path.relative_to(root).as_posix()] = path.read_bytes()
        return result

    def assert_safe_git(self):
        """Only whitelisted subcommands, no remote, no `add -A` or `add .`."""
        for args in self.calls():
            self.assertTrue(args, "an empty git call was recorded")
            self.assertIn(args[0], GIT_WHITELIST, args)
            self.assertNotIn(args[0], GIT_REMOTE, args)
            for banned in GIT_BANNED:
                self.assertNotIn(banned, args[1:], args)
            if args[0] == "add":
                self.assertIn("--", args, args)
                for arg in args:
                    self.assertNotIn(arg, {".", ":/", "-A", "--all"}, args)

    def entry_manifest(self, log="dev/logs/E1.md", extra=""):
        return ("batch: S\n"
                "commit: E1\n"
                "subject: E1: one entry\n"
                f"path: {log}\n"
                f"log: {log}\n" + extra)

    # -- acceptance 1 -----------------------------------------------------

    def test_dry_run_prints_every_action_and_changes_nothing(self):
        root = self.make_repo("dry", {"dev/logs/E1-0.md": log_text("E1-0")})
        self.write(root / "dev/logs/E1-0.md",
                   log_text("E1-0").rstrip("\n") + "\nAn extra sentence.\n")
        self.write(root / "dev/lanes/R1.md",
                   "# Lane one\n\nFirst fact.\n\nSTATUS: DONE\ncost: in=1 out=2\n")
        manifest = (
            "batch: E1\n"
            "commit: E1-0\n"
            "subject: E1-0: demo entry\n"
            "path: dev/logs/E1-0.md\n"
            "log: dev/logs/E1-0.md\n"
            "commit: E1-1\n"
            "subject: E1-1: merge a lane\n"
            "path: dev/logs/E1-1.md\n"
            "log: dev/logs/E1-1.md\n"
            "merge-logs\n"
            "log-title: E1-1 merge title\n"
            "log-intro: Intro line.\n"
            "log-lane: R1 dev/lanes/R1.md\n"
            "log-status: STATUS: DONE\n"
            "log-cost: cost: in=1 out=1\n")
        before = self.files_of(root)
        head = self.head(root)
        index = self.git(root, "ls-files", "-s")

        proc = self.run_tool(root, manifest, name="dry")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for expected in ("would stage: dev/logs/E1-0.md",
                         "would commit E1-0: demo entry",
                         "would write dev/logs/E1-1.md",
                         "would delete lane file dev/lanes/R1.md",
                         "check (dry run)",
                         "check: "):
            self.assertIn(expected, proc.stdout)

        self.assertEqual(self.head(root), head)
        self.assertEqual(self.git(root, "ls-files", "-s"), index)
        self.assertEqual(self.files_of(root), before)
        self.assertTrue((root / "dev/lanes/R1.md").is_file())
        self.assertFalse((root / "dev/logs/E1-1.md").exists())
        self.assert_safe_git()

    # -- acceptance 2 -----------------------------------------------------

    def test_apply_commits_in_manifest_order_with_generated_last(self):
        root = self.make_repo("order", {
            "dev/logs/E1.md": log_text("E1"),
            "deck/index.jsonl": "{}\n",
            "skills/demo/references/card-a.md": "card a\n",
        })
        self.write(root / "dev/logs/E1.md", log_text("E1").rstrip("\n") + "\nMore.\n")
        self.write(root / "deck/index.jsonl", '{"a": 1}\n')
        self.write(root / "skills/demo/references/card-a.md", "card a v2\n")
        manifest = (
            "batch: E3\n"
            "commit: E1\n"
            "subject: E1: first entry\n"
            "path: dev/logs/E1.md\n"
            "log: dev/logs/E1.md\n"
            "commit: T2\n"
            "subject: T2: regenerate the index\n"
            "generated\n")

        proc = self.run_tool(root, manifest, "--apply", name="order")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        subjects = [line for line in self.git(root, "log", "--format=%s").split("\n") if line]
        self.assertEqual(subjects[:3],
                         ["T2: regenerate the index", "E1: first entry", "base"])
        self.assertEqual(self.commit_files(root, "HEAD"),
                         ["deck/index.jsonl", "skills/demo/references/card-a.md"])
        self.assertEqual(self.commit_files(root, "HEAD~1"), ["dev/logs/E1.md"])
        self.assertIn("git status --short:\n(clean)", proc.stdout)
        self.assert_safe_git()

    # -- acceptance 3 -----------------------------------------------------

    def test_unexpected_and_protected_changes_stop_without_a_commit(self):
        manifest = self.entry_manifest()

        root = self.make_repo("stray", {"dev/logs/E1.md": log_text()})
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        self.write(root / "stray.txt", "x\n")
        head = self.head(root)
        proc = self.run_tool(root, manifest, "--apply", name="stray")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("stray.txt", proc.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])
        self.assert_safe_git()

        root = self.make_repo("protected",
                              {"dev/logs/E1.md": log_text(), "AGENTS.md": "# AGENTS\n"})
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        self.write(root / "AGENTS.md", "# AGENTS\n\nExtra.\n")
        head = self.head(root)
        proc = self.run_tool(root, manifest, "--apply", name="protected")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("AGENTS.md", proc.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])

        root = self.make_repo("protected-tools", {"dev/logs/E1.md": log_text()})
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        with (root / "tools" / "export.py").open("a", encoding="utf-8") as handle:
            handle.write("# touched\n")
        head = self.head(root)
        proc = self.run_tool(root, manifest, "--apply", name="protected-tools")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("tools/export.py", proc.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])

    # -- acceptance 4 -----------------------------------------------------

    def test_failing_check_exits_3_and_no_commit(self):
        manifest = self.entry_manifest()
        root = self.make_repo("check-export", {"dev/logs/E1.md": log_text()},
                              stubs={"export.py": "import sys\nsys.exit(1)\n"})
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        head = self.head(root)
        dry = self.run_tool(root, manifest, name="check-dry")
        self.assertEqual(dry.returncode, 3, dry.stdout + dry.stderr)
        self.assertEqual(self.head(root), head)
        apply = self.run_tool(root, manifest, "--apply", name="check-apply")
        self.assertEqual(apply.returncode, 3, apply.stdout + apply.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])
        self.assert_safe_git()

        # Every tools/test_*.py the glob finds runs too.
        root = self.make_repo("check-glob", {
            "dev/logs/E1.md": log_text(),
            "tools/test_zz.py": "import sys\nsys.exit(1)\n",
        })
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        head = self.head(root)
        proc = self.run_tool(root, manifest, "--apply", name="check-glob")
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertIn("tools/test_zz.py", proc.stderr)
        self.assertEqual(self.head(root), head)

    # -- acceptance 5 -----------------------------------------------------

    def logs_manifest(self, outside):
        return (
            "batch: T5\n"
            "commit: T5\n"
            "subject: T5: merge the lanes\n"
            "path: dev/logs/T5.md\n"
            "log: dev/logs/T5.md\n"
            "merge-logs\n"
            "log-title: T5 merge title\n"
            "log-intro: Intro line.\n"
            "log-lane: R1 dev/lanes/R1.md\n"
            "log-lane: R2 dev/lanes/R2.md\n"
            f"log-lane: R3 {outside}\n"
            "log-status: STATUS: DONE\n"
            "log-cost: cost: in=3 out=4\n")

    def test_merge_logs_golden_lanes_and_deletion(self):
        root = self.make_repo("logs", {"dev/logs/keep.md": log_text("keep")})
        lane_one = "# Lane one\n\nFirst fact.\n\nSTATUS: DONE\ncost: in=1 out=2\n"
        lane_two = "# Lane two\n\nSecond fact.\n\nSTATUS: DONE\n"
        outside = self.input_root / "rev" / "R3.md"
        self.write(root / "dev/lanes/R1.md", lane_one)
        self.write(root / "dev/lanes/R2.md", lane_two)
        self.write(outside, "# Lane three\n\nThird fact.\n\nSTATUS: DONE\ncost: in=2 out=2\n")
        manifest = self.logs_manifest(outside)
        golden = (
            "# T5 merge title\n\nIntro line.\n\n"
            "## Lane R1\n\nFirst fact.\n\nlane-cost: in=1 out=2\n\n"
            "## Lane R2\n\nSecond fact.\n\n"
            "## Lane R3\n\nThird fact.\n\nlane-cost: in=2 out=2\n\n"
            "STATUS: DONE\ncost: in=3 out=4\n")

        dry = self.run_tool(root, manifest, name="logs-dry")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("would write dev/logs/T5.md", dry.stdout)
        self.assertIn("would delete lane file dev/lanes/R1.md", dry.stdout)
        self.assertFalse((root / "dev/logs/T5.md").exists())
        for lane in (root / "dev/lanes/R1.md", root / "dev/lanes/R2.md", outside):
            self.assertTrue(lane.is_file())

        # A refusal keeps every lane file and writes nothing.
        self.write(root / "dev/lanes/R2.md",
                   "# Lane two\n\nSecond fact.\n\nSTATUS: NEEDS_INPUT\n")
        refused = self.run_tool(root, manifest, "--apply", name="logs-refused")
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertFalse((root / "dev/logs/T5.md").exists())
        self.assertTrue((root / "dev/lanes/R1.md").is_file())
        self.assertTrue((root / "dev/lanes/R2.md").is_file())

        self.write(root / "dev/lanes/R2.md", lane_two)
        applied = self.run_tool(root, manifest, "--apply", name="logs-apply")
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertEqual((root / "dev/logs/T5.md").read_bytes(), golden.encode())
        self.assertFalse((root / "dev/lanes/R1.md").exists())
        self.assertFalse((root / "dev/lanes/R2.md").exists())
        self.assertTrue(outside.is_file())
        self.assertIn(f"kept lane file {outside}", applied.stdout)
        self.assert_safe_git()

        # A second apply changes nothing: the lanes are gone and the log is
        # already in place, so rule 4 (an entry with no change) refuses it.
        head = self.head(root)
        again = self.run_tool(root, manifest, "--apply", name="logs-again")
        self.assertEqual(self.head(root), head)
        self.assertEqual((root / "dev/logs/T5.md").read_bytes(), golden.encode())
        self.assertEqual(again.returncode, 1, again.stdout + again.stderr)
        self.assertIn("no change under its paths", again.stderr)
        self.assertEqual(self.staged(root), [])

    # -- section 4a: lane cost ---------------------------------------------

    def cost_manifest(self, log, lanes):
        return ("batch: C\n"
                f"commit: C\n"
                f"subject: C: merge {len(lanes)} lane(s)\n"
                f"path: {log}\n"
                f"log: {log}\n"
                "merge-logs\n"
                "log-title: C merge title\n"
                "log-intro: Intro line.\n"
                + "".join(f"log-lane: R{n} dev/lanes/R{n}.md\n"
                          for n in range(1, len(lanes) + 1))
                + "log-status: STATUS: DONE\n"
                  "log-cost: cost: in=3 out=4\n")

    def test_lane_cost_is_kept_and_reported(self):
        root = self.make_repo("lane-cost", {"dev/logs/keep.md": log_text("keep")})
        self.write(root / "dev/lanes/R1.md",
                   "# R1\n\nBody.\n\nSTATUS: DONE\ncost: in=700000 out=90000 (estimate)\n")
        self.write(root / "dev/lanes/R2.md", "# R2\n\nOther.\n\nSTATUS: DONE\n")
        manifest = self.cost_manifest("dev/logs/T7.md", [1, 2])

        dry = self.run_tool(root, manifest, name="lane-cost-dry")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("warning: dev/lanes/R2.md", dry.stderr)
        self.assertIn("no `cost: `", dry.stderr)
        self.assertFalse((root / "dev/logs/T7.md").exists())

        applied = self.run_tool(root, manifest, "--apply", name="lane-cost-apply")
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        text = (root / "dev/logs/T7.md").read_text()
        self.assertIn("lane-cost: in=700000 out=90000 (estimate)", text)
        self.assertNotIn("lane-cost: in=3 out=4", text)
        self.assertEqual(sum(1 for line in text.split("\n")
                             if line.startswith("cost: ")), 1)
        self.assertIn("log dev/logs/T7.md: lane R1: lane-cost: "
                      "in=700000 out=90000 (estimate)", applied.stdout)
        self.assertIn("lane sums: in=700000 out=90000", applied.stdout)

    def test_lane_cost_empty_body_sits_after_the_heading(self):
        root = self.make_repo("lane-empty", {})
        self.write(root / "dev/lanes/R1.md",
                   "# Empty lane\n\nSTATUS: DONE\ncost: in=5 out=6\n")
        manifest = self.cost_manifest("dev/logs/T8.md", [1])
        proc = self.run_tool(root, manifest, "--apply", name="lane-empty")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("## Lane R1\n\nlane-cost: in=5 out=6",
                      (root / "dev/logs/T8.md").read_text())

    def test_two_cost_lines_or_a_lane_cost_line_are_refused(self):
        manifest = self.cost_manifest("dev/logs/T9.md", [1])
        cases = {
            "two-cost-lines": "# R1\n\nBody.\n\nSTATUS: DONE\n"
                              "cost: in=1 out=2\ncost: in=3 out=4\n",
            "lane-cost-line": "# R1\n\nBody.\n\nlane-cost: in=1 out=2\n"
                              "STATUS: DONE\n",
        }
        for label, content in cases.items():
            with self.subTest(case=label):
                root = self.make_repo(f"lane-refused-{label}", {})
                self.write(root / "dev/lanes/R1.md", content)
                head = self.head(root)
                proc = self.run_tool(root, manifest, "--apply", name=label)
                self.assertEqual(proc.returncode, 1, label + proc.stdout + proc.stderr)
                self.assertFalse((root / "dev/logs/T9.md").exists())
                self.assertTrue((root / "dev/lanes/R1.md").is_file())
                self.assertEqual(self.head(root), head)

    def test_lane_cost_value_edges(self):
        # T202 review: an empty value is refused, trailing blanks are cut, and
        # the sums line appears only when every value reads `in=<n> out=<n>`.
        manifest = self.cost_manifest("dev/logs/T10.md", [1])
        for label, cost in (("empty", "cost: \n"), ("blank", "cost:   \t\n")):
            with self.subTest(case=label):
                root = self.make_repo(f"lane-cost-{label}", {})
                self.write(root / "dev/lanes/R1.md",
                           f"# R1\n\nBody.\n\nSTATUS: DONE\n{cost}")
                head = self.head(root)
                proc = self.run_tool(root, manifest, "--apply", name=label)
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn("is empty", proc.stderr)
                self.assertFalse((root / "dev/logs/T10.md").exists())
                self.assertTrue((root / "dev/lanes/R1.md").is_file())
                self.assertEqual(self.head(root), head)

        root = self.make_repo("lane-cost-edges", {})
        self.write(root / "dev/lanes/R1.md",
                   "# R1\n\nBody.\n\nSTATUS: DONE\ncost: in=1 out=2 (est)  \t\n")
        self.write(root / "dev/lanes/R2.md", "# R2\n\nSTATUS: DONE\ncost: about five\n")
        manifest = self.cost_manifest("dev/logs/T11.md", [1, 2])
        proc = self.run_tool(root, manifest, "--apply", name="edges")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        text = (root / "dev/logs/T11.md").read_text()
        self.assertIn("\nlane-cost: in=1 out=2 (est)\n", text)
        self.assertIn("## Lane R2\n\nlane-cost: about five\n", text)
        self.assertIn("log dev/logs/T11.md: lane R1: lane-cost: in=1 out=2 (est)",
                      proc.stdout)
        self.assertIn("log dev/logs/T11.md: lane R2: lane-cost: about five", proc.stdout)
        self.assertNotIn("lane sums:", proc.stdout)
        self.assertEqual(sum(1 for line in text.split("\n")
                             if line.startswith("cost: ")), 1)

    # -- acceptance 6 -----------------------------------------------------

    def audit_manifest(self, lane):
        return (
            "batch: T6\n"
            "commit: T6\n"
            "subject: T6: append the audit table\n"
            "path: dev/AUDIT.md\n"
            "path: dev/logs/T6.md\n"
            "log: dev/logs/T6.md\n"
            "merge-audit\n"
            "audit-heading: T6 audit heading\n"
            "audit-sentence: Rows per lane.\n"
            f"audit-lane: R1 {lane}\n")

    def test_merge_audit_appends_keeps_headings_and_checks_tables(self):
        old = "Existing audit text without a final newline"
        root = self.make_repo("audit", {"dev/AUDIT.md": old})
        self.write(root / "dev/logs/T6.md", log_text("T6"))
        lane = self.input_root / "audit" / "R1.md"
        self.write(lane, "# T6 carrier\n\n## Some card heading\n\n"
                         "| a | b |\n| - | - |\n| 1 | 2 |\n")
        proc = self.run_tool(root, self.audit_manifest(lane), "--apply", name="audit")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        after = (root / "dev/AUDIT.md").read_bytes()
        self.assertTrue(after.startswith(old.encode()))
        text = after.decode("utf-8")
        self.assertIn("## T6 audit heading", text)
        self.assertIn("### Lane R1", text)
        self.assertIn("## Some card heading", text)
        self.assertIn("| 1 | 2 |", text)
        self.assertNotIn("T6 carrier", text)

        # A second run finds the block at the end and appends nothing.
        before = (root / "dev/AUDIT.md").read_bytes()
        again = self.run_tool(root, self.audit_manifest(lane), name="audit-again")
        self.assertIn("already up to date", again.stdout)
        self.assertEqual((root / "dev/AUDIT.md").read_bytes(), before)

        # A row with a missing column stops at its address and writes nothing.
        root = self.make_repo("audit-bad", {"dev/AUDIT.md": "Old.\n"})
        self.write(root / "dev/logs/T6.md", log_text("T6"))
        lane = self.input_root / "audit" / "bad.md"
        self.write(lane, "# C\n\n## card\n\n| a | b |\n| - | - |\n| 1 |\n")
        head = self.head(root)
        proc = self.run_tool(root, self.audit_manifest(lane), "--apply", name="audit-bad")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertRegex(proc.stderr, re.escape(str(lane)) + r":7: expected 2 columns, got 1")
        self.assertEqual((root / "dev/AUDIT.md").read_text(), "Old.\n")
        self.assertEqual(self.head(root), head)

        # A pipe inside a code span only warns; the row is not altered.
        root = self.make_repo("audit-pipe", {"dev/AUDIT.md": "Old.\n"})
        self.write(root / "dev/logs/T6.md", log_text("T6"))
        lane = self.input_root / "audit" / "pipe.md"
        self.write(lane, "# C\n\n## card\n\n| a | b |\n| - | - |\n| `a|b` | 2 |\n")
        proc = self.run_tool(root, self.audit_manifest(lane), "--apply", name="audit-pipe")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(f"{lane}:7", proc.stderr)
        self.assertIn("code span", proc.stderr)
        self.assertIn("| `a|b` | 2 |", (root / "dev/AUDIT.md").read_text())

    def test_merge_audit_refuses_a_lane_without_a_carrier_h1(self):
        # Without the check, the first line of such a lane is dropped, so the
        # lane's own `##` heading vanishes from the table. Fail closed instead,
        # with the wording `merge-logs` already uses for its lanes.
        root = self.make_repo("audit-no-h1", {"dev/AUDIT.md": "Old.\n"})
        self.write(root / "dev/logs/T6.md", log_text("T6"))
        lane = self.input_root / "audit" / "no-h1.md"
        self.write(lane, "## card\n\n| a | b |\n| - | - |\n| 1 | 2 |\n")
        head = self.head(root)
        before = (root / "dev/AUDIT.md").read_bytes()
        proc = self.run_tool(root, self.audit_manifest(lane), "--apply",
                             name="audit-no-h1")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(str(lane), proc.stderr)
        self.assertIn("must be an H1", proc.stderr)
        self.assertEqual((root / "dev/AUDIT.md").read_bytes(), before)
        self.assertEqual(self.head(root), head)

    # -- acceptance 7 -----------------------------------------------------

    def test_refused_paths_also_under_apply(self):
        root = self.make_repo("paths", {"dev/logs/keep.md": log_text("keep")})
        outside = self.base / "outside.md"
        self.write(outside, "outside\n")
        os.symlink(outside, root / "escape.md")
        self.write(root / "dev/logs/S.md", log_text("S"))
        for label, value in (
                ("dotdot", "../outside.md"),
                ("absolute", str(outside)),
                ("symlink", "escape.md")):
            with self.subTest(case=label):
                manifest = ("batch: S\n"
                            "commit: S\n"
                            "subject: S: entry\n"
                            f"path: {value}\n"
                            "log: dev/logs/S.md\n")
                head = self.head(root)
                proc = self.run_tool(root, manifest, "--apply", name=f"paths-{label}")
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertEqual(self.head(root), head)
                self.assertEqual(self.staged(root), [])

    # -- acceptance 7b: debug artifact names ------------------------------

    def test_debug_names_refused(self):
        refused = ["vmcore", "vmcore-5.14.0", "vmlinux", "vmlinux-5.14.0-1",
                   "core", "core.4242", "core.x", "app.debug", "x.debug"]
        kept = ["notes.md", "scoreboard.md", "mycore", "a.debug.md", "corefile"]
        for index, name in enumerate(refused):
            with self.subTest(name=name):
                root = self.make_repo(f"debug-refused-{index}")
                self.write(root / "dev" / "notes" / name, "data\n")
                manifest = ("batch: S\n"
                            "commit: S\n"
                            "subject: S: entry\n"
                            f"path: dev/notes/{name}\n")
                head = self.head(root)
                proc = self.run_tool(root, manifest, "--apply",
                                     name=f"debug-refused-{index}")
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn("debug artifact name", proc.stderr)
                self.assertEqual(self.head(root), head)
                self.assertEqual(self.staged(root), [])
        for index, name in enumerate(kept):
            with self.subTest(name=name):
                root = self.make_repo(f"debug-kept-{index}")
                self.write(root / "dev" / "notes" / name, "data\n")
                manifest = ("batch: S\n"
                            "commit: S\n"
                            "subject: S: entry\n"
                            f"path: dev/notes/{name}\n")
                proc = self.run_tool(root, manifest, name=f"debug-kept-{index}")
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn("debug artifact name", proc.stderr)

    def test_debug_glob_keeps_md_names_and_refuses_folders(self):
        folder = ("batch: S\n"
                  "commit: S\n"
                  "subject: S: entry\n"
                  "path: deck/cards/vmcore/\n")
        root = self.make_repo("debug-folder", {"deck/cards/vmcore/keep.md": "notes\n"})
        head = self.head(root)
        proc = self.run_tool(root, folder, "--apply", name="debug-folder")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("debug artifact name", proc.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])

        root = self.make_repo("debug-md", {
            "dev/logs/V.md": "# V\n\nvmcoreinfo-note-contents: approved\n",
            "deck/cards/vmcore/vmcoreinfo-note-contents.md":
                "---\nid: vmcoreinfo-note-contents\n---\n\n# Card\n",
        })
        self.write(root / "deck/cards/vmcore/vmcoreinfo-note-contents.md",
                   "---\nid: vmcoreinfo-note-contents\n---\n\n# Card\n\nNew text.\n")
        self.write(root / "dev/logs/E2.md", log_text("E2"))
        manifest = ("batch: V\n"
                    "commit: E2\n"
                    "subject: E2: one card\n"
                    "path: deck/cards/vmcore/vmcoreinfo-note-contents.md\n"
                    "path: dev/logs/E2.md\n"
                    "log: dev/logs/E2.md\n"
                    "verdict-log: dev/logs/V.md\n")
        proc = self.run_tool(root, manifest, "--apply", name="debug-md")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("debug artifact name", proc.stderr)
        self.assertIn("deck/cards/vmcore/vmcoreinfo-note-contents.md",
                      self.commit_files(root, "HEAD"))

    # -- section 4: staging -------------------------------------------------

    def test_prestaged_and_duplicate_paths(self):
        root = self.make_repo("prestaged", {
            "dev/logs/E1.md": log_text(),
            "dev/logs/other.md": "other\n",
        })
        self.write(root / "dev/logs/E1.md", log_text().rstrip("\n") + "\nMore.\n")
        self.write(root / "dev/logs/other.md", "other changed\n")
        self.git(root, "add", "--", "dev/logs/other.md")
        head = self.head(root)
        proc = self.run_tool(root, self.entry_manifest(), "--apply", name="prestaged-no")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("pre-staged", proc.stderr)
        self.assertEqual(self.head(root), head)

        manifest = ("batch: S\n"
                    "pre-staged: dev/logs/other.md\n"
                    "commit: E1\n"
                    "subject: E1: one entry\n"
                    "path: dev/logs/E1.md\n"
                    "path: dev/logs/other.md\n"
                    "log: dev/logs/E1.md\n")
        proc = self.run_tool(root, manifest, "--apply", name="prestaged-yes")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.commit_files(root, "HEAD"),
                         ["dev/logs/E1.md", "dev/logs/other.md"])

        # One path in two entries is refused before anything is staged.
        duplicate = ("batch: S\n"
                     "commit: E1\n"
                     "subject: E1: one entry\n"
                     "path: dev/logs/E1.md\n"
                     "log: dev/logs/E1.md\n"
                     "commit: E2\n"
                     "subject: E2: another entry\n"
                     "path: dev/logs/E1.md\n")
        head = self.head(root)
        proc = self.run_tool(root, duplicate, "--apply", name="duplicate")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("named by", proc.stderr)
        self.assertEqual(self.head(root), head)
        self.assertEqual(self.staged(root), [])

    # -- section 4b: a moved file is two paths -----------------------------

    MOVE_OLD = "dev/notes/guide.md"
    MOVE_NEW = "dev/archive/guide.md"

    def move_repo(self, name):
        """The old file is committed; the move (one extra line) waits unstaged."""
        root = self.make_repo(name, {self.MOVE_OLD: "one\ntwo\nthree\n"})
        (root / self.MOVE_OLD).unlink()
        self.write(root / self.MOVE_NEW, "one\ntwo\nthree\nfour\n")
        self.write(root / "dev/logs/M1.md", log_text("M1"))
        return root

    def move_manifest(self, prestaged=False):
        prefix = "batch: M\n"
        if prestaged:
            prefix += (f"pre-staged: {self.MOVE_OLD}\n"
                       f"pre-staged: {self.MOVE_NEW}\n")
        return (prefix
                + "commit: M1\n"
                  "subject: M1: move the guide\n"
                  f"path: {self.MOVE_NEW}\n"
                  f"path: {self.MOVE_OLD}\n"
                  "path: dev/logs/M1.md\n"
                  "log: dev/logs/M1.md\n")

    def assert_move_commit(self, root):
        files = self.commit_files_no_renames(root, "HEAD")
        self.assertEqual(files, [self.MOVE_NEW, "dev/logs/M1.md", self.MOVE_OLD])
        status = self.git(root, "show", "--no-renames", "--name-status",
                          "--format=", "HEAD")
        self.assertIn(f"A\t{self.MOVE_NEW}", status)
        self.assertIn(f"D\t{self.MOVE_OLD}", status)
        self.assertFalse((root / self.MOVE_OLD).exists())
        self.assertTrue((root / self.MOVE_NEW).is_file())

    def test_move_commits_the_deleted_and_added_paths(self):
        root = self.move_repo("move")
        proc = self.run_tool(root, self.move_manifest(), "--apply", name="move")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assert_move_commit(root)
        self.assertEqual(self.staged(root), [])
        self.assert_safe_git()

    def test_prestaged_move_is_applied_and_committed(self):
        root = self.move_repo("move-pre")
        self.git(root, "add", "--", self.MOVE_OLD, self.MOVE_NEW)
        proc = self.run_tool(root, self.move_manifest(prestaged=True), "--apply",
                             name="move-pre")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assert_move_commit(root)
        self.assertEqual(self.staged(root), [])
        self.assert_safe_git()

    def test_move_with_space_and_non_ascii_names(self):
        old, new = "dev/a b/gu ide \u00e9.md", "dev/\u00fc dir/gu ide \u00e9.md"
        root = self.make_repo("move-names", {old: "one\ntwo\nthree\n"})
        (root / old).unlink()
        self.write(root / new, "one\ntwo\nthree\nfour\n")
        self.git(root, "add", "--", old, new)
        manifest = (f"batch: M\npre-staged: {old}\npre-staged: {new}\n"
                    f"commit: M1\nsubject: M1: move\npath: {old}\npath: {new}\n")
        proc = self.run_tool(root, manifest, "--apply", name="move-names")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        status = self.git(root, "-c", "core.quotepath=off", "show", "--no-renames",
                          "--name-status", "--format=", "HEAD")
        self.assertIn(f"D\t{old}", status)
        self.assertIn(f"A\t{new}", status)

    def test_prestaged_move_still_refuses_another_staged_path(self):
        root = self.move_repo("move-extra")
        self.write(root / "dev/other.md", "other\n")
        self.git(root, "add", "--", self.MOVE_OLD, self.MOVE_NEW, "dev/other.md")
        head = self.head(root)
        proc = self.run_tool(root, self.move_manifest(prestaged=True), "--apply",
                             name="move-extra")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("dev/other.md", proc.stderr)
        self.assertEqual(self.head(root), head)

    def test_staged_deletion_of_a_file_still_on_disk_is_not_skipped(self):
        root = self.make_repo("rm-cached", {self.MOVE_OLD: "one\ntwo\n"})
        self.git(root, "rm", "-q", "--cached", "--", self.MOVE_OLD)
        manifest = (f"batch: M\npre-staged: {self.MOVE_OLD}\n"
                    f"commit: M1\nsubject: M1: drop\npath: {self.MOVE_OLD}\n")
        head = self.head(root)
        proc = self.run_tool(root, manifest, "--apply", name="rm-cached")
        self.assertEqual(proc.returncode, 4, proc.stdout + proc.stderr)
        self.assertIn("missing", proc.stderr)
        self.assertEqual(self.head(root), head)

    # -- acceptance 8 -----------------------------------------------------

    def status_repo(self, name, content):
        root = self.make_repo(name, {"dev/logs/E1.md": log_text("E1")})
        self.write(root / "dev/logs/E1.md", content)
        return root

    def test_status_rules(self):
        manifest = self.entry_manifest()
        cases = {
            "two-status-lines": log_text().rstrip("\n") + "\nSTATUS: DONE\n",
            "needs-input": log_text(status="STATUS: NEEDS_INPUT: later"),
            "blocked": log_text(status="STATUS: BLOCKED_TOO_COMPLEX: too hard"),
            "missing": "# E1\n\nWork.\n\ncost: in=1 out=1\n",
        }
        for label, content in cases.items():
            with self.subTest(case=label):
                root = self.status_repo(f"status-{label}", content)
                head = self.head(root)
                proc = self.run_tool(root, manifest, "--apply", name="status")
                self.assertEqual(proc.returncode, 1, label + proc.stdout + proc.stderr)
                self.assertEqual(self.head(root), head)
                self.assertEqual(self.staged(root), [])

        root = self.status_repo("status-allowed", log_text(status="STATUS: NEEDS_INPUT: later"))
        head = self.head(root)
        allowed = manifest + "allow-status\n"
        proc = self.run_tool(root, allowed, "--apply", name="status-allowed")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotEqual(self.head(root), head)

    def card_manifest(self):
        return ("batch: V\n"
                "commit: E2\n"
                "subject: E2: one card\n"
                "path: deck/cards/demo/card-a.md\n"
                "path: dev/logs/E2.md\n"
                "log: dev/logs/E2.md\n"
                "verdict-log: dev/logs/V.md\n")

    def card_repo(self, name, verdict, modify_verdict=False):
        root = self.make_repo(name, {
            "dev/logs/V.md": f"# V\n\n{verdict}\n",
            "deck/cards/demo/card-a.md": "---\nid: card-a\n---\n\n# Card\n",
        })
        self.write(root / "deck/cards/demo/card-a.md",
                   "---\nid: card-a\n---\n\n# Card\n\nNew text.\n")
        self.write(root / "dev/logs/E2.md", log_text("E2"))
        if modify_verdict:
            self.write(root / "dev/logs/V.md", f"# V\n\n{verdict}\n\nExtra.\n")
        return root

    def test_verdict_rules(self):
        for label, verdict in (
                ("none", "Reviewed; nothing recorded."),
                ("rejected", "card-a: rejected - the commands are wrong")):
            with self.subTest(case=label):
                root = self.card_repo(f"verdict-{label}", verdict)
                head = self.head(root)
                proc = self.run_tool(root, self.card_manifest(), "--apply", name="verdict")
                self.assertEqual(proc.returncode, 1, label + proc.stdout + proc.stderr)
                self.assertIn("card-a", proc.stderr)
                self.assertEqual(self.head(root), head)

        root = self.card_repo("verdict-modified", "card-a: approved", modify_verdict=True)
        head = self.head(root)
        proc = self.run_tool(root, self.card_manifest(), "--apply", name="verdict-modified")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("modified", proc.stderr)
        self.assertEqual(self.head(root), head)

        root = self.card_repo("verdict-approved", "card-a: approved")
        head = self.head(root)
        proc = self.run_tool(root, self.card_manifest(), "--apply", name="verdict-approved")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotEqual(self.head(root), head)


if __name__ == "__main__":
    unittest.main()

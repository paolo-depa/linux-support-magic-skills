#!/usr/bin/env python3
"""Tests for tools/mkprompt.

The eight cases follow section 5 of dev/workflow-v4.md.  Every case except the
golden one builds its own repository under a temporary directory with a copy of
the real dev/backlog/templates/dispatch.md and stub role templates; the golden
case runs against the real files.

Usage: PYTHONDONTWRITEBYTECODE=1 python3 tools/test_mkprompt.py [-v]
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
TOOL = HERE / "mkprompt"
REAL = HERE.parent
sys.path.insert(0, str(HERE))
import _lib  # noqa: E402

ROLES = ("check", "commit", "editor", "reviewer", "reviewer2", "runner",
         "skill-reviewer", "skill-writer", "survey", "writer")
REPLY_CAP = "Reply in at most 8 lines; the details are in the log."
WORKER_BRIEF = """\
# Worker brief

G1. Local only.
G2. Keep tool output short; print no file twice.
"""
ROLE_STUB = """\
# {role} stub template

Role rules for the stub.
"""


def real_text():
    return (REAL / "dev" / "backlog" / "templates" / "dispatch.md").read_text(
        encoding="utf-8")


def section(text, heading, stop="## "):
    """Lines after the heading up to the next heading, blank edges trimmed."""
    lines = text.split("\n")
    start = next(number for number, line in enumerate(lines)
                 if line.startswith(heading))
    end = len(lines)
    for number in range(start + 1, len(lines)):
        if lines[number].startswith(stop):
            end = number
            break
    body = lines[start + 1:end]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return "\n".join(body)


class MkPromptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="mkprompt-")
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def make_repo(self, dispatch=None, roles=ROLES, worker_brief=WORKER_BRIEF,
                  extra_roles=()):
        folder = self.root / "dev" / "backlog" / "templates"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "dispatch.md").write_text(
            real_text() if dispatch is None else dispatch, encoding="utf-8")
        (self.root / "dev" / "worker-brief.md").write_text(
            worker_brief, encoding="utf-8")
        for role in list(roles) + list(extra_roles):
            (folder / f"{role}.md").write_text(
                ROLE_STUB.format(role=role), encoding="utf-8")

    def run_tool(self, args, repo=None, env=None):
        command = [sys.executable, str(TOOL), *args]
        if repo is not None:
            command += ["--repo", str(repo)]
        merged = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if env:
            merged.update(env)
        return subprocess.run(command, cwd=str(self.root), capture_output=True,
                              env=merged)

    def full(self, role="writer", lane="vmcore", task="T000", tier="M",
             goal="Do the thing.", may_change=("a/path.md",),
             facts="the output of `tools/lane-brief vmcore` and tools/kgrep.",
             acceptance="the checks pass.",
             context="one line of context."):
        args = [role, lane, task]
        if tier is not None:
            args += ["--tier", tier]
        if goal is not None:
            args += ["--goal", goal]
        for path in may_change or ():
            args += ["--may-change", path]
        if facts is not None:
            args += ["--facts", facts]
        if acceptance is not None:
            args += ["--acceptance", acceptance]
        if context is not None:
            args += ["--context", context]
        return args

    def refused(self, args, code, repo=None, env=None, needle=None):
        result = self.run_tool(args, repo=repo, env=env)
        self.assertEqual(result.returncode, code, result.stderr.decode())
        self.assertEqual(result.stdout, b"")
        if needle is not None:
            self.assertIn(needle, result.stderr.decode())
        return result

    # -- acceptance 1: golden against the real template --------------------

    def test_1_golden_worked_example_and_fixed_text_byte_for_byte(self):
        text = real_text()
        expected_fixed = section(text, "## Fixed text")
        example = section(text, "## Worked example")
        args = self.full(
            goal="Write one card on <topic>.",
            may_change=("deck/cards/vmcore/<card-id>.md", "dev/logs/T000.md"),
            facts=("the output of `tools/lane-brief vmcore` (the survey's "
                   "shared and vmcore blocks), tools/kgrep."),
            acceptance=("`tools/validate.py` 0 errors; `tools/claimcheck "
                        "dev/logs/T000.md` exit 0; log ends `STATUS: DONE`."),
            context="the vmcore lane block fixed the tag names; use them unchanged.")
        result = self.run_tool(args, repo=REAL)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        out = result.stdout.decode("utf-8")
        # The fixed text is byte for byte the real section.
        self.assertTrue(out.endswith(expected_fixed + "\n"), out[-200:])
        self.assertEqual(out.count(expected_fixed), 1)

        out_lines = out.rstrip("\n").split("\n")
        # The worked example block ends with the closing sentence that names
        # the tool; the prompt itself ends at the reply-cap line.
        example_lines = example.split("\n")
        cap = example_lines.index(REPLY_CAP)
        note = [line for line in example_lines[cap + 1:] if line.strip()]
        self.assertEqual(len(note), 1, note)
        self.assertIn("`tools/mkprompt writer vmcore T000", note[0])
        example_lines = example_lines[:cap + 1]
        # Every line of the prompt equals the worked example, the first line
        # included: the skeleton says "Task TASK_ID." and so does the example.
        self.assertEqual(out_lines, example_lines)
        self.assertTrue(example_lines[0].startswith("Task T000. Lane: vmcore."))

    # -- acceptance 2: the template drives the output ----------------------

    def test_2_editing_the_template_changes_the_output(self):
        text = real_text()
        edited = text.replace("LOCAL-ONLY RULE (absolute)",
                              "LOCAL RULE (absolute)", 1)
        edited = edited.replace(
            "they hold the rules; do not expect them pasted here.",
            "they hold the rules; do not expect them spelled out here.", 1)
        self.assertNotEqual(edited, text)
        self.make_repo(dispatch=edited)
        result = self.run_tool(self.full(), repo=self.root)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        out = result.stdout.decode("utf-8")
        self.assertIn("LOCAL RULE (absolute)", out)
        self.assertNotIn("LOCAL-ONLY RULE (absolute)", out)
        self.assertIn("do not expect them spelled out here", out)
        self.assertTrue(out.endswith(section(edited, "## Fixed text") + "\n"))

    def test_2_bad_template_shapes_exit_2(self):
        text = real_text()

        def without_heading(value):
            return value.replace("## Fixed text (put in every prompt, verbatim)",
                                 "## Something else", 1)

        def without_bracket(value):
            return value.replace(
                "[the fixed text above, verbatim: the three paragraphs and "
                "the reply-cap line]", "something else", 1)

        def empty_fixed(value):
            lines = value.split("\n")
            start = next(number for number, line in enumerate(lines)
                         if line.startswith("## Fixed text"))
            end = next(number for number in range(start + 1, len(lines))
                       if lines[number].startswith("## "))
            return "\n".join(lines[:start + 1] + [""] + lines[end:])

        def no_context(value):
            return value.replace("Context: CONTEXT", "Context: see above", 1)

        variants = {
            "missing heading": without_heading(text),
            "missing bracket": without_bracket(text),
            "empty fixed": empty_fixed(text),
            "no CONTEXT": no_context(text),
        }
        for name, variant in variants.items():
            with self.subTest(case=name):
                case = self.root / ("case-" + "_".join(name.split()))
                (case / "dev" / "backlog" / "templates").mkdir(parents=True)
                (case / "dev" / "worker-brief.md").write_text(
                    WORKER_BRIEF, encoding="utf-8")
                (case / "dev" / "backlog" / "templates" / "dispatch.md").write_text(
                    variant, encoding="utf-8")
                for role in ROLES:
                    (case / "dev" / "backlog" / "templates" / f"{role}.md").write_text(
                        ROLE_STUB.format(role=role), encoding="utf-8")
                result = self.run_tool(self.full(), repo=case)
                self.assertEqual(result.returncode, 2, result.stderr.decode())
                self.assertEqual(result.stdout, b"")

    # -- acceptance 3: the ten roles --------------------------------------

    def test_3_all_ten_roles_print_and_unknown_roles_exit_2(self):
        self.make_repo()
        for role in ROLES:
            with self.subTest(role=role):
                result = self.run_tool(self.full(role=role), repo=self.root)
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                out = result.stdout.decode("utf-8")
                self.assertIn(f"templates/{role}.md", out)

        self.refused(self.full(role="dispatch"), 2, repo=self.root)
        self.refused(self.full(role="nosuchrole"), 2, repo=self.root)

        self.make_repo(extra_roles=("newrole",))
        result = self.refused(self.full(role="newrole"), 1, repo=self.root)
        self.assertIn("does not list", result.stderr.decode())

    # -- acceptance 4: missing fields -------------------------------------

    def test_4_missing_fields_are_named_and_may_change_is_joined(self):
        self.make_repo()
        result = self.refused(self.full(goal=None, acceptance=None), 1,
                              repo=self.root)
        message = result.stderr.decode()
        self.assertIn("--goal", message)
        self.assertIn("--acceptance", message)

        self.refused(self.full(may_change=()), 1, repo=self.root,
                     needle="--may-change")
        self.refused(self.full(tier=None), 1, repo=self.root, needle="--tier")

        result = self.run_tool(
            self.full(may_change=("one/path.md", "two/path.md")),
            repo=self.root)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertIn("May change only: one/path.md, two/path.md",
                      result.stdout.decode("utf-8"))

    # -- acceptance 5: one-line and path rules ----------------------------

    def test_5_one_line_and_may_change_rules(self):
        self.make_repo()
        cases = {
            "context newline": self.full(context="a\nb"),
            "goal carriage return": self.full(goal="a\rb"),
            "empty facts": self.full(facts=""),
            "empty goal": self.full(goal=""),
            "may-change comma": self.full(may_change=("a, b",)),
            "may-change dotdot": self.full(may_change=("a/../b",)),
        }
        for name, args in cases.items():
            with self.subTest(case=name):
                self.refused(args, 1, repo=self.root)

    # -- acceptance 6: no pasted brief ------------------------------------

    def test_6_no_pasted_brief(self):
        long_line = "G1. " + "x" * 56          # exactly 60 characters
        self.make_repo(worker_brief="# Worker brief\n\n" + long_line + "\n")
        result = self.refused(self.full(context=long_line), 1, repo=self.root)
        self.assertIn("dev/worker-brief.md", result.stderr.decode())

        # The same line, once it is part of the template's fixed text, is fine.
        edited = real_text().replace(REPLY_CAP, long_line + "\n" + REPLY_CAP, 1)
        self.make_repo(dispatch=edited,
                       worker_brief="# Worker brief\n\n" + long_line + "\n")
        result = self.run_tool(self.full(context=long_line), repo=self.root)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertIn(long_line, result.stdout.decode("utf-8"))

        # A H1 of the brief or of a role template is refused.
        self.make_repo()
        self.refused(self.full(context="# Worker brief"), 1, repo=self.root)
        self.refused(self.full(context="# writer stub template"), 1,
                     repo=self.root)

    # -- acceptance 7: the writer rule and the budget ---------------------

    def test_7_writer_rule_budget_and_usage_errors(self):
        self.make_repo()
        facts = "the output of the survey only."
        self.refused(self.full(role="writer", facts=facts), 1, repo=self.root,
                     needle="tools/lane-brief")
        result = self.run_tool(self.full(role="reviewer", facts=facts),
                               repo=self.root)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

        self.refused(self.full() + ["--budget", "50"], 3, repo=self.root,
                     needle="--budget")
        self.refused(self.full(lane="shared"), 2, repo=self.root)
        self.refused(self.full(lane="a b"), 2, repo=self.root)
        self.refused(self.full(tier="X"), 2, repo=self.root)

        # The budget is compared with _lib.tokens of the whole prompt.
        good = self.run_tool(self.full(), repo=self.root)
        self.assertEqual(good.returncode, 0, good.stderr.decode())
        size = _lib.tokens(good.stdout.decode("utf-8"))
        at = self.run_tool(self.full() + ["--budget", str(size)], repo=self.root)
        self.assertEqual(at.returncode, 0, at.stderr.decode())
        over = self.run_tool(self.full() + ["--budget", str(size - 1)],
                             repo=self.root)
        self.assertEqual((over.returncode, over.stdout), (3, b""))

    # -- reply-cap and control-character rules (section 5, line checks 2, 6) --

    def test_reply_cap_rules(self):
        text = real_text()
        # The template's fixed text stops carrying the reply-cap line: exit 2.
        self.make_repo(dispatch=text.replace(REPLY_CAP, "Reply briefly.", 1))
        self.refused(self.full(), 2, repo=self.root)
        # The reply-cap line is no longer the last paragraph of the fixed
        # text: the line check refuses the prompt (exit 1).
        edited = text.replace(
            REPLY_CAP, REPLY_CAP + "\n\nOne more paragraph.", 1)
        self.make_repo(dispatch=edited)
        result = self.refused(self.full(), 1, repo=self.root)
        self.assertIn("last", result.stderr.decode())
        # A field that repeats the reply-cap line makes it occur twice.
        self.make_repo()
        result = self.refused(self.full(goal=REPLY_CAP), 1, repo=self.root)
        self.assertIn("exactly once", result.stderr.decode())

    def test_control_characters_are_refused(self):
        self.make_repo()
        for name in ("goal", "facts", "acceptance", "context"):
            with self.subTest(field=name):
                value = "bell\x07 inside tools/lane-brief"
                self.refused(self.full(**{name: value}), 1, repo=self.root,
                             needle="control character")

    # -- acceptance 8: read-only, deterministic, never runs git -----------

    def snapshot(self):
        return {path.relative_to(self.root).as_posix():
                (path.is_dir(), path.read_bytes() if path.is_file() else None)
                for path in sorted(self.root.rglob("*"))}

    def test_8_is_read_only_deterministic_and_never_runs_git(self):
        self.make_repo()
        before = self.snapshot()
        first = self.run_tool(self.full(), repo=self.root)
        second = self.run_tool(self.full(), repo=self.root)
        self.assertEqual(first.returncode, 0, first.stderr.decode())
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(self.snapshot(), before)

        bindir = self.root / "bin"
        bindir.mkdir()
        marker = self.root / "git-called"
        git = bindir / "git"
        git.write_text(f"#!/bin/sh\necho called > {marker}\n", encoding="utf-8")
        git.chmod(0o755)
        env = {"PATH": str(bindir) + os.pathsep + os.environ.get("PATH", "")}
        result = self.run_tool(self.full(), repo=self.root, env=env)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()

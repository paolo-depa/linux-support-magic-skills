#!/usr/bin/env python3
"""Tests for tools/lane-brief against temporary surveys.

Every case builds its own repository under a temporary directory, so no test
reads or writes the real dev/ surveys. The eight cases follow section 1 of
dev/lane-brief.md.

Usage: tools/test_lane_brief.py [-v]
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "lane-brief"

EXAMPLE = """\
# Example survey
Prose for humans. Never printed.

<!-- lane: shared -->
### Rules for every lane
G1. Quote only output produced locally.
<!-- /lane -->

<!-- lane: vmcore -->
### Card split
| Card id | Scope |
| - | - |
| `crash-bt-basics` | bt and bt -a |
<!-- /lane -->

<!-- lane: vmcore, hang -->
### Lane rules
- Tag every `crash> ` row `unverified`.
<!-- /lane -->

<!-- lane: hang -->
### Card split
| Card id | Scope |
| - | - |
| `hang-d-state` | D state first split |
<!-- /lane -->
"""

GOLDEN = """\
# Lane brief: vmcore (survey: dev/example-fact-survey.md)

## Shared rules

### Rules for every lane
G1. Quote only output produced locally.

## Lane vmcore

### Card split
| Card id | Scope |
| - | - |
| `crash-bt-basics` | bt and bt -a |

### Lane rules
- Tag every `crash> ` row `unverified`.

-- end of lane brief: 1 shared block, 2 lane blocks, about 85 tokens --
"""


class LaneBriefTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="lane-brief-")
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------

    def write(self, rel, text, encoding="utf-8", newline=None):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if newline is not None:
            data = text.encode(encoding).replace(b"\n", newline)
            path.write_bytes(data)
        else:
            path.write_text(text, encoding=encoding)
        return path

    def run_tool(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(TOOL), *args],
                              cwd=str(self.root), capture_output=True,
                              text=True, env=env)

    def snapshot(self):
        return {path.relative_to(self.root).as_posix():
                (path.is_dir(), path.read_bytes() if path.is_file() else None)
                for path in sorted(self.root.rglob("*"))}

    def marker_case(self, text, line, fragment):
        self.write("dev/t.md", text)
        result = self.run_tool("vmcore", "--survey", "dev/t.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(f"dev/t.md:{line}:", result.stderr)
        self.assertIn(fragment, result.stderr)

    # -- acceptance 1: the worked example against a golden file -----------

    def test_1_example_matches_golden_byte_for_byte(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        result = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, GOLDEN)
        # The comma-list block is printed once for vmcore, in file order.
        self.assertEqual(result.stdout.count("### Lane rules"), 1)
        self.assertLess(result.stdout.index("### Card split"),
                        result.stdout.index("### Lane rules"))

    # -- acceptance 2: no marker leaks; a fenced marker is body text ------

    def test_2_markers_do_not_leak_and_fenced_markers_are_ignored(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        result = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("<!--", result.stdout)
        self.assertNotIn("-->", result.stdout)

        fenced = (
            "<!-- lane: vmcore -->\n"
            "### Format example\n"
            "```text\n"
            "<!-- lane: hidden -->\n"
            "<!-- /lane -->\n"
            "```\n"
            "<!-- /lane -->\n"
        )
        self.write("dev/fenced-fact-survey.md", fenced)
        result = self.run_tool("vmcore", "--survey", "dev/fenced-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("### Format example\n```text\n<!-- lane: hidden -->\n"
                      "<!-- /lane -->\n```", result.stdout)

        # The lane named only inside the fence is not a known lane.
        result = self.run_tool("hidden", "--survey", "dev/fenced-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("hidden", result.stderr.split("known lanes:")[-1])

    # -- acceptance 3: unknown lane lists the known lanes -----------------

    def test_3_unknown_lane_exits_1_with_the_known_lanes(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        result = self.run_tool("nope", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown lane nope", result.stderr)
        self.assertIn("hang, vmcore", result.stderr)

        # A name that appears only in a malformed marker is not known.
        self.write("dev/typo-fact-survey.md",
                   "<!-- lane: vmcore -->\n### X\n<!-- /lane -->\n"
                   "```\n<!-- lane: ghost-->\n```\n")
        result = self.run_tool("ghost", "--survey", "dev/typo-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("ghost", result.stderr.split("known lanes:")[-1])

    # -- acceptance 4: every marker error is exit 2 with FILE:LINE --------

    def test_4_marker_errors_exit_2_with_file_and_line(self):
        cases = {
            "unclosed": ("<!-- lane: vmcore -->\n### X\n", 1, "not closed"),
            "stray close": ("<!-- /lane -->\n", 1, "no open block"),
            "nested": ("<!-- lane: vmcore -->\n<!-- lane: hang -->\n"
                       "<!-- /lane -->\n", 2, "inside a block"),
            "typo": ("<!-- lane:vmcore-->\n", 1, "malformed marker"),
            "shared in list": ("<!-- lane: vmcore, shared -->\n<!-- /lane -->\n",
                               1, "comma list"),
            "invalid name": ("<!-- lane: vm/core -->\n<!-- /lane -->\n",
                             1, "invalid lane name"),
        }
        for name, (text, line, fragment) in cases.items():
            with self.subTest(case=name):
                self.marker_case(text, line, fragment)

    # -- acceptance 5: determinism and isolation from other text ----------

    def test_5_output_is_deterministic_and_other_text_is_ignored(self):
        survey = self.write("dev/example-fact-survey.md", EXAMPLE)
        first = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                              "--repo", str(self.root))
        second = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)

        # Edit the outside prose: optional "Prose for humans" at the top, and a
        # trailing paragraph. The brief must not change.
        text = survey.read_text(encoding="utf-8")
        edited = text.replace("Prose for humans. Never printed.",
                              "Entirely different prose.") + "\nAnother note.\n"
        survey.write_text(edited, encoding="utf-8")
        after_prose = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                                    "--repo", str(self.root))
        self.assertEqual(after_prose.stdout, first.stdout)

        # Edit another lane's block: vmcore output stays the same.
        edited = edited.replace("| `hang-d-state` | D state first split |",
                                "| `hang-other` | another split |")
        survey.write_text(edited, encoding="utf-8")
        after_other = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                                    "--repo", str(self.root))
        self.assertEqual(after_other.stdout, first.stdout)

    # -- acceptance 6: the default survey rule ----------------------------

    def test_6_default_survey_rule(self):
        # Exactly one matching file, sorted by name; the H1 uses the repo path.
        self.write("dev/a-fact-survey.md",
                   "<!-- lane: vmcore -->\n### A\n<!-- /lane -->\n")
        self.write("dev/b-fact-survey.md",
                   "<!-- lane: hang -->\n### B\n<!-- /lane -->\n")
        result = self.run_tool("vmcore", "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(survey: dev/a-fact-survey.md)", result.stdout)

        # None matching: exit 1.
        result = self.run_tool("nope", "--repo", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertIn("no survey names lane nope", result.stderr)

        # Two matching: exit 1, both names, and the hint.
        self.write("dev/c-fact-survey.md",
                   "<!-- lane: vmcore -->\n### C\n<!-- /lane -->\n")
        result = self.run_tool("vmcore", "--repo", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertIn("dev/a-fact-survey.md", result.stderr)
        self.assertIn("dev/c-fact-survey.md", result.stderr)
        self.assertIn("pass --survey", result.stderr)

        # --survey overrides the ambiguous default.
        result = self.run_tool("vmcore", "--survey", "dev/c-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(survey: dev/c-fact-survey.md)", result.stdout)
        self.assertIn("### C", result.stdout)

        # A survey with no marker never matches, even as the only candidate.
        other = Path(self.tmp.name) / "other"
        (other / "dev").mkdir(parents=True)
        (other / "dev" / "old-fact-survey.md").write_text(
            "Survey text with no lane marker.\n", encoding="utf-8")
        result = self.run_tool("vmcore", "--repo", str(other))
        self.assertEqual(result.returncode, 1)
        self.assertIn("no survey names lane vmcore", result.stderr)

    # -- acceptance 7: --budget below the output size ---------------------

    def test_7_budget_below_output_exits_3_with_empty_stdout(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        result = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root), "--budget", "1")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, "")

        generous = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                                 "--repo", str(self.root), "--budget", "8000")
        self.assertEqual(generous.returncode, 0, generous.stderr)

    # -- acceptance 8: read-only, and a CR byte is exit 2 -----------------

    def test_8_is_read_only_and_a_cr_is_exit_2(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        before = self.snapshot()
        result = self.run_tool("vmcore", "--survey", "dev/example-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.snapshot(), before)

        self.write("dev/cr-fact-survey.md",
                   "<!-- lane: vmcore -->\n### X\n<!-- /lane -->\n",
                   newline=b"\r\n")
        before = self.snapshot()
        result = self.run_tool("vmcore", "--survey", "dev/cr-fact-survey.md",
                               "--repo", str(self.root))
        self.assertEqual(result.returncode, 2)
        self.assertIn("CR", result.stderr)
        self.assertEqual(self.snapshot(), before)

    # -- review additions (T202): rules the eight cases above leave open ----

    def brief(self, text, lane="a", *extra, env=None):
        self.write("dev/t.md", text)
        merged = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **(env or {}))
        return subprocess.run(
            [sys.executable, str(TOOL), lane, "--survey", "dev/t.md",
             "--repo", str(self.root), *extra],
            cwd=str(self.root), capture_output=True, text=True, env=merged)

    def test_9_a_really_malformed_marker_is_exit_2_not_an_unknown_lane(self):
        result = self.brief("<!-- lane: a -->\nx\n<!-- /lane -->\n"
                            "<!-- lane: ghost-->\ny\n<!-- /lane -->\n", "ghost")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("dev/t.md:4: malformed marker", result.stderr)
        self.assertEqual(result.stdout, "")
        for typo in ("<!-- /lane-->", "<!-- /lane x -->", "<!-- lane -->",
                     "<!-- lane: a,, b -->", "<!-- lanes: a -->"):
            with self.subTest(typo=typo):
                result = self.brief(f"<!-- lane: a -->\nx\n{typo}\n")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("dev/t.md:", result.stderr)

    def test_10_fences_follow_character_and_length(self):
        body = ("<!-- lane: a -->\n"
                "````\n```\n<!-- /lane -->\n~~~\n<!-- lane: b -->\n````\n"
                "```text\n<!-- lane: c -->\n```\n"
                "Inline ```code``` is no fence.\n"
                "<!-- /lane -->\n")
        result = self.brief(body)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("<!-- /lane -->\n~~~\n<!-- lane: b -->", result.stdout)
        self.assertIn("```text\n<!-- lane: c -->\n```", result.stdout)
        # A tilde line does not close a backtick fence: the block stays open.
        result = self.brief("<!-- lane: a -->\n```\n~~~\n<!-- /lane -->\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("dev/t.md:1: block opened here is not closed", result.stderr)

    def test_11_budget_boundary_and_message(self):
        self.write("dev/example-fact-survey.md", EXAMPLE)
        # `_lib.tokens` is the measure; the budget is compared with the output.
        sys.path.insert(0, str(HERE))
        import _lib
        tokens = _lib.tokens(GOLDEN)
        args = ("vmcore", "--survey", "dev/example-fact-survey.md",
                "--repo", str(self.root))
        ok = self.run_tool(*args, "--budget", str(tokens))
        over = self.run_tool(*args, "--budget", str(tokens - 1))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual((over.returncode, over.stdout), (3, ""))
        self.assertIn("over --budget", over.stderr)
        self.assertEqual(self.run_tool(*args, "--budget", "x").returncode, 2)

    def test_12_warnings_do_not_change_the_exit_code(self):
        result = self.brief("<!-- lane: a -->\nx\n<!-- /lane -->\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning: no shared block", result.stderr)
        self.assertNotIn("## Shared rules", result.stdout)
        result = self.brief("<!-- lane: shared -->\n\n<!-- /lane -->\n"
                            "<!-- lane: a -->\nx\n<!-- /lane -->\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning: empty block at dev/t.md:1", result.stderr)

    def test_13_output_is_utf8_whatever_the_locale_and_never_a_traceback(self):
        result = self.brief("<!-- lane: a -->\n### \u00e9 \u00fcn\u00ef\n<!-- /lane -->\n",
                            "a", env={"PYTHONIOENCODING": "ascii", "LC_ALL": "C"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        raw = subprocess.run(
            [sys.executable, str(TOOL), "a", "--survey", "dev/t.md",
             "--repo", str(self.root)], cwd=str(self.root), capture_output=True,
            env=dict(os.environ, PYTHONIOENCODING="ascii", LC_ALL="C",
                     PYTHONDONTWRITEBYTECODE="1"))
        self.assertIn("\u00e9 \u00fcn\u00ef".encode("utf-8"), raw.stdout)

    def test_14_large_input_is_fast_and_blocks_keep_their_order(self):
        text = ("<!-- lane: a -->\n" + "\n" * 100000 + "x\n" + "\n" * 100000
                + "<!-- /lane -->\n<!-- lane: " + ", ".join(f"n{i}" for i in range(20000))
                + " -->\ny\n<!-- /lane -->\n")
        result = self.brief(text)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("\n\nx\n\n-- end of lane brief: 0 shared blocks, 1 lane block",
                      result.stdout)

    def test_15_survey_path_outside_the_repository_prints_as_given(self):
        other = self.root / "elsewhere"
        other.mkdir()
        (other / "s.md").write_text("<!-- lane: a -->\nx\n<!-- /lane -->\n",
                                    encoding="utf-8")
        repo = self.root / "repo"
        repo.mkdir()
        result = subprocess.run(
            [sys.executable, str(TOOL), "a", "--survey", "../elsewhere/s.md",
             "--repo", str(repo)], cwd=str(repo), capture_output=True, text=True,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith(
            "# Lane brief: a (survey: ../elsewhere/s.md)\n"), result.stdout)

    def test_16_default_rule_ignores_markers_inside_fences(self):
        self.write("dev/a-fact-survey.md",
                   "```\n<!-- lane: vmcore -->\n```\n")
        self.write("dev/b-fact-survey.md",
                   "<!-- lane: vmcore -->\n### B\n<!-- /lane -->\n")
        result = self.run_tool("vmcore", "--repo", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(survey: dev/b-fact-survey.md)", result.stdout)

    def test_17_unclosed_line_is_the_open_marker_and_blank_ends_are_trimmed(self):
        result = self.brief("prose\n\n<!-- lane: a -->\nx\n<!-- lane: b -->\n")
        self.assertIn("dev/t.md:5:", result.stderr)          # nested open marker
        result = self.brief("prose\n\n<!-- lane: a -->\nx\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("dev/t.md:3: block opened here is not closed", result.stderr)
        result = self.brief("  <!-- lane: a -->  \n\n \n### H\n  keep  \n\n\n"
                            "<!-- /lane -->\n<!-- lane: a -->\n### I\n<!-- /lane -->\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## Lane a\n\n### H\n  keep  \n\n### I\n\n-- end", result.stdout)


if __name__ == "__main__":
    unittest.main()

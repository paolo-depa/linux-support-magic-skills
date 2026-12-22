#!/usr/bin/env python3
"""Tests for tools/skeleton against temporary copies of the repository.

Every case builds its own repository under a temporary directory: the tools, the
cards a manifest names, and the skill folders under test. No test writes to the
real tree.

Usage: tools/test_skeleton.py [-v]
"""

import importlib.machinery
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
loader = importlib.machinery.SourceFileLoader("skeleton", str(HERE / "skeleton"))
spec = importlib.util.spec_from_loader(loader.name, loader)
skeleton = importlib.util.module_from_spec(spec)
loader.exec_module(skeleton)
lib = skeleton.lib
build = skeleton.build

TOOL_FILES = ["_lib.py", "build.py", "export.py", "validate.py", "skeleton"]
CRASH = "kernel-crash-analysis"
EXTRA_CARD = "oops-address-to-source-line"
CARD_NAME = "symbols-must-match-the-dump"

# A synthetic card for the Gotcha fixtures: one backticked literal and a run of
# plain words a restating Gotcha would repeat.
CARD_TEXT = (
    "---\n"
    "id: symbols-must-match-the-dump\n"
    "---\n\n"
    "# Symbols\n\n"
    "Compare the build id with the dump and the package before trusting the session. "
    "Use `--build-id` when the tool prints it.\n"
)

# Pointers in the shape section 3 of dev/skeleton.md asks for. The four
# hand-written Gotchas of the real skill restate card facts (open question 1),
# which is exactly what the new rule rejects, so the fixture uses pointers.
POINTER_GOTCHAS = """- Symbol build mismatch: symbols-must-match-the-dump
- Dump level leaves no user-space pages: makedumpfile-dump-levels
- A long blocked-task list: crash-blocked-task-forensics
- Build id flag availability: read-kernel-release-from-vmcore
"""

# A synthetic opted-in skill for the regeneration cases (acceptance 1 and 3).
# The fixture must not depend on the real skill's evolving text: its Workflow
# names three of the four dealt cards, and its Rules hold hand lines only, so a
# run has to put the three standard lines first and keep the hand lines.
SYNTH_CARDS = ["kdump-capture-chain", "kdump-failure-modes",
               "symbols-must-match-the-dump", "crash-triage-first-commands"]
SYNTH_UNNAMED = "kdump-failure-modes"  # dealt, never named by the Workflow
SYNTH_SKILL = """---
name: kernel-crash-analysis
description: "Use when a synthetic fixture needs a hand-written skill: open the dump and name the failing path."
license: "CC-BY-4.0 (text), Apache-2.0 (code)"
compatibility: "Needs a shell on the analysis host."
---

# Synthetic crash fixture

An intro paragraph written by hand, with `inline code` and a second sentence.

## Workflow

1. Open `references/kdump-capture-chain.md`. Done when one dump path is known.
2. Match the symbols: `references/symbols-must-match-the-dump.md`. Done when the build ids agree.
3. Triage: `references/crash-triage-first-commands.md`. Done when the first evidence is noted.

## Cards dealt

Stale text that a run replaces.

- not-a-card

## Rules

- Never run a step on a host the user has not named.
- Work on a copy; keep the original input untouched.

## Gotchas

- Symbol build mismatch: symbols-must-match-the-dump
- Unexpected dump level: kdump-capture-chain
"""


class SkeletonTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="skeleton-")
        manifest = build.read_manifest(ROOT / "skills" / CRASH)
        self.root = self.make_repo("main", manifest + [EXTRA_CARD], [CRASH])
        self.crash = self.root / "skills" / CRASH
        self.skill_md = self.crash / "SKILL.md"

    def tearDown(self):
        self.tmp.cleanup()

    # -- fixtures ---------------------------------------------------------

    def make_repo(self, name, cards, skills):
        """A repository holding the tools, `cards` (by id) and `skills`."""
        root = Path(self.tmp.name) / name
        (root / "tools").mkdir(parents=True)
        for tool in TOOL_FILES:
            shutil.copyfile(HERE / tool, root / "tools" / tool)
        copied = set()
        for card_id in cards:
            self.copy_card(root, card_id, copied)
        for skill in skills:
            shutil.copytree(ROOT / "skills" / skill, root / "skills" / skill)
        export = self.run_tool(script="export.py", root=root)
        self.assertEqual(export.returncode, 0, export.stdout + export.stderr)
        self.assertTrue((root / "deck" / "index.jsonl").is_file())
        return root

    def copy_card(self, root, card_id, copied):
        """Copy one card, and the cards its `## Related` section names."""
        if card_id in copied:
            return
        copied.add(card_id)
        matches = list((ROOT / "deck" / "cards").glob(f"*/{card_id}.md"))
        self.assertEqual(len(matches), 1, f"fixture drift: card {card_id}")
        target = root / "deck" / "cards" / matches[0].parent.name
        target.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(matches[0], target / matches[0].name)
        related = lib.sections(lib.load_card(matches[0]).body).get("Related", "")
        for line in related.split("\n"):
            link = line.strip()
            if link.startswith("- ") and ":" in link:
                self.copy_card(root, link[2:].split(":", 1)[0].strip(), copied)

    def run_tool(self, *args, script="skeleton", root=None):
        return subprocess.run(
            [sys.executable, f"tools/{script}", *args],
            cwd=str(root or self.root), capture_output=True, text=True)

    def default_headers(self):
        text = self.skill_md.read_text(encoding="utf-8")
        fm_text, body = lib.split_front_matter(text)
        fm, _ = lib.parse_yaml_subset(fm_text)
        h1, _, _ = skeleton.split_body(body)
        return {
            "title": h1[2:].strip(),
            "description": fm["description"],
            "license": fm["license"],
            "compatibility": fm["compatibility"],
            "topics": "vmcore, debug-artifacts",
        }

    def set_headers(self, **overrides):
        values = self.default_headers()
        values.update(overrides)
        path = self.crash / "references.txt"
        rest = [line for line in path.read_text(encoding="utf-8").split("\n")
                if not line.startswith("#!")]
        lines = [f"#! {key}: {value}" for key, value in values.items()] + rest
        path.write_text("\n".join(lines), encoding="utf-8")
        return values

    def make_legacy_skill(self, root, name, card_id):
        """A skill written before dev/skeleton.md: no `#!` header line, a
        hand-written SKILL.md and the card copy its work names."""
        skill = root / "skills" / name
        (skill / "references").mkdir(parents=True)
        (skill / "references.txt").write_text(
            "# Hand-written list, no `#!` header line: tools/skeleton skips it.\n"
            f"{card_id}\n", encoding="utf-8")
        # tools/build.py --check still guards a manifest that names cards, so
        # the copy matches the deck; only the missing headers make it legacy.
        source = next((root / "deck" / "cards").glob(f"*/{card_id}.md"))
        shutil.copyfile(source, skill / "references" / source.name)
        (skill / "SKILL.md").write_text(
            "---\n"
            "name: legacy-hang\n"
            "description: A hand-written skill, not generated by tools/skeleton.\n"
            "---\n\n"
            "# Legacy hang analysis\n\n"
            f"1. Open `references/{card_id}.md`.\n\n"
            "## Rules\n\n"
            "- A hand-written rule.\n",
            encoding="utf-8")
        return skill

    def use_pointer_gotchas(self):
        text = self.skill_md.read_text(encoding="utf-8")
        marker = "## Gotchas\n"
        start = text.index(marker) + len(marker)
        self.skill_md.write_text(text[:start] + "\n" + POINTER_GOTCHAS, encoding="utf-8")

    def use_synthetic_skill(self):
        """Replace the copied skill's SKILL.md and manifest by SYNTH_SKILL, then
        place the references the way tools/build.py would."""
        self.skill_md.write_text(SYNTH_SKILL, encoding="utf-8")
        (self.crash / "references.txt").write_text(
            "\n".join(SYNTH_CARDS) + "\n", encoding="utf-8")
        result = self.run_tool(script="build.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def parse(self, text):
        fm_text, body = lib.split_front_matter(text)
        fm, errors = lib.parse_yaml_subset(fm_text)
        h1, intro, sections = skeleton.split_body(body)
        return fm, errors, h1, intro, dict(sections), body

    def cards_dealt(self, sections):
        return [line[2:].strip() for line in sections["Cards dealt"].split("\n")
                if line.startswith("- ")]

    def prepare(self):
        self.set_headers()
        self.use_pointer_gotchas()
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # -- acceptance 1 -----------------------------------------------------

    def test_round_trip_keeps_hand_content(self):
        self.use_synthetic_skill()
        header_values = self.set_headers()
        before = self.skill_md.read_text(encoding="utf-8")
        _, _, _, intro_before, found_before, _ = self.parse(before)

        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        after = self.skill_md.read_text(encoding="utf-8")
        fm, errors, h1, intro_after, found_after, body = self.parse(after)

        self.assertEqual(errors, [])
        self.assertEqual(fm["name"], CRASH)
        for key in ("description", "license", "compatibility"):
            self.assertEqual(fm[key], header_values[key], key)
        self.assertEqual(h1, f"# {header_values['title']}")
        self.assertEqual(intro_after, intro_before)
        for name in ("Workflow", "Gotchas"):
            self.assertEqual(found_after[name], found_before[name], name)
        rules = [line for line in found_after["Rules"].split("\n") if line.strip()]
        self.assertEqual(rules[:len(skeleton.STANDARD_RULES)], skeleton.STANDARD_RULES)
        hand_before = [line for line in found_before["Rules"].split("\n") if line.strip()]
        self.assertTrue(hand_before)
        self.assertFalse(set(hand_before) & set(skeleton.STANDARD_RULES))
        self.assertEqual(rules[len(skeleton.STANDARD_RULES):], hand_before)
        self.assertEqual(self.cards_dealt(found_after), build.read_manifest(self.crash))
        self.assertLessEqual(lib.tokens(body), 1000)

        validate = self.run_tool(script="validate.py")
        self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
        self.assertIn("0 errors", validate.stdout)

    # -- acceptance 2 -----------------------------------------------------

    def test_second_run_changes_no_byte_and_check_finds_edits(self):
        self.prepare()
        first = self.skill_md.read_bytes()
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertEqual(self.skill_md.read_bytes(), first)

        check = self.run_tool("--check")
        self.assertEqual(check.returncode, 0, check.stderr)

        # The description is read from this fixture's front matter, not copied
        # from the real skill's text, so editing that skill cannot break this.
        description = self.default_headers()["description"]
        edits = {
            "standard line": (skeleton.STANDARD_RULES[1],
                              skeleton.STANDARD_RULES[1] + " Extra."),
            "front matter": (description, description + " Extra."),
            "card list": ("- kdump-capture-chain\n", ""),
        }
        for name, (old, new) in edits.items():
            with self.subTest(edit=name):
                text = first.decode("utf-8")
                self.assertIn(old, text)
                self.skill_md.write_text(text.replace(old, new, 1), encoding="utf-8")
                check = self.run_tool("--check")
                self.assertEqual(check.returncode, 1, f"{name}: {check.stderr}")

    # -- acceptance 3 -----------------------------------------------------

    def test_manifest_add_remove_reorder_changes_only_generated_blocks(self):
        self.use_synthetic_skill()
        self.set_headers()
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        before = self.skill_md.read_text(encoding="utf-8")
        _, _, _, intro, found, _ = self.parse(before)
        manifest = self.crash / "references.txt"

        def regenerate():
            result = self.run_tool()
            self.assertEqual(result.returncode, 0, result.stderr)
            text = self.skill_md.read_text(encoding="utf-8")
            _, _, _, new_intro, new_found, _ = self.parse(text)
            self.assertEqual(new_intro, intro)
            for name in ("Workflow", "Rules", "Gotchas"):
                self.assertEqual(new_found[name], found[name], name)
            self.assertEqual(self.cards_dealt(new_found), build.read_manifest(self.crash))
            return text

        # add, with the topic the new card belongs to
        self.set_headers(topics="vmcore, debug-artifacts, kernel-log")
        with manifest.open("a", encoding="utf-8") as handle:
            handle.write(f"{EXTRA_CARD}\n")
        self.assertIn(EXTRA_CARD, regenerate())

        # remove a card the Workflow does not name
        dropped = SYNTH_UNNAMED
        self.assertNotIn(dropped, found["Workflow"])
        self.assertIn(dropped, self.skill_md.read_text(encoding="utf-8"))
        lines = [line for line in manifest.read_text(encoding="utf-8").split("\n")
                 if line.strip() != dropped]
        manifest.write_text("\n".join(lines), encoding="utf-8")
        self.assertNotIn(dropped, regenerate())

        # reorder: first id to the end
        ids = build.read_manifest(self.crash)
        ids = ids[1:] + ids[:1]
        headers = [line for line in manifest.read_text(encoding="utf-8").split("\n")
                   if line.startswith("#!")]
        manifest.write_text("\n".join(headers + [""] + ids) + "\n", encoding="utf-8")
        text = regenerate()
        _, _, _, _, new_found, _ = self.parse(text)
        self.assertEqual(self.cards_dealt(new_found), ids)

    # -- acceptance 4 -----------------------------------------------------

    def test_foreign_duplicate_misordered_section_exits_2_without_write(self):
        self.prepare()
        good = self.skill_md.read_text(encoding="utf-8")
        # A second opted-in skill that is out of date: a broken layout anywhere
        # must leave it untouched too.
        second = self.make_skill("second-skill", [
            f"#! {key}: {value}" for key, value in self.default_headers().items()])
        second_md = second / "SKILL.md"
        second_md.write_text(second_md.read_text(encoding="utf-8") + "\nExtra line.\n",
                             encoding="utf-8")
        stale = second_md.read_bytes()
        head, _, rest = good.partition("## Rules")
        rules, _, gotchas = rest.partition("## Gotchas")
        cases = {
            "foreign": good.replace("## Gotchas", "## Appendix\n\nText.\n\n## Gotchas", 1),
            "duplicate": good.replace("## Gotchas", "## Rules\n\n- extra\n\n## Gotchas", 1),
            "misordered": head + "## Gotchas" + gotchas.rstrip("\n") + "\n\n## Rules" + rules,
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.skill_md.write_text(text, encoding="utf-8")
                result = self.run_tool()
                self.assertEqual(result.returncode, 2, f"{name}: {result.stdout}{result.stderr}")
                self.assertEqual(self.skill_md.read_text(encoding="utf-8"), text)
                self.assertEqual(second_md.read_bytes(), stale)

    def test_missing_section_is_added_with_its_placeholder(self):
        self.prepare()
        good = self.skill_md.read_text(encoding="utf-8")
        cut = good.split("## Gotchas")[0].rstrip("\n") + "\n"
        self.skill_md.write_text(cut, encoding="utf-8")
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.skill_md.read_text(encoding="utf-8")
        self.assertIn("## Gotchas\n\n" + skeleton.GOTCHA_PLACEHOLDER, text)

    def test_new_skill_fails_once_per_placeholder_then_passes(self):
        result = self.run_tool("--new", "demo-skill", "--card", "symbols-must-match-the-dump")
        self.assertEqual(result.returncode, 0, result.stderr)
        skill = self.root / "skills" / "demo-skill"
        self.assertTrue((skill / "references.txt").is_file())
        # tools/build.py owns references/; place the copy the way it would.
        card = next((self.root / "deck" / "cards").glob("*/symbols-must-match-the-dump.md"))
        (skill / "references").mkdir()
        shutil.copyfile(card, skill / "references" / card.name)

        validate = self.run_tool(script="validate.py")
        self.assertEqual(validate.returncode, 1, validate.stdout)
        todo = [line for line in validate.stdout.split("\n")
                if line.startswith(f"ERROR skills/demo-skill") and "TODO(skeleton)" in line]
        self.assertEqual(len(todo), 2, validate.stdout)
        self.assertEqual([line for line in validate.stdout.split("\n")
                          if line.startswith("ERROR skills/demo-skill")
                          and "TODO(skeleton)" not in line], [])

        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        text = text.replace(
            skeleton.WORKFLOW_PLACEHOLDER,
            "1. Open `references/symbols-must-match-the-dump.md`. "
            "Done when the release and the build id agree.")
        text = text.replace(
            skeleton.GOTCHA_PLACEHOLDER, "- Symbol mismatch: symbols-must-match-the-dump")
        (skill / "SKILL.md").write_text(text, encoding="utf-8")

        validate = self.run_tool(script="validate.py")
        self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
        self.assertIn("0 errors", validate.stdout)
        check = self.run_tool("--check")
        self.assertEqual(check.returncode, 0, check.stderr)

        again = self.run_tool("--new", "demo-skill", "--card", "symbols-must-match-the-dump")
        self.assertEqual(again.returncode, 2)

    # -- acceptance 5 -----------------------------------------------------

    def make_skill(self, name, headers, cards=(CARD_NAME,)):
        skill = self.root / "skills" / name
        skill.mkdir(parents=True)
        (skill / "references.txt").write_text(
            "\n".join(headers + list(cards)) + "\n", encoding="utf-8")
        header_spec = skeleton.load_spec(skill)
        text = skeleton.render(header_spec, "", {})
        # Fill the two placeholders so only the manifest fault under test shows.
        text = text.replace(
            skeleton.WORKFLOW_PLACEHOLDER,
            f"1. Open `references/{cards[0]}.md`. Done when the fact is checked.")
        text = text.replace(skeleton.GOTCHA_PLACEHOLDER, f"- Mismatch: {cards[0]}")
        (skill / "SKILL.md").write_text(text, encoding="utf-8")
        return skill

    def test_front_matter_and_manifest_rules(self):
        self.prepare()
        fm, _, _, _, _, _ = self.parse(self.skill_md.read_text(encoding="utf-8"))
        self.assertEqual(list(fm), ["name", "description", "license", "compatibility"])
        self.assertLessEqual(set(fm), lib.SKILL_KEYS)

        card = CARD_NAME
        base = ["#! title: Demo", "#! description: Trigger sentence.", "#! description: Again.",
                "#! compatibility: Needs a shell.", "#! topics: debug-artifacts"]
        good = ["#! title: Demo", "#! description: Trigger sentence.",
                "#! compatibility: Needs a shell.", "#! topics: debug-artifacts"]

        def errors(name, headers, cards=(card,)):
            skill = self.make_skill(name, headers, list(cards))
            return skeleton.check_skill(skill)[0]

        self.assertEqual(errors("demo-good", good), [])
        self.assertTrue(any("repeated header key `description`" in e
                            for e in errors("demo-repeat", base)))
        self.assertTrue(any("holds a double quote" in e
                            for e in errors("demo-quote", [
                                "#! title: Demo", '#! description: "quoted"',
                                "#! compatibility: Needs a shell.",
                                "#! topics: debug-artifacts"])))
        self.assertTrue(any("missing header `#! compatibility:`" in e
                            for e in errors("demo-missing", [
                                "#! title: Demo", "#! description: Trigger sentence.",
                                "#! topics: debug-artifacts"])))
        self.assertTrue(any("unknown header key `owner`" in e
                            for e in errors("demo-unknown", good + ["#! owner: me"])))
        self.assertTrue(any("not one of" in e
                            for e in errors("demo-topic", [
                                "#! title: Demo", "#! description: Trigger sentence.",
                                "#! compatibility: Needs a shell.",
                                "#! topics: debug-artifacts, nonsense"])))
        self.assertTrue(any("has topic `debug-artifacts`" in e
                            for e in errors("demo-card-topic", [
                                "#! title: Demo", "#! description: Trigger sentence.",
                                "#! compatibility: Needs a shell.", "#! topics: vmcore"])))
        self.assertTrue(any("the limit is 1024" in e
                            for e in errors("demo-long", [
                                "#! title: Demo", f"#! description: {'x' * 1025}",
                                "#! compatibility: Needs a shell.",
                                "#! topics: debug-artifacts"])))
        long_warnings = skeleton.check_skill(self.make_skill("demo-warn", [
            "#! title: Demo", f"#! description: {'x' * 301}",
            "#! compatibility: Needs a shell.", "#! topics: debug-artifacts"]))[1]
        self.assertTrue(any("keep it under about 300" in w for w in long_warnings), long_warnings)
        compat = skeleton.check_skill(self.make_skill("demo-compat", [
            "#! title: Demo", "#! description: Trigger sentence.",
            f"#! compatibility: {'y' * 501}", "#! topics: debug-artifacts"]))
        self.assertEqual(compat[0], [])  # the 500 limit is a warning only
        self.assertTrue(any("keep it under about 500" in w for w in compat[1]), compat)
        bad_name = self.make_skill("Demo_Skill", good, [card])
        self.assertTrue(any("lowercase hyphen slug" in e
                            for e in skeleton.check_skill(bad_name)[0]))

    # -- acceptance 6 -----------------------------------------------------

    def test_gotcha_fixtures(self):
        cards = {"symbols-must-match-the-dump": CARD_TEXT,
                 "other-card": "---\nid: other-card\n---\n\n# Other\n\nText.\n"}
        dealt = {"symbols-must-match-the-dump"}

        def problems(line):
            return skeleton.gotcha_problems(line, dealt, cards)

        errors, warnings = problems("- Symbols confuse people")
        self.assertTrue(any("needs the id of a card" in e for e in errors), errors)
        errors, _ = problems("- Pointer: other-card")
        self.assertTrue(any("does not deal" in e for e in errors), errors)
        errors, _ = problems("- Build id: `--build-id` on symbols-must-match-the-dump")
        self.assertTrue(any("repeats the card literal `--build-id`" in e for e in errors), errors)
        errors, _ = problems(
            "- Compare the build id with the dump and the package: symbols-must-match-the-dump")
        self.assertTrue(any("shares 6 words" in e for e in errors), errors)

        errors, warnings = problems("- Symbol mismatch: symbols-must-match-the-dump")
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

        _, warnings = problems(
            "- " + "a long trap word run that keeps going and going " * 3
            + "symbols-must-match-the-dump")
        self.assertTrue(any("characters; keep it under 120" in w for w in warnings), warnings)
        _, warnings = problems("- On rhel9 the path moved: symbols-must-match-the-dump")
        self.assertTrue(any("names a release or version" in w for w in warnings), warnings)
        _, warnings = problems("- Since 5.14 it differs: symbols-must-match-the-dump")
        self.assertTrue(any("names a release or version" in w for w in warnings), warnings)

    # -- acceptance 7 -----------------------------------------------------

    def test_references_and_legacy_skill_are_untouched(self):
        self.set_headers()
        self.use_pointer_gotchas()
        references = {path.name: path.read_bytes()
                      for path in (self.crash / "references").iterdir()}
        self.prepare()
        self.assertEqual({path.name: path.read_bytes()
                          for path in (self.crash / "references").iterdir()}, references)
        result = self.run_tool("--check", script="build.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        legacy_root = self.make_repo("legacy", [CARD_NAME], [])
        legacy = self.make_legacy_skill(legacy_root, "legacy-hang", CARD_NAME)
        before = {path: path.read_bytes() for path in legacy.rglob("*") if path.is_file()}
        result = self.run_tool(root=legacy_root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 skills", result.stdout)
        self.assertEqual({path: path.read_bytes()
                          for path in legacy.rglob("*") if path.is_file()}, before)
        result = self.run_tool("--check", script="build.py", root=legacy_root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # -- section 1: --audit -----------------------------------------------

    def test_audit_lists_undealt_cards_and_never_fails(self):
        self.set_headers()
        result = self.run_tool("--audit")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0 undealt cards", result.stdout)

        self.set_headers(topics="vmcore, debug-artifacts, kernel-log")
        result = self.run_tool("--audit")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"kernel-log/{EXTRA_CARD} undealt", result.stdout)

        # A broken header still yields exit 0: the audit never fails.
        path = self.crash / "references.txt"
        path.write_text("\n".join(line for line in path.read_text().split("\n")
                                 if not line.startswith("#! description:")), encoding="utf-8")
        self.assertEqual(self.run_tool("--audit").returncode, 0)


if __name__ == "__main__":
    unittest.main()

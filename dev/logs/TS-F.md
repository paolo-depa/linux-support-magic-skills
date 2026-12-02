# TS-F skeleton test independent of real skills

## What changed and why

`tools/test_skeleton.py`, acceptance 7 (`test_references_and_legacy_skill_are_untouched`), used the real `kernel-hang-analysis` skill as its "skill without `#!` header" fixture. T094 converted that skill, so the test broke: its copied deck no longer held the cards the new manifest names, and `tools/build.py --check` exited 2 with `build: kernel-hang-analysis: references.txt names unknown card 'kdump-capture-chain'`. The test's remaining assertions also only passed because the generated SKILL.md happened to be canonical. A test must not depend on a real skill's state.

The test now builds the fixture itself. New helper `make_legacy_skill(root, name, card_id)` writes, inside the test's temporary repository:

- `skills/legacy-hang/references.txt`: a comment line and one card id, with no `#!` header line, so `tools/skeleton`'s `has_headers` marks it legacy and `managed_skills` skips it;
- `skills/legacy-hang/SKILL.md`: a hand-written, deliberately non-canonical body (no `Workflow`, `Rules` only), so a tool that wrongly managed it would rewrite it and the byte comparison would fail;
- `skills/legacy-hang/references/<card_id>.md`: the card copy, because `tools/build.py --check` still guards any manifest that names cards; the copy matches the deck, so only the missing headers make the skill legacy.

The test keeps its name and intent: it runs `tools/skeleton` and `tools/build.py --check` on that repository, asserts exit 0, asserts both tools report it as skipped (`0 skills`), and asserts every file under the skill is byte-identical afterwards. The now-unused `HANG` constant is gone.

One more test changed: `test_second_run_changes_no_byte_and_check_finds_edits` hard-coded the string `L3 kernel dump analysis`, a copy of the real `kernel-crash-analysis` description. It held, but it is a literal taken from a real skill's text, so the edit pair now derives its `old` value from the fixture's own front matter (`self.default_headers()["description"]`) and appends ` Extra.`. Same assertion, no real-state literal. Nothing else was refactored.

## Scan of tools/test_skeleton.py: real names and repository literals

- `setUp` + `make_repo(..., [CRASH])` + `default_headers`: every case copies the real `kernel-crash-analysis` skill and reads its manifest. Holds now; kept, because dev/skeleton.md acceptance 1 to 3 are defined as a round trip on that skill.
- `make_repo` / `copy_card`: copies card files and their `Related` cards from `deck/cards/`. Holds now; the deck is the intended input, and `copy_card` fails loudly on fixture drift.
- `POINTER_GOTCHAS`: four card ids that must be in CRASH's manifest. Holds now; depends on the real manifest, so a manifest change fails the test loudly, not silently.
- `test_second_run_changes_no_byte_and_check_finds_edits`: `L3 kernel dump analysis` (real skill text) replaced by a derived value; `- kdump-capture-chain\n` (a card id) kept, because card ids are permanent by AGENTS.md. Holds now.
- `test_manifest_add_remove_reorder_changes_only_generated_blocks`: `task-struct-state-field-rename` must be in CRASH's manifest and absent from its Workflow. Holds now; if the card left the manifest the removal would become a no-op and `assertNotIn` would pass trivially.
- `test_audit_lists_undealt_cards_and_never_fails`: `EXTRA_CARD` (`oops-address-to-source-line`) and its `kernel-log` topic. Holds now.
- `test_new_skill_fails_once_per_placeholder_then_passes`: real card id `symbols-must-match-the-dump`, copied from the fixture deck. Holds now.
- `test_gotcha_fixtures`: uses card ids but with the synthetic `CARD_TEXT`/`cards` dict, not repository text. Independent; holds.
- `test_round_trip_keeps_hand_content`, `test_foreign_duplicate_...`, `test_missing_section_...`, `test_front_matter_and_manifest_rules`: use `CARD_NAME` as a name only and generate their content. Holds; no repository literal.

## Scan of tools/test_validate.py (read only, report only)

It copies the real `deck/cards/` and hard-codes card ids and exact card file text, for example `vmcore/task-struct-state-field-rename.md` with `verified: unverified`, `kernel-log/oops-address-to-source-line.md`, `kernel-log/kernel-taint-flags-decode.md` with `topic: kernel-log`, `vmcore/kdump-failure-modes.md` with `| sles | \`systemctl status kdump\` | unverified |` and `artifacts: [vmcore]`, `vmcore/read-kernel-release-from-vmcore.md` with `| all | \`crash --osrelease <VMCORE>\` | man |`, `kernel-log/nfs-hang-d-state-and-killable-waits.md`, `kernel-log/oops-saved-log-decode-script.md`, `vmcore/vmcoreinfo-note-contents.md`. All hold now (21 tests OK) and none touches a skill. Each `mutate` asserts its `old` text is present and prints `fixture drift`, so a card edit fails with a clear message rather than silently. No change made.

## Scan of tools/test_taskcommit.py (read only, report only)

All fixtures are synthetic: stub `tools/` scripts, temp git repositories, names such as `demo`, `card-a`, `E1`, `T5`. No real skill name, card id or repository file content. Holds (10 tests OK). No change made.

## Verification

- `python3 tools/test_skeleton.py`: 10 tests, OK (was 9 of 10 before).
- `python3 tools/validate.py`: `105 cards, 3 skills: 0 errors, 128 warnings` (same as before).
- `python3 tools/build.py --check`: `3 skills, references up to date`, exit 0 (same as before).
- `python3 tools/skeleton --check`: `2 skills, up to date`, exit 0 (same as before).

STATUS: DONE
cost: in=26000 out=2300 (estimate)

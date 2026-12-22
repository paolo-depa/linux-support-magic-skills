# G5C-FX2: fix the two stale fixtures in `tools/test_skeleton.py` (tier H, editor)

Read: `dev/logs/G5C-FX.md`, `tools/test_skeleton.py`, `tools/skeleton` (lines 208-264, 321-372), `dev/skeleton.md` sections 4-5. Both defects verified: `rules[3:] == hand_before` cannot hold when the before-Rules already start with the standard lines (`tools/skeleton:231`, `:347-353`), and step 7 of the real Workflow now names `task-struct-state-field-rename`, so no dealt card is left unnamed (the old drop premise cannot be rebuilt from the real skill). `git diff HEAD` showed the test file unchanged before this lane.

## Change (only `tools/test_skeleton.py`; no tool, skill, card or doc touched)

- Added `SYNTH_SKILL`, `SYNTH_CARDS`, `SYNTH_UNNAMED` and the helper `use_synthetic_skill()`. It overwrites, in the temporary repo copy only, the copied skill's `SKILL.md` and manifest with a synthetic skill (4 real stable cards, Workflow names 3, stale `Cards dealt`, hand-only Rules, pointer Gotchas), then runs `build.py` to place the references.
- `test_round_trip_keeps_hand_content`: uses the synthetic skill. Its before-Rules hold hand lines only, so the original assertions (standard lines first, `rules[3:] == hand_before`) stay as written and now hold. Two guard asserts added: `hand_before` is non-empty and holds no standard line.
- `test_manifest_add_remove_reorder_changes_only_generated_blocks`: uses the synthetic skill; the dropped card is `kdump-failure-modes`, asserted to be dealt but not in the Workflow. Add, drop, reorder assertions unchanged.
- Why not a smaller edit: restating the assertions against the real skill still leaves the drop case unbuildable (it names all 16 cards) and keeps both tests tied to a skill that changes with each review.

## Verification

- `python3 -B tools/test_skeleton.py`: 10 tests, OK.
- CI loop (`python3 -B` for each `tools/test_*.py`): files=26 failures=0.
- `python3 -B tools/validate.py`: 216 cards, 24 skills: 0 errors, 0 warnings.
- `git status --short`: this lane changed only `tools/test_skeleton.py` and `dev/logs/G5C-FX2.md`.

STATUS: DONE

cost: in=40000 out=6000 (estimate)

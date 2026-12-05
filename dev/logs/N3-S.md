# N3-S: lane block E4-KDRP added to the E4 survey

Task N3-S, lane N3-S, role editor, tier M.

## Files changed

- `dev/e4a-fact-survey.md`: one new block `<!-- lane: E4-KDRP -->` to `<!-- /lane -->` (28 added lines), placed after the E4-KDET block and before `## Open items (outside the blocks)`. `git diff --stat`: 28 insertions, 0 deletions; no other line changed.
- `dev/logs/N3-S.md`: this log.

## Checks

- Clash check before the edit: `grep -rn "E4-KDRP" dev tools` printed nothing; no marker or lane name clash.
- Block order: `### Rules specific to E4-KDRP`, `### Card split (E4-KDRP)`, `### Claims (E4-KDRP)`, as in the E4-KDET block.
- Split table: one row, `kernel-lockdep-and-kmemleak-report-strings-and-table-limits`, reference, 450 to 560, claims KD-3, KD-4, KD-5, KD-14; Related ids exist: `deck/cards/debug-artifacts/kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost.md`, `deck/cards/kernel-log/kernel-taint-flags-decode.md`.
- Claims table header is copied from the E4-KDET claims table; the four rows were copied programmatically from the E4-KDET block (no rewording).
- Row checks, `grep -c -x -F -- "<full row line>" dev/e4a-fact-survey.md` (expected 3: E4-KDBG, E4-KDET, E4-KDRP):
  - KD-3: 3
  - KD-4: 3
  - KD-5: 3
  - KD-14: 3
- `tools/lane-brief E4-KDRP`: exit 0, printed the shared block and the new block (about 1918 tokens).
- `python3 tools/validate.py`: 210 cards, 20 skills: 0 errors, 185 warnings (warnings pre-existing, none from this lane).
- `git status --short`: only `dev/e4a-fact-survey.md` modified by this lane; `dev/logs/N3-SW.md`, `dev/logs/N3-V.md`, `skills/log-triage/` are untracked paths of other lanes, not touched.

Temporary files: none created (the edit ran as an inline script, no file written).

Result: E4-KDRP block added, four rows copied byte for byte, lane-brief exit 0, validator 0 errors.
STATUS: DONE
cost: in=30000 out=4000 (estimate)

# N4 phase handoff

## State
- Epic N4, after the lanes; HEAD before the batch 530130b; the batch commits are listed by git log; nothing pushed.
- Counts (tools/state): 211 cards, 13 topics, 379 questions, 20 skills, 22 test files; validate 0 errors and 2 warnings (both the heuristic warning about a command that may change state without a CONFIRM WITH HUMAN line); eval identical to N3-G (overall 0.98).
- Done: N4-V preflight passed at 530130b (14 commits ahead of origin/main, state unchanged, eval identical to N3-G); N4-T removed the 600-token size warning from `tools/validate.py` (constant TOKEN_WARN gone; the 700 error and the 120 minimum stay), added two tests, updated `dev/card-spec.md` lines 59 and 83 and one docstring line of `tools/lanecheck`; validate went from 185 warnings to 2; N4-K corrected row KD-4 in the blocks E4-KDBG, E4-KDET and E4-KDRP of `dev/e4a-fact-survey.md` (lines 128, 168, 206).
- Not done: N3-1 (retag of the 14 E4 cards), because the D4 cache has no new .man files; N4-G (a separate final check) was dropped, the taskcommit apply runs the checks.

## Decisions
- Answered by the human on 2026-12-05: plan N4 approved (option A, with N4-K); helpers only; the medium tier runs on google-vertex/claude-opus-5-5@default; the human approved the tools/ edit of N4-T. Recorded in entry 39.
- Still open: D2; the D4 cache or tool list (N3-1); lab runs with `dev/lab-sheet.md`; the T068 spot-check with `dev/spot-check-T068.md`; the push of the batch; release tag; Level C eval; the stock-kernel settings KD-15.
- Out of scope: the postponed cards survey and the other planned skills.

## In flight
- None. The batch commits follow this note.

## Traps
- `tools/room` keeps its 560, 600, 700 values; it has its own constant and does not read the validator warning (N4-T).
- Row KD-4 now names the header `WARNING: inconsistent lock state`, followed by the line `inconsistent {%s} -> {%s} usage.`; the trap of entry 38 (h) is closed.
- Rule slip: N4-K wrote two scratch files directly in /tmp/opencode and deleted them.

## Next
Next run: N5-0 - tier L - the human has pushed the batches, filled the D4 cache or approved the exact tool list, and chosen the next plan (retag of the 14 E4 cards if the cache is filled).

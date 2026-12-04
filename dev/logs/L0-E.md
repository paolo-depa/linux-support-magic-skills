# L0-E: shorten the Status section of dev/backlog/EXECUTION.md

## Files changed
- `dev/backlog/EXECUTION.md` (Status section only)
- `dev/logs/L0-E.md` (this log)

## Edits
1. Heading `## Status (2026-12-02)` changed to `## Status (2026-12-04)`.
   Check: `git diff -U1` shows only this heading line changed in that hunk.
2. Added the line `State: run tools/state for the deck counts; the history is in git log and dev/decisions.md.` directly under the heading.
   Check: `sed -n '1,12p' dev/backlog/EXECUTION.md` shows the heading, then the State line, then the untouched `Done:` line.
3. Deleted the 13 dated lines that all had evidence elsewhere (old line numbers 9 to 21). Kept unchanged the `Done:` line (7), the `G3 approved 2026-12-01` line (8), the `Next in the critical path` line (22) and the `Logs carry the per-task verdict` line (23).

| Old line | Deleted report | Evidence |
| - | - | - |
| 9 | E15 and E3 written, reviewed and committed; workflow v2 T190 to T196 | decisions entry 2 (E15 and E3 eval stop) and entry 3 (E3 fetch list); `dev/logs/E3-0.md`, `dev/logs/T193.md` |
| 10 | E10 written, reviewed and committed | decisions entries 18 to 21 (E10); `dev/logs/E10-S0.md`, `dev/logs/E10-Z.md` |
| 11 | workflow v3 tooling (T197 to T202); E11 planned | decisions entry 22 (`Workflow v3 tooling step before E11`); `dev/logs/T197.md` to `dev/logs/T202.md` |
| 12 | E11 written, reviewed and committed | decisions entries 23, 24, 25 (E11); `dev/logs/E11-S0.md`, `dev/logs/E11-Z.md` |
| 13 | epic E12 approved, run E12 start | decisions entry 25 (next epic is E12); `dev/logs/E12-0.md`, `dev/logs/E12-S0.md` |
| 14 | E12 written, reviewed and committed | decisions entry 26 (E12 completion); `dev/logs/E12-Z.md`, `dev/logs/T074.md` |
| 15 | E12b NFS and cluster second wave | decisions entries 27 and 28 (E12 second survey and second wave); `dev/logs/T132b.md`, `dev/logs/T076-e12b.md` |
| 16 | workflow v4 tooling run (WF4) planned and approved | decisions entry 29 (WF4 completed); `dev/logs/WF4-0.md`, `dev/logs/WF4-D.md` |
| 17 | workflow v4 tooling built and reviewed | decisions entry 29; `dev/logs/WF4-E.md`, `dev/logs/WF4-RV.md` |
| 18 | epic E13 planned and approved, run E13 start | decisions entry 30 (E13 survey gate); `dev/logs/E13-0.md`, `dev/logs/E13-S0.md` |
| 19 | E13 written, reviewed and committed | decisions entry 31 (E13 completion); `dev/logs/E13-Z.md`, `dev/logs/T076-e13.md` |
| 20 | E13 follow-up (NVMe and BMC widening) | decisions entry 32 (E13 follow-up); `dev/logs/T075c.md`, `dev/logs/E13-D2.md` |
| 21 | workflow v5 documents run (WF5) planned and approved | decisions entry 33 (`plan WF5-A approved`); `dev/logs/WF5-0.md`, `dev/logs/WF5-R.md` |

No dated line had to be kept for lack of evidence.

## Checks
- `git diff -U1` touches only the Status section; the Runs table, Totals, Human steps, Critical path, Lane rules and later sections are unchanged.
- `grep -c '^## ' dev/backlog/EXECUTION.md` prints 7 before and after (H2 count unchanged).
- `tools/validate.py` reported `196 cards, 19 skills: 0 errors, 171 warnings`.

## Other lanes in the tree
- `dev/logs/L0-V.md` was untracked before this task started; `tools/room` appeared untracked while the task ran. Neither is mine; both are left in place.

Result: 13 dated Status lines removed with evidence, heading dated 2026-12-04, State pointer added, 0 validator errors.
STATUS: DONE
cost: in=34000 out=2600 (estimate)

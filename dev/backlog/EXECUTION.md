# Execution plan

Goal: fewest context loads and widest same-tier parallelism. A **run** is one session on one tier. Inside a run, **lanes** are parallel subagents on that same tier. A **wave** is a set of lanes that start together; the next wave waits for the previous one. Runs of different tiers may overlap in time only as separate sessions. Points per run come from `INDEX.md`.

## Status (2026-11-30)

Done: L1 (T002, T003), H1 (T004, T007, T008, T009, T017, T024, T025, T150, T151, T164), M1 (T011, T012, T013, T016, T018, T019), M1b (T152, T163, T165), L2 (T005, T014), M2 (T020-T023, 13 cards), M3 (T095, T090). G1, G2 and G7 approved; T171 postponed.
Next in the critical path: H2 (T060 review, then T079 pilot gate). Note for T060: the E2 cards were written at the high tier, so T060 cannot be a fair review by the same session; run it in a fresh session or use the human spot-check, and say so in the T079 report.
Logs carry the per-task verdict; this section is a pointer, not the record.

## Runs

| Run | Tier | Pts | Lanes and waves | Starts when | Gate after |
| - | - | - | - | - | - |
| L1 | L | 3 | T002 then T003 | G1 | |
| H1 | H | 27 | lanes: T004, T017, T024, T025; added later: T007, T008, T009, T150, T164, T151 (T007 to T009 ran before the pilot cards; T150 and T164 are the log-inspection design; T151 is ADR 0007) | L1 done | G2 and G7 approved 2026-11-30 |
| M1 | M | 17 | wave a: T011, T012, T019; wave b: T013, T016, T018 | L1 done | |
| M1b | M | 10 | lanes: T163 (check-kmsg), T165 (eval for log lines); T152 (topic `system-log`) after G7 | M1 done, T164 done; T152 needs G7 | |
| L2 | L | 2 | T005 then T014 | G2 and M1 done | |
| M2 | M | 11 | wave a: T020, T021, T022; wave b: T023 | M1 done | |
| M3 | M | 5 | T095 then T090 | M2 and H1 done | |
| H2 | H | 7 | T060 then T079 | M3, M1, H1 done | G3 pilot go or no-go |
| H3 | H | 36 | wave a: T153, T156, T161, T162, T032, T034, T040, T043, T124; wave b: T035 | G3, G7, M1b done; wave b after M4 wave a | |
| M4 | M | 49 | wave a: T154, T155, T157, T158, T159, T160, T030, T031, T033, T037, T041, T042, T044, T051, T052, T054; wave b: T036, T166 | G3, G7, M1b done | |
| L3 | L | 3 | lanes: T050, T053 | G3 | |
| H4 | H | 17 | lanes: T169, T061, T062, T063 (each starts with a `tools/check-man` run; T169 also uses the `tools/check-kmsg` report) | H3, M4, L3 done | |
| M5 | M | 3 | T064 (E2-E5 questions) | H4 done | |
| H5 | H | 7 | lanes: T065 (baseline run, misses, fix list), T167 (log-inspection evaluation at three levels) | M5 done, T166 done | G4 core checkpoint, including the log-eval report |
| M6 | M | 48 | wave a: T101, T103, T106, T120, T121, T122, T123, T130, T131, T132, T133, T140, T142; wave b: T102, T104, T105 | G4; wave b also needs T100 | |
| H6 | H | 16 | lanes: T072, T073, T074, T075 | M6 done | |
| M7 | M | 3 | T066 pass 1 (cards rejected in H4 and H6) | H4, H5, H6 done | |
| H7 | H | 2 | T078 (skill map) | M7 done | G5 approve skill map |
| M8 | M | 44 | lanes: T168, T091-T094, T096, T097, T107-T111, T125-T129, T134-T137, T141 | G5 | |
| H8 | H | 9 | lanes: T170, T069, T076 | M8 done | |
| M9 | M | 3 | T077 (E10-E13 questions, routing scenarios for all skills) | M8 done | |
| H9 | H | 4 | lanes: T071, T070 | M9 and H8 done | |
| M10 | M | 0 | T066 pass 2 (fixes from H8 and H9) | H8, H9 done | |
| L4 | L | 1 | T067 (re-run validate, man-check, export, eval; report) | M10 done | G6 human spot-check (T068) and push (T080) |
| L5 | L | 2 | T081 then T082 | G6 | |

Totals: 129 tasks; L 11, M 193, H 136, human 6 (checked by script against `INDEX.md`: every task in exactly one run of its own tier).

Human steps: G1 approve `dev/skill-set.md`; G2 approve the rewritten `AGENTS.md`, ADR 0005 and ADR 0006; G7 approve ADR 0007 and the log-inspection targets (approved 2026-11-30); T171 optional list of your frequent log lines; T100 notebook fact sheets (any time before M6 wave b); G3, G4, G5 approvals; G6 spot-check, push, deletions.

## Critical path

G1 > L1 > M1 > M1b > M2 > M3 > H2 > G3 > H3/M4 > H4 > M5 > H5 > G4 > M6 > H6 > M7 > H7 > G5 > M8 > H8/M9 > H9 > M10 > L4 > G6. Overlap that saves wall time: H1 beside M1; M2 beside H1; M4, H3 and L3 together; H8 beside M9.

## Lane rules

1. A lane owns the files named in its task; no two lanes in a run write the same file. Cards go to `deck/cards/<topic>/<id>.md`, the index to `deck/index.jsonl`.
2. No lane commits. The run's closing step (one L-tier session or the run owner) runs `tools/validate`, `tools/export` and commits once per task with the task id.
3. Cap parallelism at 5 lanes per batch if the provider rate-limits; M4, M6 and M8 simply run in batches.
4. Every lane starts from `tools/task <id>` output (available after T019). Before that, the prompt is the task row, `PROTOCOL.md` and `card-spec.md`.
5. Every lane ends with one STATUS line and a cost line in `dev/logs/<id>.md`.

## Rescue without extra runs

Lanes that end `BLOCKED_TOO_COMPLEX` in an L or M run are collected by the run owner and added as lanes to the next H run in the table (H1, H2, H3, H4, H5, H6, H7, H8, H9), not run alone. If a task has already used both attempts at a tier, it moves up directly. Cards rejected in review are re-queued to M7 or M10.

## Start prompt for any lane

"You are a <tier> worker. Read `AGENTS.md`, `dev/backlog/PROTOCOL.md`, `dev/card-spec.md` and the output of `tools/task <ID>`. Do only that task. Finish with exactly one STATUS line and a cost line in `dev/logs/<ID>.md`. If any trigger in PROTOCOL applies, write BLOCKED_TOO_COMPLEX instead of guessing."

## Handoff line

Every run and every status message from the run owner ends with: `Next run: <id> - tier <L|M|H> - <what must be true first>`. The human uses it to switch the session to the matching model before launching the next run.

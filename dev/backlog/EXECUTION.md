# Execution plan

Goal: fewest context loads and widest same-tier parallelism. A **run** is one session on one tier. Inside a run, **lanes** are parallel subagents on that same tier. A **wave** is a set of lanes that start together; the next wave waits for the previous one. Runs of different tiers may overlap in time only as separate sessions. Points per run come from `INDEX.md`.

## Runs

| Run | Tier | Pts | Lanes and waves | Starts when | Gate after |
| - | - | - | - | - | - |
| L1 | L | 3 | T002 then T003 | G1 | |
| H1 | H | 14 | lanes: T004, T017, T024, T025 (plus T007, T008 done before M1) | L1 done | G2 (approve T004) |
| M1 | M | 17 | wave a: T011, T012, T019; wave b: T013, T016, T018 | L1 done | |
| L2 | L | 2 | T005 then T014 | G2 and M1 done | |
| M2 | M | 11 | wave a: T020, T021, T022; wave b: T023 | M1 done | |
| M3 | M | 5 | T095 then T090 | M2 and H1 done | |
| H2 | H | 7 | T060 then T079 | M3, M1, H1 done | G3 pilot go or no-go |
| H3 | H | 22 | wave a: T032, T034, T040, T043, T124; wave b: T035 | G3; wave b after M4 wave a | |
| M4 | M | 28 | wave a: T030, T031, T033, T037, T041, T042, T044, T051, T052, T054; wave b: T036 | G3 | |
| L3 | L | 3 | lanes: T050, T053 | G3 | |
| H4 | H | 12 | lanes: T061, T062, T063 (each starts with a `tools/check-man` run) | H3, M4, L3 done | |
| M5 | M | 3 | T064 (E2-E5 questions) | H4 done | |
| H5 | H | 3 | T065 (baseline run, misses, fix list) | M5 done | G4 core checkpoint |
| M6 | M | 48 | wave a: T101, T103, T106, T120, T121, T122, T123, T130, T131, T132, T133, T140, T142; wave b: T102, T104, T105 | G4; wave b also needs T100 | |
| H6 | H | 16 | lanes: T072, T073, T074, T075 | M6 done | |
| M7 | M | 3 | T066 pass 1 (cards rejected in H4 and H6) | H4, H5, H6 done | |
| H7 | H | 2 | T078 (skill map) | M7 done | G5 approve skill map |
| M8 | M | 42 | lanes: T091-T094, T096, T097, T107-T111, T125-T129, T134-T137, T141 | G5 | |
| H8 | H | 7 | lanes: T069, T076 | M8 done | |
| M9 | M | 3 | T077 (E10-E13 questions, routing scenarios for all skills) | M8 done | |
| H9 | H | 4 | lanes: T071, T070 | M9 and H8 done | |
| M10 | M | 0 | T066 pass 2 (fixes from H8 and H9) | H8, H9 done | |
| L4 | L | 1 | T067 (re-run validate, man-check, export, eval; report) | M10 done | G6 human spot-check (T068) and push (T080) |
| L5 | L | 2 | T081 then T082 | G6 | |

Totals check: L 11, M 160, H 98 (incl. 11 already done in T001, T006, T010, T015), human 4.

Human steps: G1 approve `dev/skill-set.md`; G2 approve the rewritten `AGENTS.md`; T100 notebook fact sheets (any time before M6 wave b); G3, G4, G5 approvals; G6 spot-check, push, deletions.

## Critical path

G1 > L1 > M1 > M2 > M3 > H2 > G3 > H3/M4 > H4 > M5 > H5 > G4 > M6 > H6 > M7 > H7 > G5 > M8 > H8/M9 > H9 > M10 > L4 > G6. Overlap that saves wall time: H1 beside M1; M2 beside H1; M4, H3 and L3 together; H8 beside M9.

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

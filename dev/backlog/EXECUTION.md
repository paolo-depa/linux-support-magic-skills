# Execution plan

Goal: fewest context loads and widest same-tier parallelism. A **run** is one session on one tier. Inside a run, **lanes** are parallel subagents on that same tier. A **wave** is a set of lanes that start together; the next wave waits for the previous one. Runs of different tiers may overlap in time only as separate sessions. Points per run come from `INDEX.md`.

## Status (2026-12-02)

Done: L1 (T002, T003), H1 (T004, T007, T008, T009, T017, T024, T025, T150, T151, T164), M1 (T011, T012, T013, T016, T018, T019), M1b (T152, T163, T165), L2 (T005, T014), M2 (T020-T023, 13 cards), M3 (T095, T090), H2 (T060, T079). G1, G2, G3 and G7 approved; T171 postponed.
G3 approved 2026-12-01 with these decisions: (a) full review of every weaker-tier card until the E15 eval stop; (b) the skill skeleton is generated and the workflow written by hand; (c) E15 first. The review rule in `PROTOCOL.md` carries them.
2026-12-02: E15 and E3 written, reviewed and committed; the workflow v2 tasks T190 to T196 are in progress.
2026-12-02: E10 written, reviewed and committed: 29 cards (topic performance 21, topic live-system 8; the fio card and the sysfs card are postponed with T100) and five skills (T107 to T111); the two-pass trial T193 ran on lanes B1 and B2; the deck holds 134 cards, 224 questions and 8 skills; nothing is pushed.
2026-12-02: workflow v3 tooling (T197 to T202) done; epic E11 (T120 to T124, review T073, skills T125 to T129, review T076 E11 part) planned and approved by the human; run E11 starts with the state check E11-V and the fact survey E11-S0; nothing is pushed.
2026-12-02: E11 written, reviewed and committed: 19 cards (T120 4, T121 4, T122 5, T123 4, T124 2; the case-summary card, the systemd-resolved card and the SSSD content are postponed) and five skills (T125 to T129); every card and every skill came back fixed from H review; the deck holds 153 cards, 262 questions and 13 skills; nothing is pushed.
2026-12-03: epic E12 (network, storage, NFS and cluster) approved; run E12 starts with preflight E12-V, registration E12-0 and the fact survey E12-S0; writers start only after the survey gate; nothing is pushed.
2026-12-03: E12 was written, reviewed and committed with 15 cards (T130 6, T131 6, T132 3; T133 0), 8 postponed (3 NFS and 5 HA, waiting for the approved fetch) and three skills (T134 to T136; T137 blocked for lack of cards, T141 belongs to E13); the deck holds 168 cards, 292 questions and 16 skills; every card came back fixed or approved from the pass-2 review; nothing is pushed.
2026-12-03: the approved NFS and cluster sources were fetched and the eight postponed cards were surveyed again (`dev/e12b-fact-survey.md`) and written as ten cards (T132b 3, T133 7; topic `ha-cluster` added by ADR 0012); every card came back fixed or approved from the pass-2 review (9 fixed, 1 approved); two skills (T137 `ha-cluster-analysis` new, `nfs-analysis` reworked to eight cards); the deck holds 178 cards, 12 topics, 312 questions and 17 skills; T141 belongs to E13.
2026-12-03: the workflow v4 tooling run (WF4) was planned and approved by the human: a design page, six tool lanes (`lanecheck`, `ledger` with `snapshot`, `fetch-sources`, `mkprompt`, fixes to `mkmanifest` and `check-man`, `hedgelint`), a documents lane, two fresh H review lanes, a commit batch and a final check; no card, skill, topic, ADR or review policy changes; nothing is pushed.
2026-12-03: the workflow v4 tooling was built and reviewed: six new tools (`lanecheck`, `ledger`, `snapshot`, `fetch-sources`, `mkprompt`, `hedgelint`), `mkmanifest` with an `allow-protected` key and `check-man` with its report folder moved out of the repository, a design page, updated templates and an orchestrator checklist; eight review groups all came back fixed; the review policy and the cards are unchanged; nothing is pushed.
2026-12-04: epic E13 (GPU, HPC fabric, BMC and storage telemetry: T140, T142, review T075, skills T141 and T096) was planned and approved by the human; run E13 starts with the state check E13-V (done: clean tree, 0 commits ahead, 178 cards, 312 questions, 17 skills, recall 0.98, 18 test files pass; `tools/skeleton` counts 16 skills because `skills/kernel-crash-analysis/references.txt` has no `#!` header) and the fact surveys E13-S0 and E13-S1; writers start only after the survey gate; nothing is pushed.
2026-12-04: E13 was written, reviewed and committed: 16 new cards and one trimmed card (T140 and T140b 8, T142 and T142b 8 new plus the trim; topic `hardware` added by ADR 0013, the Xid card in `kernel-log`), every card came back fixed from the pass-2 reviews (runners found 0 disagreements), two skills (T141 `gpu-hpc-fabric` over 10 cards, T096 `hardware-memory-evidence` over 15 cards) both fixed in T076-e13; the deck holds 194 cards, 13 topics, 345 questions and 19 skills; nothing is pushed.
2026-12-04: E13 follow-up: two text sources were fetched and the NVMe and BMC cards were widened with two companion cards (route S1), all four fixed in the pass-2 review T075c; the deck holds 196 cards, 13 topics, 349 questions and 19 skills; nothing is pushed.
2026-12-04: the workflow v5 documents run (WF5) was planned and approved by the human: the runner limited to claims with a runnable command (decision D1, option b), a source-inventory step before surveys, a review core file, a retry rule for L editors and a phase handoff note; documents only, no tool, card or skill change; nothing is pushed.
Next in the critical path: the workflow v2 runs W-v2a and W-v2b, then the two-pass review trial T193 on the next writing epic, with H-S then M-S beside them.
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
| L-P0 | L | 2 | lanes: T174, T175 | G3 approved 2026-12-01 | |
| M-P0 | M | 4 | lanes: T176, T178 | G3 approved 2026-12-01 | |
| H-P0 | H | 2 | T177 | G3 approved 2026-12-01, T163 done | |
| H3-E15 | H | 14 | lanes: T153, T156, T161, T162 | G3, G7, M1b and T177 done | |
| M4-E15 | M | 21 | batch 1: T154, T155, T157, T158, T159; batch 2: T160, T166 | G3, G7, M1b and T177 done | |
| H-S | H | 2 | T172 (skill skeleton design) | G3 approved 2026-12-01 | |
| M-S | M | 3 | T173 (skill skeleton tool) | H-S done; may run beside H3-E15 | |
| H3 | H | 22 | wave a: T032, T034, T040, T043, T124; wave b: T035 | G3, G7, M1b done; wave b after M4 wave a | |
| M4 | M | 28 | wave a: T030, T031, T033, T037, T041, T042, T044, T051, T052, T054; wave b: T036 | G3, G7, M1b done | |
| L3 | L | 3 | lanes: T050, T053 | G3 | |
| H4-E15 | H | 5 | T169 (fresh-session lanes by topic group; uses the `tools/check-kmsg` report, needs T176 and T177) | H3-E15, M4-E15, T176 and T177 done | |
| H4 | H | 12 | lanes: T061, T062, T063 (each starts with a `tools/check-man` run) | H3, M4, L3 done | |
| M5 | M | 3 | T064 (E2-E5 questions) | H4 done | |
| H5-E15 | H | 4 | T167 (log-inspection evaluation at three levels), after T169 | H4-E15 done, T165 and T166 done | E15 eval stop: human decides E3 |
| H5 | H | 3 | lanes: T065 (baseline run, misses, fix list) | M5 done, T166 done | G4 core checkpoint, including the log-eval report |
| M6 | M | 48 | wave a: T101, T103, T106, T120, T121, T122, T123, T130, T131, T132, T133, T140, T142; wave b: T102, T104, T105 | G4 (E10 runs in INDEX order without waiting for G4, decided 2026-12-02); wave b does not wait for T100 (postponed) | |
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
| W-v2a | H + M | 10 | T190, T191 (H) and T194, T196 (M), in parallel as separate sessions per tier | G3; T165 done for T196 | |
| W-v2b | M | 5 | lanes: T192, T195 | T191 done | |
| H-2P | H | 3 | T193 two-pass review trial: an M-tier runner executes every command of a claims table on the fixture kit and logs the output, an H-tier reviewer judges only the disagreements | T192 and T194 done, and the next writing epic chosen | cost comparison with the single-pass reviews logged |
| W-v3 | H + M | 14 | T197 (H); then T198, T199, T200, T201 (M, four lanes in parallel); then T202 (H, two review lanes) | E10 done; human approval 2026-12-02 | commit batch with allow-protected for tools/ |
| E11 | H + M | 25 | survey E11-S0 (H); writers: four M lanes (T120 to T123) and one H lane (T124); H review lanes (T073, at most two at once); questions; skills T125 to T129 (M) then the H review (T076, E11 part) | W-v3 done; human approval 2026-12-02 | commit batches, no push |
| E12 | H + M | 24 | preflight E12-V (L); registration E12-0 (L); survey E12-S0 (H); writers T130-T133 (M lanes, split at the survey gate); pass-2 review T074 (H, at most two lanes); questions E12-Q (M); skills T134-T137 (M) and their review (H); cleanup check | W-v3 and E11 done; human approval 2026-12-03 | commit batches, no push |
| WF4 | H + M | 30 | WF4-V (L), WF4-0 (L), WF4-D (H), WF4-1 to WF4-7 (M), WF4-R1 and WF4-R2 (H, at most two lanes), WF4-C (M), WF4-Z (L) | E12 done; human approval 2026-12-03 | commit batch with allow-protected for tools/, no push |
| E13 | H + M | 13 | state check E13-V (L); registration E13-0 (L); surveys E13-S0 and E13-S1 (H, two lanes); writers T140 and T142 (M lanes, H for hard cards, split at the survey gate); review T075 (M runner, then H pass-2 reviewer, at most two H lanes); questions; skills T141 and T096 (M) and their review (H); final check | E12 and WF4 done; human approval 2026-12-04 | commit batches, no push |
| WF5 | H + M + L | - | WF5-V (L), WF5-0 (L), WF5-1 (L), WF5-2 (L), WF5-3 (M), WF5-4 (L), WF5-5 (L), WF5-R (H), WF5-K (orchestrator), WF5-Z (L) | E13 done and pushed; human approval 2026-12-04 | commit batch, no push |

Totals: 149 tasks; L 13, M 220, H 152, human 6, recounted from the `INDEX.md` rows by script. Every task of a tier sits in exactly one run of that tier, except T066 (pass 1 in M7, pass 2 in M10 by design), W-v2a (a planned parallel group that holds H and M lanes which run as separate sessions per tier), and the tasks no run row names: T001, T006, T010, T015, and the human tasks T100, T068, T080 and T171, which the Human steps line and the L4 gate carry.

Human steps: G1 approve `dev/skill-set.md`; G2 approve the rewritten `AGENTS.md`, ADR 0005 and ADR 0006; G7 approve ADR 0007 and the log-inspection targets (approved 2026-11-30); T171 optional list of your frequent log lines; T100 notebook fact sheets (any time before M6 wave b); G3 (approved 2026-12-01), G4, G5 approvals; the E15 eval stop after T167, where you decide on E3; G6 spot-check, push, deletions.

## Critical path

G1 > L1 > M1 > M1b > M2 > M3 > H2 > G3 > L-P0, M-P0 and H-P0 > H3-E15 and M4-E15 > H4-E15 > H5-E15 > E15 eval stop > H3/M4 > L3 > H4 > M5 > H5 > G4 > M6 > H6 > M7 > H7 > G5 > M8 > H8/M9 > H9 > M10 > L4 > G6, with E15 and E3 recorded complete on 2026-12-02. The workflow v2 runs W-v2a and W-v2b and the H-2P trial (T193) run beside the next writing epic. Overlap that saves wall time: H1 beside M1; M2 beside H1; H-S then M-S beside H3-E15 and M4-E15; W-v2a and W-v2b beside the next writing epic; H3, M4 and L3 together; H4-E15 beside H4; H8 beside M9.

## Lane rules

1. A lane owns the files named in its task; no two lanes in a run write the same file. Cards go to `deck/cards/<topic>/<id>.md`, the index to `deck/index.jsonl`.
2. No lane commits. The run's closing step (one L-tier session or the run owner) builds the manifest with `tools/mkmanifest`, runs `tools/taskcommit` as a dry run and then with `--apply`; one commit per task, starting with the task id.
3. Cap parallelism at 5 lanes per batch if the provider rate-limits; M4, M6 and M8 simply run in batches.
4. Every lane starts from `tools/task <id>` output (available after T019). Before that, the prompt is the task row, `PROTOCOL.md` and `card-spec.md`.
5. Every lane ends with one STATUS line and a cost line in `dev/logs/<id>.md`.
6. Prompts are built with `tools/mkprompt`; no prompt is typed by hand, and none pastes the worker brief or a template.
7. After each lane the orchestrator or a check lane runs `tools/lanecheck` (size limit, log lines, claimcheck, stray report files; `--related-only` for link-only lanes). A lane with a FAIL line is not merged.
8. Cost tables come from `tools/ledger`, snapshots from `tools/snapshot`; no table or checksum is typed by hand.
9. Only a human or a network-enabled orchestrator runs `tools/fetch-sources`, and only with `--fetch` for rows marked `yes` in `dev/fetch/<name>.txt`; a new source needs a new approved row first. No worker runs it.
10. Source inventory before any survey: for a new writing epic, one survey-role lane first lists, per planned card, the tools and pages that exist locally (host tools and man pages, caches) and what a fetch would settle, with a draft fetch manifest `dev/fetch/<name>.txt` (every row marked `no`, which the survey calls NOT APPROVED; a `-` URL and destination unless a local file names the address). The human approves one fetch round (rows changed to `yes`), a human or network-enabled orchestrator runs `tools/fetch-sources` (rule 9), and only then does the card survey start. A source that `tools/fetch-sources` cannot store (a PDF or any binary file) is listed as not storable, and the human decides whether to supply a text copy.
11. Provider errors: an L-tier editor or check worker that stops on a rate limit or a connection error before it wrote or changed anything (the orchestrator checks `git status` and the lane log first) is retried once in a fresh session with the same prompt before the orchestrator asks the human. Any other tier, and any worker that already changed files, is resumed once in the same session and then the orchestrator asks the human (after a rate limit the lane may be split into smaller lanes).
12. Phase handoff: at every gate the orchestrator writes a one-page note from `dev/backlog/handoff.md` (decisions answered, open decisions, `HEAD` and push state, lanes in flight, the next run line) and commits it with the batch, so a new session or a later phase starts from the note and not from the whole conversation.

## Rescue without extra runs

Lanes that end `BLOCKED_TOO_COMPLEX` in an L or M run are collected by the run owner and added as lanes to the next H run in the table (H1, H2, H3, H4, H5, H6, H7, H8, H9), not run alone. If a task has already used both attempts at a tier, it moves up directly. Cards rejected in review are re-queued to M7 or M10.

## Start prompt for any lane

"You are a <tier> worker. Read `dev/worker-brief.md`, the matching template under `dev/backlog/templates/`, and the output of `tools/task <ID>`. Do only that task. Finish with exactly one STATUS line and a cost line in `dev/logs/<ID>.md`. If any trigger in `PROTOCOL.md` applies, write BLOCKED_TOO_COMPLEX instead of guessing."

Prompts are built with `tools/mkprompt`; the text above is the fallback if the tool is missing.

## Handoff line

Every run and every status message from the run owner ends with: `Next run: <id> - tier <L|M|H> - <what must be true first>`. The human uses it to switch the session to the matching model before launching the next run.

# L0 Phase 0 handoff

## State
- Epic L0, Phase 0 of the long-term plan; HEAD `0a9953d`; 14 commits ahead of origin/main; nothing pushed.
- Counts: 196 cards, 13 topics, 349 questions, 19 skills, 22 test files; recall 0.98.
- After `ea4ff6b` (FU-D5) came 13 commits: L0-V, L0-RA, L0-R1, L0-A, L0-C, L0-D, L0-H, L0-I, L0-E, L0-F, L0-B, L0-N, L0-O.
- Built: tools/state (L0-C), tools/room (L0-D), an ast one-copy guard in tools/test_lib.py (L0-H), tools/task importing _lib with tools/test_task.py (L0-I), dev/digest.md (L0-A, reviewed in L0-RA), the shortened Status section of EXECUTION.md (L0-E), the Open now list and dev/decisions-archive.md (L0-F).

## Decisions
- Answered this session: scope was items 4, 6 and 7B, then reduced to Phase 0. Commit authority: the orchestrator runs tools/taskcommit --apply when the dry run exits 0, the paths match, the verdict is approved or fixed and the log claims check out; allow-protected only for the tools paths a plan names. On a quota stop retry without limit and never scale up. No push, the run ends with a report and this note.
- Still open for the human: L0-P, relabel artifacts to live on the 37 high-confidence rows of dev/topic-recheck.md (artifacts only, no moves); L0-Y, whether the orchestrator checklist should say to read dev/digest.md and tools/state first (AGENTS.md is untouched); the proposals of dev/logs/L0-N.md (retire 7 fact surveys, 546800 bytes; trim 5 pages, 12323 bytes; e13e later).

## In flight
- None.

## Traps
- Stale: entries 2 and 12 of dev/decisions.md, the line Next in the critical path in EXECUTION.md, counts in dev/topic-recheck.md, dev/skill-map.md and dev/research-audit.md, dev/skeleton.md section 6, the missing exit-code list in the tools/task docstring. The digest is at 2498 of 2500 tokens.
- The orchestrator session had no shell, so prompts, manifests and commits ran through helper workers; four orchestrator spec slips were caught by workers (a guard too broad, a four-space grep that missed entries 2 to 8, a tokens guard that collided with tools/check-man, a six-word overlap where the tool uses five).
- Lanes that read tools/ or decisions.md must not run while another lane edits them. Test files are now 22; tools/hedgelint has --calibrate.
- Findings: the fence toggles stay (L0-B: no file differs); the hedgelint calibration shows 39 of 55 flagged sentences in no audit row, 70.9 percent, against 76.4 percent before (L0-O). Not built on purpose: the shared test harness, a larger lane-brief budget, batched fetch rows (the largest lane brief is 7337 of 8000 tokens), the fence changes.

## Next
Next run: P1-S0 - tier H - the human has decided L0-P, L0-Y and the L0-N proposals and has approved the Phase 1 plan

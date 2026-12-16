# N23 phase handoff

## State
- N23 (entry 6: implement ADR 0015, the per-subject-tool verified) complete - the FIVE-ITEM SEQUENCE IS NOW DONE. HEAD before the batch 47a9cef (the N22 tip; 59 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 399, skills 20, test-files 24 (unchanged - no card changed).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1145 tests OK (1123 baseline + 20 from N23-M + 2 from N23-FX).
- ADR 0015 adopted (2026-12-16) and implemented: the per-subject-tool reading of the card-level `verified` field via the optional `tool:` key. One shared function in tools/_lib.py (`leading_binary()` and `subject_verified()`) is called by validate.py, check-man and lab so they cannot diverge (ADR decision 7). The five validator checks of decision 6 are enforced with the ADR's exact messages. 0 cards changed (the field is optional; no card declares `tool` yet).
- Review (N23-H, verdict fixed): 2 test-gap defects (the lab:5478 reader test, the 5 missing code keywords); the implementation confirmed correct (all 24 ADR leading-binary examples pass, all 5 checks fire with exact messages, one implementation, spec matches code, 1143 OK, 0/2, 0.95, build/export no-op, digest 2998, no gameability bypass). Both test gaps fixed in N23-FX (1145 OK).
- Not done / open for the human: the first batch of `tool:` additions to actual cards (a separate gated task, ADR open detail 6: who picks, and whether a down-move is done before any up-move); the push.

## Decisions
- Answered at this gate (2026-12-16): the human's adoption of ADR 0015 (as recommended: optional `tool:`, key `tool`, no-row -> unverified, scalar).
- Still open: the six orphaned results (delete or keep - status quo is keep); the level C model name (C1: runner and grader); entry 47 (a) the found-words reading and (b) the No 18 handling; the flaky unit suite (diagnose or record); the `tool:` first batch (gated, ADR open detail 6); the push.

## In flight
- None. All N23 lanes are merged in the batch commits (N23-0, N23-ADPT, N23-M, N23-D, N23-H, N23-FX, N23-Z).

## Traps
- The `tool:` field is OPTIONAL. A card that omits it keeps today's lowest-over-all rule. The first batch of `tool:` additions is a gated task (a reviewer judges each card has one subject).
- The `verified` recompute is ONE shared function in tools/_lib.py (`leading_binary` + `subject_verified`), called by validate, check-man and lab. Do not add a divergent local recompute anywhere.
- dev/adr/ and tools/ are PROTECTED paths in taskcommit. The N23-ADPT entry carries `allow-protected` for the 2 ADRs; the N23-M entry carries `allow-protected` for the 7 tools/ files (human-approved - the batch is the implementation of the adopted ADR).
- The digest is at its 3,000-token cap; the N23-D edit brought it to 2998 (measured with `_lib.tokens`, chars/3.5). Any future digest edit must stay within the cap.
- A card with `tool` and no command rows gets two validator errors (check 2 "tool must be absent" and check 5 "verified must be unverified") - a literal reading of the adopted ADR, a degenerate invalid case (recorded, not fixed).
- The code keywords (`from import for while if print do done then`) are pinned by test (ADR open detail 5); a test must pin each word if the set is extended.
- verify --all stays exit 1 with the six orphan PROBLEM lines (accepted baseline pending the human's delete-or-keep decision).
- Carried over: the /tmp-copy trap; the oops headline file is arch/x86/mm/fault.c; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (no card changed in this batch); the conntrack card sits exactly at the 700-token ceiling; every changed file is listed in exactly one manifest entry; a pre must not leave a backgrounded child holding the captured pipes; the deck index embeds card text and regenerates on card changes (none here - build/export were a no-op).
- The unit suite was flaky in N22-0 (non-deterministic) but was green at every N23 check (1145 OK at the close).

## Next
- The FIVE-ITEM SEQUENCE IS COMPLETE. The consolidated report across all five items follows (orchestrator), then the job ends.
- Remaining open items are the human's: the `tool:` first batch (gated), the push, the six orphans, level C C1 (the model name), entry 47, and the flaky suite.

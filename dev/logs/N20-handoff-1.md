# N20 phase handoff

## State
- N20 (level A: A1 remainder, A4 fixtures mode, re-judgement) complete - the level A story is done. HEAD before the batch aa2f08b (the N19 tip; 42 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 399, skills 20, test-files 24 (questions up from 379: the 20 N20-Q multi-expect additions).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1123 tests OK (1117 plus the 6 N20-F fixtures-mode tests).
- A4 (tools/eval.py --fixtures): scores the 21 fixtures' log.txt against their cards at k=3 through the questions' own ranking path and normaliser; the 5 noise fixtures in a separate report-only sub-block; the plain run is byte-identical (a test pins its ending); 6 new tests; --logs-dir override; exit-2 refusals.
- A1 remainder: 27 of 27 T167-proposed questions present by card (0 missing); 26 of 29 expected ids when the proposed wordings run verbatim (3 of the 4 Dec 1 misses remain: journalctl filter flags, clock-jump pasted lines, segfault library offset); all 21 fixtures' card sets covered by a joint question (20 new + 1 extended; 22 multi-expect questions including the pre-existing line 337); 399 questions.
- Level A re-judgement (dev/log-eval-levela-rejudgement-1.md, N20-R): prose 0.99 (308 questions), log 0.90 (91), overall 0.95 (429 expected-id slots); the --fail-under 0.8 gate passes; both classes meet the 0.85 target with 5 or more questions; card coverage 211 of 212 (the only uncovered card: core-pattern-template-specifiers), E15 topics 71 of 71 (Dec 1: 6 of 60 cards, 0 E15 topics); fixture mode 28 of 50 slots (0.56) against the Dec 1 probe's 30 of 50 (0.60) - incidents mean 0.63, noise mean 0.30.
- Decision D (recorded in the re-judgement): the line-decoder cards are retrieval's job; the 9 method and noise cards are the skill's job (log-triage deals all 9); their fixture misses are expected, not failures.
- Open findings (A3 not approved in this run): 19 below-1.00 questions (7 pre-existing, 1 extended, 11 new - mostly method/noise-card misses); the 3 verbatim misses of the proposed wordings; 5 real retrieval gaps with no skill route (the GPF headline, the page-fault extra lines, the library offset, the user-trap lines, oops-saved-log-decode-script).
- Not done (the five-item sequence continues): level C C2 (item 4), entry 6 ADR (item 5), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go" for the N20 plan; the D decision (method/noise cards are the skill's job) made by N20-R and recorded in the re-judgement.
- Still open: the six orphaned results (delete or keep - status quo is keep); the level C model name (C1); entry 47 (a) the found-words reading and (b) the No 18 handling; the entry 6 ADR adoption; the push.

## In flight
- None. All N20 lanes are merged in the batch commits (N20-0, N20-F, N20-Q, N20-R, N20-FX, N20-Z).

## Traps
- --fixtures is report-only: it never gates, and the plain run's output must stay byte-identical (a test pins its ending); the new block only prints with the flag.
- The fixture scoring reuses the questions' ranking path (no second BM25); k=3 over the cards list; --logs-dir is the test override.
- A multi-expect question scores fractionally (one of two retrieved is 0.5): that is what moved the log class from 0.96 to 0.90 - honest measurement, not a regression.
- The A1 reachability invariant: every card in a fixture's cards list must be the target of at least one question, and a fixture with two or more cards needs a joint question - the re-judgement's coverage claims stand on it.
- tools/ is protected in taskcommit: the N20-F entry carries allow-protected for tools/eval.py and tools/test_eval_export.py (the only tools/ paths in the batch).
- verify --all stays exit 1 with the six orphan PROBLEM lines (accepted baseline pending the human's delete-or-keep decision).
- Carried over: the /tmp-copy trap; the oops headline file is arch/x86/mm/fault.c; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (no card changed in this batch, so no card gate applied); the conntrack card sits exactly at the 700-token ceiling; every changed file is listed in exactly one manifest entry; tracked input files may carry pinned test guards; a pre must not leave a backgrounded child holding the captured pipes; the deck index embeds card text and regenerates on card changes (none here).

## Next
- Next run: level C C2 (item 4 of the five-item sequence) - the fixture regex fixes per the T167 fix list (C2: the negation-misfiring forbidden regexes and the vacuous facts, with H review); a new plan for the human.

# N9 phase handoff

## State
- Epic N9 (check-kmsg extractor gate, decisions entry 8: B1 and B2) complete; HEAD before the batch 7dfa583 (T081); the batch commits follow in git log; nothing pushed (origin was in sync at batch start, so the branch is 4 commits ahead after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1074 tests OK (1068 + 6 from N9-K; F1 changed one case line, no count change).
- Done: N9-K the extractor gate - B1 (<NAME> and 0x<NAME> substituted to a variable token before the is_message checks; arrow and pipe command forms still rejected) and B2 (a 3+ word span with a sources.txt family match is accepted only in kernel-log and system-log cards; the old keyword gate untouched for other topics); 6 new tests; the offline re-report (dev/logs/kmsg-check-n9-2026-12-14.{json,md}): 49 to 130 messages, 0 missing, 0 changed, 81 added, coverage figures recomputed (kernel-log 112/19/90 to 148/22/95, system-log 3/0/2 to 26/2/4). N9-R (H review) approved the code, the delta and the figures, with one test gap F1. N9-FX applied F1 (the pipe case "I/O error on <DEV> | tee out.txt", mutation-verified); the N9-R re-review approved with F1 fixed.
- Not done: the D4 remainder (B4 and B5, before the next level-B judgement); the COMMAND_STARTS names for stress-ng and valgrind (noise only); the level C eval; the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N9 plan (check-kmsg extractor gate, B1 and B2) with the tools/ edit (N9-K); no network (offline re-run only).
- Still open: the D4 remainder (B4, B5); entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); the level C eval (named model, runner, grader); the push.

## In flight
- None. All N9 lanes are merged in the batch commits (N9-0, N9-K with the N9-FX fix folded in, N9-R, N9-Z).

## Traps
- check-kmsg cache path: CACHE = lib.ROOT / dev/cache/kmsg-check, and ROOT is _lib.py's parent.parent. Running a copy of the tool from /tmp points at an empty cache and produces spurious not-checkables; to re-derive a before/after delta, symlink dev/cache into the copy's ROOT, or run in place (the orchestrator's first verification hit this).
- The span_is_message guard that repeats is_message's pipe/arrow reject cannot be killed by any test on its own (is_message rejects first); a mutation check for the pipe reject must target is_message.
- B1's placeholder regex (?:0x)?<[A-Za-z][A-Za-z0-9_]*> does not match a marker starting with a hyphen or a digit (<dev-name>); the prescription names <NAME> only (N9-R note, recorded).
- B1's side effect: a command with a placeholder and a program name not in COMMAND_STARTS now passes is_message; 4 of the 81 added records are such commands (3 stress-ng, 1 valgrind), all unmapped, all not-checkable - noise only (follow-up in decisions entry 44 (b)).
- taskcommit's check chain runs export.py, build.py, validate.py, export --check, build --check, eval --fail-under 0.8, and all tools/test_*.py. The manifest lives in /tmp/opencode/N9/manifest.txt, outside the repository; it needs allow-protected for tools/ paths.

## Next
- Next run: N10-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the D4 remainder B4 and B5 (small M tooling, same shape as N9); (b) the core-fixture lab epic (entry 7; needs its own epic plan with images/packages named per ADR 0014); (c) the COMMAND_STARTS noise fix for stress-ng and valgrind (tiny M); (d) the level C eval (human steps: named model, runner, grader); (e) the push.

# N10 phase handoff

## State
- Epic N10 (the D4 remainder: B4 and B5 of the T167 log-eval fix list) complete; HEAD before the batch 3df9510 (N9-Z); the batch commits follow in git log; nothing pushed (the branch is 8 commits ahead of origin/main after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1079 tests OK (1074 + 5 from N10-K).
- Done: N10-K - B4 (checks counted and printed per distinct tag: 10 releases over 7 distinct tags, the releases sharing a tag listed in one cell; total checks 1300 to 910 over the 130 card messages) and B5 (a --fixtures input, default deck/eval/logs: a line's date, host and kernel: field are stripped, each kernel line is checked, userspace lines are listed unchecked; 80 lines from 21 fixtures: 47 kernel, 33 userspace, 362 fixture checks); 5 new tests; the offline re-report (dev/logs/kmsg-check-n10-2026-12-14.{json,md}) holds the 130 card messages with per-tag results identical to the N9 report plus a fixtures section. N10-R (H review) approved both, no fix list, two non-blocking notes (a dated line without a host reads as userspace; the undated-line None case is untested).
- Not done: B3 (H, design first), B6 (H confirmation, the D3 fetch), B7 (human decision D3), B8 (L report label); the COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note; the level C eval; the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N10 plan (B4 and B5) with the tools/ edit (N10-K); no network (offline re-run only).
- Still open: B3, B6, B7, B8; entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); the level C eval (named model, runner, grader); the push.

## In flight
- None. All N10 lanes are merged in the batch commits (N10-0, N10-K, N10-R, N10-Z).

## Traps
- The N10 report JSON adds a `fixtures` key; each per-message check now carries a `releases` list and is keyed by distinct tag. Before/after comparisons between reports must use per-tag results, not check totals (N9: 1300 message-tag checks; N10: 910 plus 362 fixture checks).
- Fixture parsing: a line is accepted only with an ISO date and a host; a dated line without a host is read as userspace (no real fixture does this); an undated line is skipped (returns None, untested - N10-R note).
- check-kmsg cache path: CACHE = lib.ROOT / dev/cache/kmsg-check, and ROOT is _lib.py's parent.parent. Running a copy of the tool from /tmp points at an empty cache and produces spurious not-checkables; symlink dev/cache into the copy's ROOT, or run in place.
- The span_is_message guard that repeats is_message's pipe/arrow reject cannot be killed by any test on its own (is_message rejects first); a mutation check for the pipe reject must target is_message.
- taskcommit's check chain runs export.py, build.py, validate.py, export --check, build --check, eval --fail-under 0.8, and all tools/test_*.py. The manifest lives in /tmp/opencode/N10/manifest.txt, outside the repository; it needs allow-protected for tools/ paths.

## Next
- Next run: N11-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) B3 (H, design first: the word-window fallback for run-time assembled text); (b) B6 (unmapped string rows and the sources.txt header; H confirmation, the D3 fetch for the TCP and martian lines); (c) B8 (the crash tool warning label, L); (d) the COMMAND_STARTS noise fix for stress-ng and valgrind (tiny M); (e) the core-fixture lab epic (entry 7; needs its own epic plan with images/packages named per ADR 0014); (f) the level C eval (human steps: named model, runner, grader); (g) the push.

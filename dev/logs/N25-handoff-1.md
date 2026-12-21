# N25 phase handoff

## State

- N25 (flaky unit suite: diagnosis, fix, stability check) is done; all four lanes finished. The suite's shared-path collision is fixed in tools/test_eval_export.py and verified for its test (N25-V part D: 100 of 100 concurrent runs OK). The suite as a whole is NOT yet shown stable: N25-V part C had 1 failure in 18 overlapping runs, in a different test (test_lab).
- Git: HEAD 4789f9f (N24-Z); 6 commits ahead of origin/main; nothing pushed. Uncommitted: tools/test_eval_export.py (fix), the N25 lane logs, and the E6 close-out files.
- Counts (`python3 -B tools/state`): cards 212, topics 13, questions 399, skills 20, test-files 24.
- Validate after the battery (N25-V): 0 errors, 2 warnings (both documented heuristics).

## Decisions

- None were put to the human in N25; no ADR or tooling decision was taken.
- Still open for the human: the push; the 2 validate warnings (keep or fix); the six orphan verify --all PROBLEM lines (delete or keep); the level C C1 model name; the remaining 11 declined ADR-0015 candidates.
- Open from N25 (logged, not fixed): the test_lab tearDown flake (N25-V part C); optional hardening of the dev/logs listing check and the date check (N25-D).

## In flight

- None. All N25 lanes are finished; the close commit N25-Z is being made by the run owner.

## Traps

- The fix touches tools/, a protected path: committing it needs the allow-protected override (N25-D).
- Concurrent suite runs on one host can collide. Until the test_lab flake is fixed, run the suite one process at a time per host (N25-D); pinning PYTHONHASHSEED does not change results.
- Reproduce the single test with `python3 -B -m unittest tools.test_eval_export.ExportCardsDirTest.test_cards_dir_outside_the_allowed_roots_is_refused` from the repository root (N25-V).
- Seeds used: PYTHONHASHSEED 0, 1 and 101 to 140 (N25-D, N25-V); the unset-seed runs use a random seed per process.
- The test_lab flake is a substring match ("rpm") on a random temp directory name; it is rare, not a fix-ready change.

## Next

Next run: G6 - tier human - E6 close-out committed and the T068 spot-check of dev/spot-check-T068.md done, then the push (T080) if the human wants it.

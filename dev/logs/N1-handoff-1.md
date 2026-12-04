# N1 phase handoff

## State
- Epic N1, gate before batch B3; HEAD `fcc60ef`; 27 commits ahead of origin/main; nothing pushed. B3 adds N1-Z and N1-F.
- Counts: 209 cards, 13 topics, 375 questions, 19 skills, 22 test files; recall equal to the baseline.
- Done: the six-point network rule stands in the dispatch, worker-brief section 1, PROTOCOL Hard stops and Standing approval, EXECUTION lanes 9 and 10, the survey template, tools/test_mkprompt.py, dev/orchestrator-checklist.md and dev/digest.md (cap raised to 3000, now 2911); the artifacts line lives on 37 cards (N1-RA approved, index and skill copies regenerated); dev/topic-recheck.md deleted, its 14 low-confidence rows only in git history (last at 5981ac6); the e11 and e12 surveys deleted, entries 2 and 12 answered; stale lines fixed in dev/skeleton.md, dev/backlog/EXECUTION.md and the tools/task docstring.
- E4: three surveys, 13 new cards (3 kernel debug configuration, 3 debug kernel flavors, 2 out-of-tree module and crashed-kernel build environment, 3 userland debuginfo builds in debug-artifacts; 2 perf.data and trace-cmd offline cards in performance), 26 new questions; N1-P1 to N1-P3 gave 2 approved and 11 fixed with 42 fixes; every new command row is unverified; no lab tag. Batches: B1 11 commits, B2 17, B3 adds two.

## Decisions
- Answered: the orchestrator runs tools/taskcommit --apply itself; a worker may read the network with no storing rule (an unstored fact is unverified); no push.
- Still open for the human: (a) the fourth kernel debug card (lockdep, KASAN, kmemleak detectors and run-time cost) was dropped at 766 tokens against the 560 limit; the writer proposes three cards, over T040's cap of 4; recommendation: write them in a later small epic. (b) old-rule wording remains in dev/backlog/review-core.md (the Evidence line says local sources only), dev/skeleton.md line 42 and dev/lane-brief.md; recommendation: one small editor task. (c) the 14 low-confidence relabel rows are only in git history; recommendation: leave them unless a reviewer asks.

## In flight
- None.

## Traps
- Two relabelled cards rest on unstated-origin file rows (openssl x509 -in a PEM file; systemd-analyze verify a unit file), counted as live. The 13 new cards link only to existing ids. Not started: lab runs, the man-check cache extension (D4), four planned skills and the held E10 to E13 cards.
- A worker deleted its own lane folder including its prompt.txt; a helper removed the git-ignored tools/__pycache__; the host home shows ~/.debug and ~/rpmbuild/OTHER dated today (a survey worker ran one perf record and cleaned up; origin not proven).
- taskcommit refuses a card path whose verdict log has no heading `## <card-id>: approved` or fixed; one path may sit in only one manifest entry (dev/backlog/EXECUTION.md went to N1-E1, dev/AUDIT.md to N1-P1); the runner DISAGREE on compiler flags was a runner error; tools/validate.py fails on stale skill copies after a card front-matter change until tools/build.py runs.

## Next
Next run: N2-0 - tier H - the human has read this note, decided items (a) to (c) and, if wanted, pushed the commits.

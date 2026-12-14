# N11 phase handoff

## State
- Epic N11 (B3, the last level-B fix of the T167 log-eval fix list) complete; HEAD before the batch 271d8b6 (N10-Z); the batch commits follow in git log; nothing pushed (the branch is 13 commits ahead of origin/main after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1100 tests OK (1079 from N10, plus 20 from N11-K, plus 1 from N11-FX; tools/test_kmsg.py holds 40 tests).
- Done: N11-K - B3 implemented per the approved design N11-D (the word-window fallback with the found-words class, the string-#define join, and the ellipsis cut to unchecked); whole run over 910 message-tag checks: found 298 to 319, found-words 158, changed 174 to 62, absent 119 to 67, not-checkable 319 to 285, unchecked 19; fixtures unchanged. N11-FX - the one review fix item (source_statements joined two literals across a comment when other text came first; the gap is now measured from the previous literal with comments stripped; one new test). N11-R (H review) approved (fix F1 confirmed), two minor non-blocking notes.
- Not done: B6, B7, B8; the COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note; the level C eval; the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N11 plan (B3, design first); the design (N11-D) as written, including the three-condition fallback trigger.
- Still open: B6, B7, B8; entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); the level C eval (named model, runner, grader); the push.

## In flight
- None. All N11 lanes are merged in the batch commits (N11-0, N11-D, N11-K with N11-FX, N11-R, N11-Z).

## Traps
- source_statements (B3): a statement ends only at ';', '{' and '}'. A call f("a", /* c */ "b") is one statement with two unjoined literals (a gap with comment and/or text between the literals breaks the join); literals separated only by comment/whitespace still join (C literal concatenation). Splitting one call into two statements would break the same-call %s filling (Nos 12 and 13 of the per-message table).
- found-words: the detail text keeps the first-pass verdict; the summary counts include found-words. Before/after comparisons between the N10 and N11 reports must use per-tag results, not class totals (both hold 910 message-tag checks plus 362 fixture checks; the class counts differ by design).
- check-kmsg paths: CACHE = lib.ROOT / dev/cache/kmsg-check, and ROOT is _lib.py's parent.parent. Running a copy of the tool from /tmp points at an empty cache and produces spurious not-checkables; symlink dev/cache into the copy's ROOT, or run in place. The --fixtures default deck/eval/logs and the cards default resolve against the same ROOT, so a /tmp copy must pass --fixtures and --cards-dir explicitly.
- The span_is_message guard that repeats is_message's pipe/arrow reject cannot be killed by any test on its own (is_message rejects first); a mutation check for the pipe reject must target is_message.
- taskcommit's check chain runs export.py, build.py, validate.py, export --check, build --check, eval --fail-under 0.8, and all tools/test_*.py. The manifest lives in /tmp/opencode/N11/manifest.txt, outside the repository; it needs allow-protected for tools/ paths.

## Next
- Next run: N12-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the level-B judgement re-run on the new figure (B1 to B5 complete; found plus found-words is 477 of 910 message-tag checks); (b) B6 (unmapped string rows and the sources.txt header; H confirmation, the D3 fetch for the TCP and martian lines); (c) B8 (the crash tool warning label, L); (d) the COMMAND_STARTS noise fix for stress-ng and valgrind (tiny M); (e) the core-fixture lab epic (entry 7; needs its own epic plan with images/packages named per ADR 0014); (f) the level C eval (human steps: named model, runner, grader); (g) the push.

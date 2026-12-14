# N14 phase handoff

## State
- Epic N14 (B8 label, COMMAND_STARTS noise, A5 k=1/k=3 report, level-B snapshot refresh, lab epic draft) complete; HEAD before the batch 787f8cf (N13-Z); the batch commits follow in git log; nothing pushed (the branch is 27 commits ahead of origin/main after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1111 tests OK (1106 from N13, plus 2 from N14-K, plus 3 from N14-A).
- Done: N14-K - B8 (the crash-tool span "WARNING: kernel version inconsistency between vmlinux and dumpfile" gets one n/a unchecked check with a user-space tool detail, through USERSPACE_MARKERS; docstring and Limits line) and COMMAND_STARTS (stress-ng, valgrind): report delta messages 143 to 139, message not-checkable 285 to 250, unchecked 19 to 20, nothing else changed. N14-A - A5 (the informational recall@1/recall@3 block, 16 lines appended at the end; the gated output byte-identical; --fail-under and --baseline unchanged; deck figures: overall recall@1 0.93, recall@3 0.98). N14-E - the core-fixture lab epic plan draft (dev/lab-epic-core-fixtures.md, headed DRAFT - not executable). N14-B - the level-B snapshot on the N14 report (dev/log-eval-levelb-rejudgement-2.md): headline 16 of 19 (84%), strict 13 of 19 (68%), 16 of 16 judgable, no-verdict set Nos 4, 18 and 19; only No 19 changed (not-checkable to unchecked, user-space tool). N14-R (H) approved both code changes, no fix list (one accepted minor: the stress-ng:/valgrind: prefix).
- Not done: the lab epic draft approval (ADR 0014) plus the sources.txt additions; the D3 fetch (three items); the level C eval (D1); entry 6 (card-level verified semantics); the push.

## Decisions
- Answered at this gate (2026-12-14): the N14 plan; unattended execution within the hard stops (no network, no push, no card changes, no level C, no lab runs).
- Still open: the lab epic approval (draft ready at dev/lab-epic-core-fixtures.md); D3 (the fetch, three items); the level C eval (D1: named model, runner, grader); entry 6; the push.

## In flight
- None. All N14 lanes are merged in the batch commits (N14-0, N14-K, N14-A, N14-E, N14-B, N14-R, N14-Z).

## Traps
- A /tmp copy of eval.py (or any tool that imports _lib) needs the bin/ plus symlink pattern: copy the script and _lib.py into <root>/bin/ and symlink the needed repo trees (deck, dev/cache) into <root>; otherwise ROOT resolves to an empty tree and the tool crashes or reports spurious results. The N14 verification hit this: a bare /tmp copy of the old eval.py crashed on import lib and its traceback voided a diff.
- USERSPACE_MARKERS (check-kmsg): a substring plus the tool name; a match gives one n/a unchecked check instead of the per-tag checks, so the per-message check count is no longer uniformly 7 (the crash record has 1).
- eval.py: only the "--- recall@k by topic" block holds the gated figures; the new informational block is appended after the class and overall lines and must stay out of the gated block.
- Level-B snapshots: dev/log-eval-levelb-rejudgement.md is the N11 snapshot, dev/log-eval-levelb-rejudgement-2.md is the N14 snapshot; re-derive, never edit.
- Carried over (N10 to N13): the check-kmsg cache path and the ROOT-relative defaults; taskcommit's check chain and the manifest in /tmp/opencode/N14/manifest.txt (allow-protected for the tools/ paths).

## Next
- Next run: N15-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) approve the lab epic draft plus the sources.txt additions, then run the epic (network in the lab only, per ADR 0014); (b) the D3 fetch batch (v5.1, v5.2, the files for TCP: out of memory and the martian line; answers B7); (c) the level A items A1 to A4 (the D5 approval; A1 and A3 are card-facing and review-gated); (d) the level C eval (D1: named model, runner, grader); (e) entry 6 (card-level verified semantics); (f) the push (27 commits local).

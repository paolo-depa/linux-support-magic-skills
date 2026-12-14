# N7 phase handoff

## State
- Epic N7 (tooling follow-ups: decisions entry 41 (a) + (b)) complete; HEAD before the batch 9d78645 (N6-GEN); the five batch commits (N7-0, N7-A, N7-B, N7-R, N7-Z) follow in git log; nothing pushed. origin/main was 26 behind at batch start, so 31 behind after the batch.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills, 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1068 tests OK (1065 + 1 from N7-A + 2 from N7-B).
- Done: N7-A the taskcommit guard refinement (the debug-name refusal now applies only when the last component does not end in .md: deck/cards/vmcore/vmcoreinfo-note-contents.md passes; vmcore, vmlinux, core, core.x, *.debug and the folder deck/cards/vmcore/ stay refused; dev/taskcommit.md doc line updated; the acceptance's x.core became core.x in the test because core.* is a prefix glob). N7-B the check-man demote extension (a token starting with < and holding / also demotes a confirmed row; the whole-deck dry run, cache-only: proposed man 111 -> 110, sole delta x86-page-fault-error-code-decode row 1 man -> unverified, all 721 results unchanged; report dev/logs/man-check-n7-2026-12-14.{json,md}). N7-R (H review) approved both changes, no fix list, minor notes logged. The man-check doc line (item 6 sub-line in dev/man-check.md) was applied by the orchestrator with the exact wording N7-R specified.
- Not done: the core-fixture lab epic (entry 7); the check-kmsg extractor gate (entry 8); the push.

## Decisions
- Answered at this gate (2026-12-14): the N7 plan (tooling follow-ups) with the two named tools/ edits (N7-A, N7-B); no network.
- Still open: entry 8 (the check-kmsg extractor gate, B1 and B2); entry 7 (lab runs / core-fixture epic); entry 6 (card-level verified semantics); the push.

## In flight
- None. All N7 lanes are merged in the batch commits (N7-0, N7-A, N7-B, N7-R, N7-Z).

## Traps
- DEBUG_GLOBS semantics: vmcore* and vmlinux* are prefix globs (vmcoreinfo-note-contents.md matches vmcore*); core is exact; core.* is a prefix glob (core.x matches, x.core does not); *.debug is a suffix glob. The N7-A exemption applies only to a last component ending in .md; the folder deck/cards/vmcore/ is still refused (its last component is vmcore).
- The N7-A guard checks the last path component only: a directory literally named vmcore.md/ would pass (N7-R note, recorded, no action).
- The N7-B demote also catches tokens like <PID>/ (a placeholder followed by a slash that is not a path); it only errs towards unverified (N7-R note, recorded, no action).
- taskcommit's check chain runs export.py, build.py, validate.py, export --check, build --check, eval --fail-under 0.8, and all tools/test_*.py.
- taskcommit refuses any untracked file not in the manifest; the manifest lives in /tmp/opencode/N7/manifest.txt, outside the repository. It requires allow-protected for tools/ paths.
- check-man --offline is cache-only (no pull, no install); --apply rewrites a card-level verified: line when the card's last unverified row flips (the validator requires the lowest tag).
- No card changes in this batch, so the batch has no generated entry; if a later run changes cards, regenerate index and skill refs before validate (build.py, export.py).

## Next
- Next run: N8-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the core-fixture lab epic (entry 7: kernel-written cores, PIE specimens, SI_KERNEL; needs its own epic plan with images/packages named per ADR 0014); (b) the check-kmsg extractor gate (entry 8, B1 and B2).

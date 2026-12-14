# N6 phase handoff

## State
- Epic N6 (whole-deck retag batch), after the fix lane and re-review; HEAD before the batch 4cd4ce8 (the human-approved plain commit N6-VC ac4852f sits before the batch commits); the batch commits are listed by git log after N6-VC; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24.
- validate: 212 cards, 20 skills, 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- eval: 0.98 overall, no topic below 0.94 (tools/eval.py, after the retag).
- Done: the check-man demote fix (N6-D): names_path_or_script demotes a confirmed row to unverified when a token starts with / or is a gdb -ex/-iex option; 28 tests. The whole-deck dry run (N6-R): cache-only (~1 s, no pull or install), results identical to N5-F on all 721 rows, 40 rows demoted, 111 proposed man (report dev/logs/man-check-n6-2026-12-14.{json,md}). The retag (N6-W1-*): 58 unverified->man flips in 28 cards across 7 topics plus 8 card-level verified: flips forced by the lowest-tag rule; 0 man/lab downgrades. Review (N6-RV): one defect found - x86-page-fault-error-code-decode row 1 names a literal <KERNEL_SRC>/... path the N6-D guard misses; rejected, fixed by N6-FX (revert to HEAD), re-review confirmed fixed. The vmcoreinfo-note-contents card was committed as a human-approved plain commit (N6-VC) because taskcommit's debug-name guard refuses the filename.
- Not done: the guard refinement for taskcommit (decisions entry 41 (a)); the names_path_or_script extension to <PLACEHOLDER>/path tokens (entry 41 (b)); the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N6 plan (whole-deck retag, candidate a) with the N6-D tools/ edit and the N6-R network gate (cache-only); the plain-commit exception for vmcoreinfo-note-contents.md (entry 41 (a)).
- N6-RV approved the two placeholder-path flips in packages (ls -l <LOCKFILE>, cp -a <DBDIR> <COPY>) under decision 15: a placeholder is not a literal path.
- Still open: entry 8 (the check-kmsg extractor gate, B1 and B2); entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); entry 41 (b) (the demote-heuristic extension); the push.

## In flight
- None. All N6 lanes are merged in the batch commits (N6-0, N6-D, N6-R, N6-W1-ba/sb/sl/kl/pk/pc/vm, N6-RV, the N6-FX fix folded into N6-W1-kl, N6-Z, N6-GEN; the vmcoreinfo card in N6-VC).

## Traps
- check-man --apply rewrites a card-level verified: line when the card's last unverified row flips (the validator requires the lowest tag). Pre-compute the verified flips from the HEAD state, not the working tree, and count per-card row numbers the way check-man does (non-n/a Commands rows).
- names_path_or_script catches tokens starting with / and -ex/-iex only; a <PLACEHOLDER>/literal/path token slips through (the x86-page-fault row; caught by the H review).
- Mid-batch, whole-deck validate shows generated-artifact staleness (index + skill refs); lane-level checks use --cards-dir deck/cards.
- After any card change: tools/build.py and tools/export.py before validate (N6-GEN exists for this).
- taskcommit refuses a manifest path whose last component matches a debug-artifact glob (vmcore*, vmlinux*, core, core.*, *.debug) with no allow override; deck/cards/vmcore/ as a folder trips it, and so does vmcoreinfo-note-contents.md as a file. It also requires allow-protected for tools/ paths.
- taskcommit refuses any untracked file not in the manifest; the manifest lives in /tmp/opencode/N6/manifest.txt, outside the repository.

## Next
- Next run: N7-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the core-fixture lab epic (entry 7: kernel-written cores, PIE specimens, SI_KERNEL; needs its own epic plan with images/packages named); (b) tooling follow-ups (entry 41 (a) the taskcommit guard refinement and (b) the demote-heuristic extension, both small M tasks with tests); (c) the check-kmsg extractor gate (entry 8).

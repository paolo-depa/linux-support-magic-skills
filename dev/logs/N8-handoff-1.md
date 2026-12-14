# N8 phase handoff

## State
- E8 close-out, after T081; HEAD before the commit c90ea87 (N7-Z); nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24.
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Done: T081 removed dev/research (human's yes; audited in T017, ported by the card epics; git-ignored, 76 files, 392K; log dev/logs/T081.md). T082 (remove runbooks/) was already satisfied: the folder is gone.
- Not done: T080 the push (human only; the branch is 32 commits ahead of origin/main after this commit); the release tag; the Level C eval; the core-fixture lab epic (decisions entry 7); the check-kmsg extractor gate (entry 8); the card-level verified semantics (entry 6).

## Decisions
- Answered at this gate (2026-12-14): the E8 close-out, including the removal of dev/research (the human's "go" after the epic report line naming it).
- Still open: entries 6, 7 and 8; the push; the release tag; the Level C eval.

## In flight
- None.

## Traps
- .gitignore line 4 (dev/research/) is kept; it is harmless and outside T081's scope.
- dev/worker-brief.md line 13 keeps forbidding workers to delete git-ignored folders; only a human-approved task may do it.
- Research content is not in git history; the tracked record is dev/research-audit.md (per-file verdicts and sources) and the ported cards.

## Next
- Next run: N9-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the core-fixture lab epic (entry 7: kernel-written cores, PIE specimens, SI_KERNEL; needs its own epic plan with images/packages named per ADR 0014); (b) the check-kmsg extractor gate (entry 8, B1 and B2); (c) the push and the release tag (human steps).

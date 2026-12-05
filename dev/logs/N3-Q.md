# N3-Q: two eval questions for kernel-lockdep-and-kmemleak-report-strings-and-table-limits

Files changed: deck/eval/questions.jsonl (2 lines appended), dev/logs/N3-Q.md.

## Questions added
1. class `log`: `WARNING: possible circular locking dependency detected, and after that no other lockdep warning shows up for the rest of the boot` -> expect kernel-lockdep-and-kmemleak-report-strings-and-table-limits, k 3, topic debug-artifacts.
   Header string is verbatim in the card Details ("Headers:" bullet; grep count 1). The follow-up matches the card fact that lockdep reports only the first detected bug.
2. class prose (default): `lockdep complains MAX_LOCKDEP_KEYS too low, how can I check how many lock classes the kernel uses compared with the limit` -> same card, k 3, topic debug-artifacts. Matches the card fact `grep lock-classes /proc/lockdep_stats` shows classes in use and the maximum.

Draft re-check (/tmp/opencode/E4-KDRP/Q.jsonl): the drafts on MAX_LOCKDEP_KEYS and on the circular header still match the card after review. The kmemleak draft ("which entry first") is still backed by the card, but the card marks that point as an inference, so I left it out. No question copies a card sentence or carries a label.

## Checks
- Line count 377 -> 379; `git diff --numstat deck/eval/questions.jsonl` = `2 0`.
- Both new lines parse as JSON with the keys q, expect, k, topic (and class on the log line), the same format as the existing lines.
- The expected id exists: deck/cards/debug-artifacts/kernel-lockdep-and-kmemleak-report-strings-and-table-limits.md.
- `python3 tools/validate.py`: 211 cards, 20 skills: 0 errors, 185 warnings (the warnings were already there).
- I did not run `tools/eval.py`. It scores against the generated index, and the new card is not in deck/index.jsonl until a later step regenerates it.
- git status: the only tracked file this lane changed is deck/eval/questions.jsonl. Other lanes' paths (dev/AUDIT.md, dev/e4a-fact-survey.md, dev/lab-sheet.md, other dev/logs/N3-*.md, skills/log-triage/, the new card) are not mine.

Result: two questions appended, validator 0 errors.
STATUS: DONE
cost: in=9000 out=1500 (estimate)

# N3 phase handoff

## State
- Epic N3, gate after the lanes; HEAD before the batch 117ee32; the batch commits are listed by git log; nothing pushed.
- Counts (tools/state, N3-G): 211 cards, 13 topics, 379 questions, 20 skills, 22 test files; validate 0 errors and 185 warnings; recall per topic equals the N3-V baseline (kernel-log 0.94, performance 0.98, live-system 0.97, others 1.00; overall 0.98).
- Done: N3-V preflight passed at 117ee32; N3-S added the lane block E4-KDRP to `dev/e4a-fact-survey.md` (28 lines, rows KD-3, KD-4, KD-5, KD-14); N3-W2 wrote `kernel-lockdep-and-kmemleak-report-strings-and-table-limits` (558 tokens, all rows unverified); N3-X2 ran 12 claims: 12 AGREE, 0 DISAGREE (the host `/proc/lockdep_stats` sub-check SKIPPED, no lockdep in the host kernel); N3-P2 gave fixed with 7 fixes (595 tokens), among them the header of the inconsistent-usage line, which is `WARNING: inconsistent lock state`; N3-Q appended 2 questions (379 lines); N3-SW wrote the skill log-triage (17 cards dealt, 998 tokens) and N3-SR gave fixed with 7 fixes (removed an unsupported privilege claim, added the panic and vmcore route, added back `x86-page-fault-error-code-decode`: 18 cards dealt, body 995 tokens, 5 cards in the Not dealt list); N3-LS wrote `dev/lab-sheet.md` (13 cards: 4 vmcore, 6 kernel-log, 3 process-core; 40 rows per family); N3-SC wrote `dev/spot-check-T068.md` (seed 68, 10 cards of 211); N3-G regenerated `deck/index.jsonl` (211 records).
- Not done: N3-1 (the D4 retag), because the cache is not filled (no new .man files in `dev/cache/man-check`); the lab runs and the T068 spot-check are the human's.

## Decisions
- Answered by the human on 2026-12-05: plan N3 approved (shell answer: helpers only); no freeze of new cards; the runner step becomes optional from N4, only for cards with many runnable rows that read host state (N3-X2 still ran); the validator size warning moves from 600 to 700 tokens in N4 (an edit under tools/, approved for N4); release tag and Level C eval: neither yet. Recorded in entry 38.
- Still open: D2 (an M reviewer for link-only batches with an H spot-check), explained with data (H review 438k input tokens, 2 wrong labels in 14 cards), not answered; D4 tool list or cache fill; lab runs; the T068 spot-check; the push.

## In flight
- None. The batch commits follow this note.

## Traps
- The row KD-4 in `dev/e4a-fact-survey.md` still names a string that is not a header; the header is `WARNING: inconsistent lock state` (N3-P2 fix 1). Do not copy the old claim.
- The new card is 595 tokens: above the writer limit 560, under the 600 warning.
- `tools/kgrep` shows `absent` for the lockdep and kmemleak strings because the kernel cache holds no `kernel/locking/lockdep.c` and no `mm/kmemleak.c`; older wording stays not checked.
- `tools/check-kmsg --offline` writes into `dev/logs`; N3-W2 deleted its two output files.
- Quota stop: the M model helmcode/deepseek-v4-flash ran out of its monthly allowance during N3-S with no file changed; the human set the medium tier in the plugin config to google-vertex/claude-opus-5-5@default and N3-S was re-dispatched as M (not an escalation).
- Rule slips: N3-P2 deleted its own lane folder under /tmp/opencode and left man-check output under /tmp/opencode/man-check; N3-SW wrote two scratch files in /tmp/opencode itself and deleted them.

## Next
Next run: N4-0 - tier L - the human has pushed the batch, approved the exact D4 tool list or filled the cache, and approved the plan for N4 (size warning 700 edit; retag of the 14 E4 cards if the cache is filled).

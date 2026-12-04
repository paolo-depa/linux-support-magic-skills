# N1-Q eval questions for the 13 new cards

Appended two retrieval questions per card for the 13 cards approved or fixed in N1-P1, N1-P2 and N1-P3, after the existing 349 lines of `deck/eval/questions.jsonl`. No other file changed. No card edited.

## Files changed
- `deck/eval/questions.jsonl`: 26 appended lines (349 -> 375), no existing line touched.
- `dev/logs/N1-Q.md`: this log.

## Source and cards
- Drafts read as the reviewers left them: `/tmp/opencode/q/E4-KDBG-Q.jsonl`, `E4-FLAV-Q.jsonl`, `E4-MODS-Q.jsonl`, `E4-UBLD-Q.jsonl`, `E4-PERF-Q.jsonl` (26 lines, two per card).
- Verdict headings used: three cards approved/fixed in N1-P1, five in N1-P2, five in N1-P3.
- Front matter and Summary of each of the 13 cards read; titles checked against every `q`.

## Edit checks
- `git diff --numstat -- deck/eval/questions.jsonl` -> `26 0`; `git diff -U0` has 26 added JSON lines and no removed content line.
- JSON parse: 26 new objects; each has `q`, `expect` (that card id only), `k` 3 and `topic` equal to the card folder (`debug-artifacts`, or `performance` for the two perf cards); `class` appears only on the two log lines. 13 card ids, exactly two lines each.
- Paraphrase: no `q` equals a card title or an existing question (exact and token-overlap checks). 18 drafts kept as the reviewers left them; 8 replaced by a new paraphrase for the same card:
  1. flavor card: log `uname -r ...` -> prose (the card carries no pasted log line; command output is not a log excerpt).
  2. debug-kernel card: log `kernel-debug kernel-debuginfo ...` -> prose (keyword fragment, no pasted log line).
  3. debuginfo-contents card: prose draft was a near copy of the card title -> new prose question.
  4. debuginfo-contents card: log `kernel-debuginfo-common ...` -> prose (keyword fragment).
  5. rebuild card: log compiler-warning line -> prose (no pasted log line in `symptoms`).
  6. compiler-flags card: log `DW_AT_producer ...` -> prose (readelf output, not a log excerpt).
  7. rpmbuild card: log `Empty %files file ...` -> prose (build output, no pasted line in `symptoms`).
  8. debuild card: prose draft was a near copy of the card title -> new prose question.
- Log class kept only where the card `symptoms` front matter carries pasted message text: module-identity (`version magic should be`, `disagrees about version of symbol`) and debuild (`Could not find the BuildID`). All other 24 lines are prose with no `class` key.
- No reviewer note or label placed inside any `q`.

## Runs
- `python3 tools/export.py --out /tmp/opencode/N1-Q/index.jsonl` -> exit 0, 209 records (196 baseline + 13 new cards).
- `python3 tools/eval.py --chunks /tmp/opencode/N1-Q/index.jsonl --baseline /tmp/opencode/baseline/n1v-eval.txt` -> exit 0. Every topic unchanged: debug-artifacts 1.00 (27 questions), performance 0.98 (60 questions), all others equal to the baseline. All 26 new questions scored 1.00.
- `python3 tools/validate.py` -> 209 cards, 19 skills, 0 errors (warnings only, size over 600 tokens).

## Notes
- Only `deck/eval/questions.jsonl` is modified among tracked files (`git status --short`); the new cards and review logs were already untracked before this task.
- Scratch files under `/tmp/opencode/N1-Q/` were deleted after the runs.

Result: 26 questions appended for the 13 cards; eval meets the baseline; validator 0 errors.

STATUS: DONE
cost: in=90000 out=9000 (estimate)

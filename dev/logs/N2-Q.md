# N2-Q - append reviewed draft questions to the eval set

Task N2-Q. Lane N2-Q. Role editor.

## Changes
- `deck/eval/questions.jsonl`: appended the two reviewed draft questions from `/tmp/opencode/E4-KDET/Q.jsonl` (judged by N2-P). Old line count 375, new line count 377.
- `dev/logs/N2-Q.md`: this log.

## Checks
- Appended with `cat /tmp/opencode/E4-KDET/Q.jsonl >> deck/eval/questions.jsonl`; `wc -l` 375 -> 377.
- `git diff --numstat deck/eval/questions.jsonl` -> `2 0`, two added, zero deleted, no other line changed.
- Each new line equals its line in the fact source byte for byte; every line of the file parses as JSON; line count is old + 2.
- First new line has `class` absent (prose); second has `class: log`.
- The `expect` id `kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost` exists as a card file under `deck/cards/debug-artifacts/`.
- `python3 tools/validate.py` -> 210 cards, 19 skills: 0 errors, 181 warnings.

Result: exactly two lines appended, all acceptance checks pass.

STATUS: DONE
cost: in=6000 out=1200 (estimate)

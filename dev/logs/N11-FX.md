# N11-FX: apply the N11-R fix item to tools/check-kmsg (comment join in source_statements)

Role: editor, tier M. Task N11-FX, lane N11-FX. Files changed: `tools/check-kmsg`, `tools/test_kmsg.py`, this log. The other modified path in `git status` (`dev/log-inspection.md`) belongs to the N11 B3 lane, not this task. The committed report `dev/logs/kmsg-check-n11-2026-12-14.{json,md}` was read only.

## Defect (N11-R fix item 1)

`source_statements` set `last_end` after every scanned token, comments included, so the gap before a literal was measured only from the end of the preceding comment. Two literals separated by other text and a comment therefore looked adjacent: `f("a", /* c */ "b");` gave `[['ab']]`, and `f("a %s", x /* c */ "b");` gave `[['a %sb']]`. Design section 3 step 3 (`dev/logs/N11-D.md`) joins literals only when whitespace and comments lie between them; the bug could only cause a false `found-words` where a quote spans two arguments.

## Fix

Added a `COMMENT` regex (`/\*.*?\*/` and `//[^\n]*`, DOTALL) and changed `source_statements` to update `last_end` only on a string literal and on a statement boundary (`;`, `{`, `}`), never on a comment. The gap is `text[last_end:match.start()]` with `COMMENT.sub("", ...)` applied, and the literals join only when what remains is whitespace. A comment-only gap (`f("a" /* c */ "b")`) still joins; text in the gap keeps the literals apart even when a comment follows it. The docstring gained two sentences saying so.

Note on the test shape: the reviewer wrote the expected value as `[["a"], ["b"]]`, but the list the function returns is a list of statements, each a list of literals (the existing line `f("a" + "b");` asserts `[["a", "b"]]`). Two non-joined literals of one call stay two elements of one statement, so the test asserts `[["a", "b"]]`. Making them two statements would stop the `%s` filling of design section 3 (No 12 and No 13), a behaviour change the fix item did not ask for. The requirement "two separate literals, not joined" is what the test pins.

## New test line

`tools/test_kmsg.py`, new method `test_source_statements_comment_after_text` (one test line, the reviewer's example):

    self.assertEqual(kmsg.source_statements('f("a", /* c */ "b");'), [["a", "b"]])

Before the fix: a standalone copy of the old `source_statements` on the same input returned `[['ab']]` -> the assertion fails. Re-running the same line against the module before the fix (first run of the session) also failed with `[['ab']]` vs `[["a"], ["b"]]`.
After the fix: the method passes; the direct check now prints `[['a', 'b']]`.

## Test runs

- `python3 -B -m unittest tools.test_kmsg`: 40 tests, OK.
- `python3 -B -m unittest discover -s tools -p "test_*.py"`: 1100 tests, OK.
- `python3 -B tools/validate.py`: 0 errors, 2 warnings (the two pre-existing "CONFIRM WITH HUMAN" heuristics on cards this task did not touch).

## Report diff

Ran `python3 -B tools/check-kmsg --offline --fixtures --out /tmp/opencode/n11fx/report` (130 messages, 910 message-tag checks; 80 fixture lines, 362 fixture checks; 1272 checks in all). Compared with `dev/logs/kmsg-check-n11-2026-12-14.json` by (record, tag): 1272 keys on both sides, same keys, 0 differing checks. `diff -q` reports both the `.json` and the `.md` byte-identical. The committed report was not written to; `/tmp/opencode/n11fx` is deleted.

## Cost

Result: the N11-R fix item is applied with its one test, the tool matches the approved design, and the committed report stays valid.

STATUS: DONE
cost: in=150000 out=7000 (estimate)

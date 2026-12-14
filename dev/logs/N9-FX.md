# N9-FX: pipe case of the arrow and pipe reject test

Task N9-FX (editor, tier M). Applies F1 of `dev/logs/N9-R.md` line 63: the pipe
case of `test_arrow_and_pipe_command_forms_are_still_rejected` now carries a
keyword and a placeholder, so the test fails when the pipe reject is removed.
No change to `tools/check-kmsg`.

## Files changed

- `tools/test_kmsg.py`: one test literal replaced (line 108).
- `dev/logs/N9-K.md`: closing note above the `STATUS:` and cost lines.
- this log.

`tools/check-kmsg` and the `dev/logs/N9-*` files are another lane's changes, not
mine.

## Edit and check

Old pipe case `line one | line two here` is rejected by the keyword gate even
without the pipe rule (N9-R finding, line 59). New case, line 108:

`"I/O error on <DEV> | tee out.txt"`

Check: `sed -n '105,111p' tools/test_kmsg.py` shows the three rejected forms,
the new pipe case with a keyword (`error`) and a placeholder (`<DEV>`), and the
call `kmsg.is_message`.

## Mutation check

Copies of `tools/` under `/tmp/opencode/n9fx`, each with one rule rewritten from
`any(ch in s for ch in "|><")` to `any(ch in s for ch in "><")`; the repository
file was not touched.

| Mutant | Result |
| - | - |
| pipe dropped from the rule in `is_message` (line 143) | FAIL, `AssertionError: True is not false : I/O error on <DEV> \| tee out.txt` |
| pipe dropped from the rule in both functions | FAIL, same test and message |
| pipe dropped from the rule in `span_is_message` only (line 165) | OK |

The third row follows from the code: `span_is_message` calls `is_message` first
(line 156), so the `is_message` rule rejects the text before line 165 is reached.
Removing the pipe reject from `is_message` is the mutation that can be observed,
and it now fails the test; dropping the whole line instead would leave
`return False` and break other tests, so the rule was edited, not deleted.

## Verification

- `python3 -B -m unittest tools.test_kmsg`: 14 tests, OK.
- `python3 -B tools/validate.py`: 212 cards, 20 skills, 0 errors, 2 warnings
  (both pre-existing).

Result: F1 applied; the pipe command form is now covered by the test.

STATUS: DONE
cost: in=19000 out=2200 (estimate)

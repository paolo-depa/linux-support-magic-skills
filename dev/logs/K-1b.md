# K-1b: check-kmsg C character-literal tokenization (P-2b residual)

## Changes

- `tools/check-kmsg`: `CALL_OR_LITERAL` gained one alternative, placed right after the string-literal alternative: `'(?:\\[^\n]{1,4}?|[^'\\\n])'`. It consumes one C character literal whole (`')'`, `'('`, `'\''`, `'\\'`, `'\x41'`). The token matches no branch of `literal_call_groups`, so it neither counts as a paren nor as a boundary. String-literal handling, comments, `SOURCE_TOKEN` and every other scanner path are unchanged.
- `tools/test_kmsg.py`: a new section `K-1b` with 4 tests, after the P-FX tests:
  - `test_pr_fmt_char_literal_close_paren_does_not_hide_nested_pr_state` (the P-2b source, the pin)
  - `test_pr_fmt_char_literal_open_paren_keeps_the_outer_call` (`'('` under `dev_err` -> absent; under `pr_info` -> found with note)
  - `test_pr_fmt_escaped_quote_char_literal_does_not_break_the_next_literal` (`'\''` then a literal under `pr_info` -> found with note)
  - `test_literal_call_groups_skip_char_literals` (unit: `')'`, `'\''`, `'\\'`, `'\x41'`, `'('`)
- No existing test changed; none encoded the residual.

## Checks

- P-2b case `dev_err(d, "%c%s", ')', pr_state(x ? LIT : "z"))` in a pr_fmt file: before the edit the grouping gave `pr_state` for LIT (the residual, `found` with the note); now `dev_err` owns LIT and the verdict is `absent`, no note. Pinned by the first new test. Probe of the grouping with the old and new regex confirmed the change.
- `'('` case: `dev_err` with `'('` and nested `pr_state(...)` -> `absent`, which is truthful: the char constant is not a call, so the open `dev_err` owns the literal in real C. The same char under `pr_info` keeps `found` with the note.
- `'\''` case: the literal after the char constant is still seen (`found` with note).
- Real-card stability (`check-kmsg --offline`, before vs after, reports compared with `diff`):
  - the two kernel-log cards (nf-conntrack tcp, nvme), copied into a scratch cards dir: 8 messages, 56 message-tag checks; `.md` and `.json` byte-identical. The 7 `TCP: out of memory` tcp.c rows are still `found` with the strip note.
  - whole deck (`deck/cards`): 140 messages, 974 message-tag checks; `.md` and `.json` byte-identical.
  - The "before" runs were taken before the scanner edit.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`: `Ran 1286 tests in 57.858s` / `OK` (the count includes other lanes' tests; the 4 K-1b tests pass).
- Validate: `python3 -B tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`. No cards changed.

## Limits

- `SOURCE_TOKEN` (the statement splitter used for joining literals, `source_statements`) was not changed, per the scope rule. A char literal `';'` or `'{'` there can still split a statement for the join test. It can only make a join test miss, not pass a wrong call; the deck shows no effect.
- Multi-character constants (`'ab'`) and wide or prefixed char literals (`L'x'`, `u8'x'`) are not matched; the `'` is then ignored as before.
- A char literal with more than four escape characters (`'\uXXXX'`, `'\777'` is fine at 3) is not matched and falls back to the old behaviour.
- The pre-existing limits of P-FX (an open call across a directive end, `;` inside an open argument list clears the call) stand.

STATUS: DONE
cost: in=60000 out=5000 (estimate)

# CK-1: check-kmsg COMMAND_STARTS (stress-ng, valgrind) + the two K-1b limits

## Changes

### 1. COMMAND_STARTS (entry 44 b): already in HEAD, verified, no edit

- `tools/check-kmsg` line 71 already holds `"stress-ng", "valgrind"` in `COMMAND_STARTS`
  (commit 1678a06, N14-K, "FIX 2"). The entry-44 (b) sentence is stale: it was written
  before that lane ran. This lane changed nothing for it and re-proved the before/after.
- The 4 records, from `dev/logs/kmsg-check-n13-2026-12-14.json` (before, 143 messages,
  1001 checks): each has `source: null`, 7 checks (v4.18, v5.14, v6.12, v6.4, v6.1,
  v5.15, v6.8), every one `not-checkable`, detail "no source mapping; add the message
  family to tools/kmsg-check/sources.txt":

  | Card | Quote | Before | After |
  | - | - | - | - |
  | stress-ng-load-generation-and-safety-limits | `stress-ng --cpu <N> --timeout <T>` | 7 x not-checkable, unmapped | no record |
  | stress-ng-load-generation-and-safety-limits | `stress-ng --vm <N> --vm-bytes <SIZE> --timeout <T>` | 7 x not-checkable, unmapped | no record |
  | stress-ng-load-generation-and-safety-limits | `stress-ng --hdd <N> --temp-path <DIR> --timeout <T>` | 7 x not-checkable, unmapped | no record |
  | valgrind-memcheck-report-decode | `valgrind -q --leak-check=full --track-origins=yes --error-exitcode=9 ./<BIN>` | 7 x not-checkable, unmapped | no record |

- What "after" actually is, and a wording correction to the task: the two names are
  command starts, so `is_message` (and `span_is_message` for log topics) returns False and
  the span is not a candidate at all. Nothing maps these rows to a tool name in the
  report; they are simply no longer records. That is the fix the N9 review asked for
  (noise removal), and it matches N14-K. Confirmed at HEAD by the baseline run below and
  by `test_the_four_command_records_are_not_message_candidates`.

### 2. Limit (a), the `';'` statement split: fixed in the splitter

- `tools/check-kmsg`: the character-literal pattern now lives in one constant,
  `CHAR_LITERAL`, placed before `CALL_OR_LITERAL`, and `SOURCE_TOKEN` gained
  `|= CHAR_LITERAL` between the comment alternatives and `[;{}]`. A `;`, `{` or `}` inside
  a character literal is part of that one token, so `source_statements` no longer ends a
  statement there. `source_statements`'s docstring says so.
- Effect on the word-window path: a `%s` slot of a format literal is filled only from
  literals of the same statement (`statement_candidates`). With the old splitter, a `;`
  character literal between the format literal and its string argument cut the statement
  in two, so the fill was lost and the quote stayed `absent`. Pinned by
  `test_char_literal_semicolon_keeps_the_fill_in_one_statement` (stub: before `absent`,
  now `found-words` with "filled in").
- What it still cannot see, logged as asked:
  - a character literal with more than four characters after the opening quote
    (`'abcdef'`), or an empty `''`, is not matched, so a `;` inside it still splits a
    statement as before;
  - a character literal with more than four characters after a backslash
    (`'\uXXXX'`) is not matched (unchanged from K-1b);
  - the existing gap rule stands: a character literal sitting *between* two string
    literals is not whitespace, so those two are not joined. In C a character literal
    between two string literals is not a concatenation, so no real join is lost; it can
    only keep the join test from inventing one;
  - `literal_call_groups` still gives a bare-typed `'` (no literal match) the old
    treatment; only the forms `CHAR_LITERAL` matches are consumed.

### 3. Limit (b), prefixed and multi-character literals: fixed in `CALL_OR_LITERAL`

- `CHAR_LITERAL` has two branches: one character (an escape of up to four characters, or
  any single character) and two to four characters, each with an optional `u8` / `L` / `U`
  prefix. `CALL_OR_LITERAL` uses it in place of the old single-character alternative.
- Correction to K-1b's Limits line: an unprefixed single-character literal was already
  consumed, and so was the quoted part of a prefixed one (`L'x'` matched at the `'`).
  The real gap was the multi-character form: in `L')x'` the `)` inside the constant was
  tokenised as a bare paren and popped the open call, so the following literal was owned
  by `helper` instead of `pr_info` (false `absent`). Now one token, no paren.
- Still not matched: five or more characters (`'abcdef'`), empty `''`, and the
  four-escape limit above. Those keep the old behaviour.
- Amendment 2026-12-22, CK-1b: the five-or-more-character residual can fail towards false-FOUND, not false-absent, because an un-consumed `)` pops the open call and the next literal under another `pr_*` call is then stripped (same at HEAD, a pre-existing scanner property); and the two-to-four branch was tightened by CK-1b so that a whitespace body (`''` then ` , ` then a quote) is no longer read as a literal.

### 4. Tests added (`tools/test_kmsg.py`, section "CK-1", after the N14 tests)

- `test_the_four_command_records_are_not_message_candidates` (the 4 real-card rows:
  no candidates now; with the two names removed from `COMMAND_STARTS` each is a message,
  i.e. the old unmapped noise)
- `test_char_literal_semicolon_does_not_split_a_statement` (`';'`, `'{'` do not split;
  a real `;` still splits)
- `test_char_literal_semicolon_keeps_the_fill_in_one_statement` (one statement, fill made,
  `found-words`; the same two literals in two real statements stay `absent`)
- `test_prefixed_and_multi_character_literals_are_consumed` (`L'x'`, `U'y'`, `u8'z'`,
  `')x'`, `L')x'`, `u8')x'`; five characters stay unmatched)
- `test_prefixed_multichar_literal_keeps_the_pr_fmt_call` (P-2b shape under `pr_info`:
  before `absent`, now `found` with the strip note, for the prefixed and the plain form)

Mutation check: with the old `SOURCE_TOKEN` restored, the two splitter tests fail; with the
old `CALL_OR_LITERAL` restored, the two literal tests fail; the 4-record test fails if the
two names leave `COMMAND_STARTS`. No existing test changed; the K-1b tests pass unchanged.

## Checks

Whole-deck offline run at HEAD before the edit (`--offline --fixtures --out
/tmp/opencode/CK1/base`, scratch, deleted) and after (`.../new`): both 140 messages, 974
message-tag checks, 80 fixture lines, 362 fixture checks.

Delta set, record-level diff of the two JSON reports (keyed by card id plus quote):
**empty**. No record added, removed or changed; `releases` equal; `fixtures` equal; the
`.md` reports are byte-identical (same date). Per-result counts unchanged (found 450,
found-words 123, changed 56, absent 46, not-checkable 279, unchecked 20). So the two
scanner changes move no real card, and the 4 stress-ng/valgrind records are already gone
from HEAD (N14-K), which the baseline shows.

Real-card stability is therefore already covered above: nothing in `deck/cards` or
`deck/eval/logs` changed its verdict.

Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"
2>&1 | tail -3`:

```
Ran 1303 tests in 60.389s

OK
```

(the count includes the concurrent FX and RM lanes' tests and my 5).

Validate: `python3 -B tools/validate.py 2>&1 | tail -1`:
`213 cards, 24 skills: 0 errors, 0 warnings`.

Only `tools/check-kmsg` and `tools/test_kmsg.py` were edited; the FX (eval expect files)
and RM (`tools/levelc`, `tools/test_levelc.py`, levelc review artifacts) changes in
`git status` are other lanes'.

STATUS: DONE
cost: in=95000 out=9000 (estimate)

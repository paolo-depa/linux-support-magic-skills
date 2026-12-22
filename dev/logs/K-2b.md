# K-2b: fresh review of K-1b (C char-literal tokenization)

## Verdict
`approved` - the one `CALL_OR_LITERAL` alternative is correct on every stub case, never yields a false `found`, and the diff is purely additive.

## Checks
- Pattern `'(?:\\[^\n]{1,4}?|[^'\\\n])'`: the plain branch excludes `\n`, and the escaped branch uses `[^\n]`, so a char literal cannot reach the next line. It also consumes `'"'`, which used to open a string.
- Stubs under /tmp/opencode (net/ipv4/tcp.c, `pr_fmt "TCP: "`, claim `TCP: out of memory -- consider tuning tcp_mem`), driven through `pick_source` + `check_message` (expected / actual; note = the `pr_fmt prefix ... stripped` text):
  - P-2b exact `dev_err(d, "%c%s", ')', pr_state(x ? LIT : "z"))`: absent / absent, no note.
  - `dev_err(d, "%c%s", '(', pr_state(...LIT...))`: absent / absent, no note.
  - `pr_info("%c%s", '(', helper(x ? LIT : "z"))`: found / found, note.
  - `pr_info("%c%s", '\'', LIT)`: found / found, note. Also `')'` and `'\n'` before LIT under pr_info: found, note.
  - Char literal at end of line (`char c = 'x';` then `pr_err(LIT)` on the next line): found / found, note, so the next line's code is not swallowed. `int c = ')'` newline `dev_err(d, LIT)`: absent / absent, no note.
  - Unterminated `'` at end of line (`int c = '` newline call): the `'` is ignored and the next line is scanned normally. `pr_info(LIT)` gives found, `dev_err(d, LIT)` gives absent, both with the right owner. Unterminated `'\` at EOL, then `dev_err`: absent. Unterminated `'` inside `dev_err(` args, then `pr_state(LIT)`: absent. Nothing was swallowed, so judged safe.
  - `';'` in a statement: `if (c == ';') dev_err(d, "%s", pr_state(x ? LIT : "z"))`: absent / absent. `dev_err(d, "%c%s", ';', pr_state(LIT))`: absent. `pr_info("%c%s", ';', LIT)`: found, note, the true owner. The tracker consumes `';'` whole, so no spurious clear of the stack.
- The two limits:
  - SOURCE_TOKEN `';'` split: `source_statements` only feeds `find_words` (found-words), and only splits a statement into fragments. A fragment holds a subset of the literals in the original order, so it can only miss a match. The pr_fmt strip is decided by `pr_call_site`, which reads only `literal_call_groups`, where `';'` is now a token. Fails safe to false-ABSENT.
  - Multi-char or prefixed char literals: `L"'"` is an ordinary string and is matched. `U')'` and `L'x'` match as `')'`/`'x'` after the prefix identifier. `'ab'` leaves `'` ignored, which is the old behaviour. A miss can only leave a stray paren or quote in the tracker, which is the pre-existing P-FX class. Cases `L"'"` and `U')'` under `dev_err`: absent / absent.
- Additive diff: `git diff tools/test_kmsg.py` is 51 insertions and 0 deletions, and `tools/check-kmsg` has 1 added alternative plus comment lines. No existing test changed.
- 4 new tests (P-2b case, `'('` under `dev_err` and `pr_info`, `'\''` then literal, the `literal_call_groups` unit test) pin the behaviour; they are in the suite below.
- Stability, `--offline` on copies of the nf-conntrack tcp and nvme-timeout cards (8 messages, 56 checks), HEAD scanner vs working-tree scanner: `.md` (modulo the header) and `.json` identical. The 7 `TCP: out of memory ...` rows (v4.18, v5.14, v6.12, v6.4, v6.1, v5.15, v6.8) are all `found` with `pr_fmt prefix 'TCP: ' stripped before the check`. Extra: `literal_call_groups` old vs new over all 596 cached source files: 0 differ.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`: `Ran 1292 tests` / `OK`. One earlier run had 4 failures that did not reproduce; they are in the M lane's moving files, not test_kmsg (`python3 -m unittest tools/test_kmsg.py`: 74 tests OK).
- Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: the K lane's files are tools/check-kmsg, tools/test_kmsg.py, dev/logs/K-1b.md and this log. Everything else (deck/cards/debug-artifacts, deck/index.jsonl, skills references, tools/check-man, test_check_man_*) is the M lane's and was not touched.

## Fixes applied
None.

## Observations
- `';'` / `'{'` in SOURCE_TOKEN still split statements for the join test: only a false-absent direction, accepted.
- Multi-char and more-than-4-escape char literals are unmatched: old behaviour, accepted.
- The escaped branch allows up to 4 chars after `\`. A stray `'\` in real code with a `'` within 4 chars could swallow a few tokens, but this needs invalid C. No new risk found.

STATUS: DONE
cost: in=60000 out=6000 (estimate)
- Push done 2026-12-22 at the human's request: 7b63c3a..1dde78f  main -> main.

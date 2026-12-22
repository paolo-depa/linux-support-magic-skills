# CK-2b: re-review of CK-1 + CK-1b after the CK-2 rejection

## Verdict

`rejected` - both CK-2 items are closed, but the combined `CHAR_UNIT` has a NEW false `found` that HEAD does not have: an escape followed by `, '` (`'\n', ')'`) is read as one 6-character literal. Per the task rule no patch was made.

## Checks

- Method: stubs driven through `literal_call_groups`, `source_statements` and the verdict path (`check_tcp_call`), HEAD (`git show HEAD:tools/check-kmsg`) against the working tree, all under /tmp/opencode (deleted).
- Rejection item 1, the regression `dev_err(d, "%c%s", '' , ')', pr_state(x ? LIT : "z"))`: groups `[[dev_err,%c%s],[dev_err,z]]` (= HEAD); verdict `absent`, no strip note. Closed. `' , '` and `' '` as arguments: same groups as HEAD, `absent`. Closed.
- Rejection item 1b, splitter `f("a" '' ; 'x' "b"); g("c");` -> `[[a],[b],[c]]` (= HEAD); `'' { 'x'`, `' ; '` the same. A real `';'`/`'{'` literal -> `[[a,b],[c]]` (the CK-1 gain; HEAD splits). `f("a" ';' "b")` -> one statement `[[a,b]]`. Closed.
- Rejection item 2, `'ab)cd'`: still false-`found` (verdict `found` with the pr_fmt strip note; groups `[..,[pr_state,z]]`), identical to HEAD. The amendment (CK-1.md line 67) says "can fail towards false-FOUND, not false-absent ... same at HEAD, a pre-existing scanner property". Closed as a recorded, pre-existing residual.
- Pin set, NOW vs HEAD (groups): `')'`, `'('`, `'x'`, `L'x'`, `U'x'`, `u8'x'` unchanged; `')x'`, `'ab)c'`, `L')x'`, `'a\tb)'` improve (HEAD `[None,a]`, now `[f,a]`); `'a\tb'` unchanged; P-2b source `absent`, no note; EOL cases (`x = '\nf("a"); g("b");`, `c = '(\n g("a");`, `x = 'a\nf("a" "b");`) identical to HEAD, next line intact; `\'` unchanged.
- New residuals, directions:
  - `''`, `' '`, `' , '` (whitespace body, empty): no longer a literal, so not consumed. They hold no paren or `;` by construction; the quote is not a token in either scanner, so the token stream equals HEAD's. Splitter: a real `;` after them still splits (HEAD behaviour). Direction: none. Safe.
  - 5 units: `'abcd)'` / `'ab)cd'` -> false-`found` under `pr_state(`, same as HEAD (pre-existing). `f('abcde)', "a")` -> `[None,a]`, same as HEAD. `'a b)'` the same.
  - `'\u0029'` (backslash + 5): single branch fails, the 2-4 branch splits it (`\u002` + `9`), consumed whole: `absent` (= HEAD, which ended `absent` by luck). `'\u0029)'` -> `absent` (HEAD: false-found; improvement). `'\U0001F600)'` (backslash + 9): not matched, HEAD behaviour, false-found.
- **NEW false-found, not at HEAD (the reason for the rejection).** `CHAR_UNIT` has `\\[^\n]{1,4}` greedy; HEAD had the lazy `{1,4}?`. Greedy lets an escape unit eat the closing quote and the following `, ` and stop at the NEXT literal's opening quote. Tokens of `f('\n', ')', "a")`: HEAD `'\n'`, `')'`, `"a"`; now `'\n', '` (one token), bare `)`, `"a"`.
  - `dev_err(d, "%c%s", '\n', ')', pr_state(x ? "out of memory -- consider tuning tcp_mem\n" : "z"));` -> HEAD groups `[[dev_err,..],[dev_err,z]]` (`absent`); now `[[dev_err,..],[pr_state,z]]` and the verdict is **`found` with the strip note** (run through `check_tcp_call`, offline). Also with `'\n',')'` (no space). This is the P-2b shape with an escape character argument, plausible C.
  - `f('\n', ';', "a"); g("b");` and `f('\n',')', "a")`: HEAD `[f,a]`, now `[None,a]` (the bare `)` pops `f`; false-absent, same family). The splitter is unaffected in these (`[[a],[b],[q]]`).
  - Cause is shared by both branches (single and 2-4 units), so it is part of the CK-1 + CK-1b combined state; CK-1b's claim "a match can only end at the first unescaped quote" is wrong for escape units, because the escape's 1-4 trailing characters may contain quotes.
  - Check of a repair (NOT applied): make the escape lazy, `CHAR_UNIT = r"(?:\\[^\n]{1,4}?|[^'\\\n\s])"`. In a /tmp copy this restores HEAD's tokens for all the above stubs (`'\n'`, `')'` separate) and `tools/test_kmsg.py` passes (82 tests, OK). A test for `'\n', ')'` is still needed. This is the owner's decision (and a re-review), so left alone.
- Amendment: CK-1.md line 67 is one dated line after the Limits bullet and reads correctly (false-FOUND direction, pre-existing, whitespace body). `git diff dev/logs/CK-1.md` is empty because CK-1.md is untracked (`??`), so "one line added, rest untouched" cannot be shown by git; the surrounding lines 56-66 read as one coherent log.
- Tests: CK-1b's 3 names present: `test_whitespace_is_not_a_character_constant_body`, `test_whitespace_body_quotes_hide_no_argument_and_split_no_statement`, `test_multi_character_literal_with_an_escape_component_is_consumed`; the CK-1 5 and K-1b's 4 pass (diff is additive). Mutation in a /tmp copy: `\s` put back into the excluded class -> both whitespace tests FAIL (2 failures of 82). The escape-greed case is not pinned by any test.
- Stability: `--offline --fixtures deck/eval/logs`: `140 messages, 974 message-tag checks`, `80 fixture lines, 362 fixture checks`; `.json` and `.md` byte-identical to the HEAD tool's output (`cmp`, `.md` md5 `a532d8ad...`). No real-card result moves, so the new false-found is a stub-only exposure today.
- Suite: `Ran 1306 tests ... OK`. Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: `git status --short`: CK lane = tools/check-kmsg, tools/test_kmsg.py (M), dev/logs/CK-1.md, CK-1b.md, CK-2.md (new). Other changes are FX (8 expect.json, FX logs), RM (tools/levelc, test_levelc, levelc-2026-12-22*, L-1, RM-*), DH, RB/TM (decisions*). The FX paths are still shown as modified (not committed yet); not mine.

## Fixes applied

None (new false-found vs HEAD: not patched, by rule). Suggested owner fix: lazy escape `{1,4}?` in `CHAR_UNIT` plus a test pinning `dev_err(d, "%c%s", '\n', ')', pr_state(...))` -> `absent`, `f('\n', ';', "a")` -> `[[f,a]]`, and a statement/group check that `'\n', '` is never one token.

STATUS: DONE
cost: in=110000 out=7000 (estimate)

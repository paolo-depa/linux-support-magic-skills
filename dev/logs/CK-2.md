# CK-2: fresh review of CK-1 (char-literal limits closed)

## Verdict

`rejected` - two stub cases give a false `found` (the false-positive direction); per the task rule no patch was made and the case is escalated as BLOCKED. Everything else checks out.

## Checks

- N14 claim: `git show 1678a06 --stat` is "N14-K: check-kmsg B8 user-space tool label and COMMAND_STARTS names" (tools/check-kmsg +33, tools/test_kmsg.py +27). `git show 1678a06:tools/check-kmsg` holds `"stress-ng", "valgrind",` in `COMMAND_STARTS` (line 71), same as the working tree. The 4-record finding in entry 44 (b) is stale: true.
- Stubs (tcp.c with the P-2b shape `<outer>(d, "%c%s", <CH>, helper-or-pr_state(x ? LIT : "z"))`, `--offline`, HEAD vs working tree):
  - `';'`: `f("a", ';', "b"); g("c");` -> `[[a,b],[c]]` (HEAD: three statements). `'{'`/`'\''` likewise; `f("a"); g('\'', "c"); h("d");` -> `[[a],[c],[d]]` (next statement intact). A real `;` still splits. A char literal between two string literals: `f("a" ';' "b")` -> `[[a,b]]`, two literals, not joined.
  - `'x'`, `')'`, `'('`, `L'x'`, `U'x'`, `u8'x'`: `dev_err` -> `absent`, `pr_info` -> `found` with the strip note; unchanged vs HEAD.
  - `')x'`, `'ab)c'`, `'a)bc'`, `L')x'` (4 chars or fewer): `pr_info` HEAD false-`absent` -> now `found` with note (correct); `dev_err(... pr_state(LIT))` HEAD false-`found` -> now `absent` (correct). The enclosing-call decision is right now.
  - P-2b exact source `dev_err(d, "%c%s", ')', pr_state(x ? LIT : "z"))`: `absent`, no note. No regression.
  - EOL: `x = 'a\nf("a" "b");` -> `[[ab]]`; `x = '\nf("a"); g("b");` -> `[[a],[b]]`; `c = '(\n g("a");` -> `[[a]]`. The pattern excludes `\n` in every class (`[^'\\\n]`, `\\[^\n]`); a literal at EOL does not swallow the next line. An unterminated `'` at EOL is simply not a token (old behaviour), safe.
- Residuals (the fail-safe direction):
  - 5 chars with a `)` inside and the next literal under another `pr_*` call: `dev_err(d, "%c%s", 'ab)cd', pr_state(x ? LIT : "z"))` -> **`found` with the strip note (false-found)**. Same at HEAD (not a regression; 5+ chars were never matched), but it contradicts the "fails towards false-absent" claim. With `helper(` instead of `pr_state(` it is `absent`.
  - `''`: alone, `absent` (safe). **New regression vs HEAD**: `dev_err(d, "%c%s", '' , ')', pr_state(x ? LIT : "z"))` HEAD `absent`, now `found` with note. Cause: the new 2-4 char branch pairs the second apostrophe of `''` with the next one (`' , '` read as a 3-char literal), leaving `)` bare. `''` is invalid C, so this is contrived.
  - `'\u0029'`-style (4+ escape chars): `absent` in the stub (safe).
  - Not-joined case: only prevents inventing a join (safe).
- Mutations (copy of the tree in /tmp, deleted): removing `CHAR_LITERAL` from `SOURCE_TOKEN` fails `test_char_literal_semicolon_does_not_split_a_statement` and `..._keeps_the_fill_in_one_statement`; changing `{2,4}` to `{9,9}` fails `test_prefixed_and_multi_character_literals_are_consumed` and `test_prefixed_multichar_literal_keeps_the_pr_fmt_call`. K-1b's 4 tests pass; the diff is additive.
- Stability: whole-deck `--offline --fixtures deck/eval/logs` with HEAD check-kmsg (copy under /tmp, symlinked dev/deck) vs working tree: both 140 messages, 974 checks, 80 fixture lines, 362 fixture checks; `.json` and `.md` byte-identical (delta empty). The 7 `TCP: out of memory` tcp.c rows are `found` with the pr_fmt note.
- Suite: `Ran 1303 tests ... OK`. Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: `git status --short`: CK lane = tools/check-kmsg, tools/test_kmsg.py, dev/logs/CK-1.md, dev/logs/CK-2.md. Others classify: FX (8 expect.json, FX-1/FX-2), RM (tools/levelc, tools/test_levelc.py, levelc-2026-12-22* files, L-1.md, RM-1/RM-2), DH (DH-1 and the dev/ docs), RB/TM (decisions.md, decisions-archive.md, RB-4, RB-5). Nothing unclassifiable.

## Fixes applied

None (a false-found case is not to be patched in this task). Suggested follow-up for the owner: make the 2-4 char branch require that the literal body contains no `'`-adjacent mispair risk, or drop the multi-char branch for bodies that are all whitespace/punctuation; and log the 5+ char false-found in the CK-1 limits instead of "keeps the old behaviour" (the old behaviour is false-found, not false-absent).

STATUS: DONE
cost: in=90000 out=6000 (estimate)

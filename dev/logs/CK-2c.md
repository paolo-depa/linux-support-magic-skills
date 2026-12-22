# CK-2c: final re-review of the CK char-literal work (after CK-1c)

## Verdict

`approved` - the CK-2b rejection is closed (lazy escape restores HEAD's grouping on all three stubs), my extra boundary probes match HEAD or improve on it, nothing fails towards a new false-FOUND.

## Checks

- Method: HEAD tool, working-tree tool and a greedy-mutated copy loaded as modules under /tmp/opencode (deleted), driven through `literal_call_groups` and `source_statements`; verdict-path effect read from the groups (the `pr_state` outer call is what flips `absent` to `found` + strip note).
- CK-2b stubs, re-driven (HEAD / now / greedy):
  - `dev_err(d, "%c%s", '\n', ')', pr_state(x ? LIT : "z"))`: HEAD `[[dev_err,%c%s],[dev_err,z]]`, now identical, greedy `[..,[pr_state,z]]` (the rejected false-found). Closed -> `absent`, no note.
  - `'\n',')'` (no space): the same three results. Closed.
  - `f('\n', ';', "a"); g("b");`: groups `[[f,a],[g,b]]` = HEAD (greedy `[None,a]`); statements `[[a],[b]]`, the `;` still splits. `f('\n', ';', "a")` -> `[[f,a]]`. Closed.
- Boundary probes (all in `f(..., "a"); g("b");`; HEAD = now unless stated):
  - `'\\''` (backslash, backslash, quote, quote): `[[f,a],[g,b]]`, statements `[[a],[b]]`. Same as HEAD. Safe.
  - `'\\'` (backslash char literal): `[[f,a],[g,b]]`. Same as HEAD (the lazy escape takes `\\`, the next quote closes). Safe. `'\\', ')'` -> `[[f,a],[g,b]]` = HEAD (greedy: `[None,a]`).
  - `'\n\n'` (two escape units): consumed whole, `[[f,a],[g,b]]`. Same as HEAD. `'\n\n)'` the same.
  - backslash at EOL: `x = '\` newline `f("a"); g("b");` -> `[[f,a],[g,b]]`, statements `[[a],[b]]`; and `x = '\` newline `(` newline `g("a"); h("b");` -> `[[g,a],[h,b]]`. The escape part excludes newline, next line intact, = HEAD.
  - `'\''`, `'"'`, `'\"'`: groups `[[f,a],[g,b]]`. For `'"'` and `'\"'` the statement scanner IMPROVES on HEAD (HEAD `[["', ", "); g("]]`, a stray-quote pairing; now `[[a],[b]]`). Direction: improvement, none worse.
- Diff union (`git diff --stat`: tools/check-kmsg 36 lines, tools/test_kmsg.py 167 insertions): check-kmsg = the `CHAR_UNIT`/`CHAR_LITERAL` constants with comment (lazy escape, whitespace excluded), `CHAR_LITERAL` replacing the inline char class in `CALL_OR_LITERAL` plus its comment, `CHAR_LITERAL` added to `SOURCE_TOKEN` plus comment and the docstring sentence in `source_statements`. Nothing else; `source_statements` needs no code change because a char token is neither a string nor `;{}`, so it is skipped and only widens the gap.
- Tests: `git diff tools/test_kmsg.py` is purely additive (167 insertions, no deletion; 10 new test functions, including CK-1b's 3 and CK-1c's 2). Mutation in a /tmp copy: greedy `{1,4}` restored -> exactly the 2 CK-1c tests FAIL (`test_escape_then_quote_char_literals_are_not_one_token`, `test_escape_before_a_semicolon_keeps_the_call_and_the_split`); everything else in test_kmsg.py passes.
- Stability: `tools/check-kmsg --offline --fixtures deck/eval/logs`: `140 messages, 974 message-tag checks`, `80 fixture lines, 362 fixture checks`, found 450 / found-words 123 / changed 56 / absent 46 / not-checkable 279 / unchecked 20; `.md` md5 `a532d8ad97417eadf66b0422ddad42e2` (matches).
- Suite: `Ran 1308 tests ... OK`. Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: `git status --short`: CK lane = tools/check-kmsg, tools/test_kmsg.py (M), dev/logs/CK-1.md, CK-1b.md, CK-1c.md, CK-2.md, CK-2b.md (untracked) + this log; the other changes (decisions*, L-1, levelc*, test_levelc, DH/RB/RM/TM logs) belong to other lanes. No generated artifact or __pycache__ left in the repo.
- Residuals (recorded, not defects): 5+ unit literals (`'ab)cd'`) false-found as at HEAD; `\U0001F600)` escapes longer than 4 not matched (HEAD behaviour).

## Fixes applied

None.

STATUS: DONE
cost: in=60000 out=5000 (estimate)
- Push done 2026-12-22 at the human's request: 163f9aa..f9e9ef8  main -> main.

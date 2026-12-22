# CK-1c: lazy escape quantifier in CHAR_UNIT (CK-2b rejection)

## Changes

### The pattern

- `CHAR_UNIT` has exactly one definition site, `tools/check-kmsg` line 126 (before the
  edit line 124); both use sites share it: `CHAR_LITERAL` uses it twice (single-component
  branch and the `{2,4}` branch), and `CHAR_LITERAL` is what `CALL_OR_LITERAL` and
  `SOURCE_TOKEN` embed. Nothing was inlined twice, so one character fixed both scanners.
- Before: `CHAR_UNIT = r"(?:\\[^\n]{1,4}|[^'\\\n\s])"`
- After: `CHAR_UNIT = r"(?:\\[^\n]{1,4}?|[^'\\\n\s])"`
- The one-character change is the lazy quantifier on the escape branch. HEAD's own
  pattern (`git show HEAD:tools/check-kmsg`, line 125) had `'(?:\\[^\n]{1,4}?|[^'\\\n])'`,
  i.e. lazy; CK-1b dropped the `?` when it moved the class into `CHAR_UNIT`. The comment
  above the constant gained one sentence: "The escape's quantifier is lazy, so `'\n', ')'`
  is two literals: the escape ends at `n` and the next quote closes the literal instead of
  being swallowed."

### CK-1b.md amendment (verbatim, one line appended to its limits section)

- Amendment 2026-12-22, CK-1c: the escape quantifier was made lazy (`\\[^\n]{1,4}?`); the greedy form swallowed a following quote in the escape-then-quote case (rejected in CK-2b).

### Tests added (`tools/test_kmsg.py`, after the CK-1b tests)

- `test_escape_then_quote_char_literals_are_not_one_token`: the CK-2b pin,
  `dev_err(d, "%c%s", '\n', ')', pr_state(x ? LIT : "z"))` -> groups
  `[["dev_err","%c%s"],["dev_err","z"]]`, verdict `absent`, no `stripped` note; the
  no-space variant `'\n',')'` -> the same groups and verdict (also no note).
- `test_escape_before_a_semicolon_keeps_the_call_and_the_split`: `f('\n', ';', "a")`
  groups as `[["f","a"]]` (the `;` is the splitter, the escape does not take it), and
  `f('\n', ';', "a"); g("b");` gives statements `[["a"],["b"]]`.
- The existing CK-1b escape-component test
  `test_multi_character_literal_with_an_escape_component_is_consumed` (`'a\tb'` /
  `'a\tb)'`) was not touched and passes.

## Checks

- Method: stubs driven through `literal_call_groups`, `source_statements` and the verdict
  path (`check_tcp_call`'s shape: a v6.1 `net/ipv4/tcp.c` stub with `pr_fmt`), three
  module copies under /tmp/opencode (`git show HEAD:tools/check-kmsg`, the pre-edit
  working tree, the post-edit working tree); all under /tmp/opencode, deleted.
- The three CK-2b stubs, before -> after:
  - `dev_err(d, "%c%s", '\n', ')', pr_state(x ? LIT : "z"))`: groups
    `[[dev_err,%c%s],[pr_state,z]]` -> `[[dev_err,%c%s],[dev_err,z]]`; verdict `found`
    with the pr_fmt strip note -> `absent`, no note (= HEAD). Fixed.
  - `dev_err(d, "%c%s", '\n',')', pr_state(x ? LIT : "z"))` (no space): the same
    before/after: groups `[[dev_err,%c%s],[pr_state,z]]` -> `[[dev_err,%c%s],[dev_err,z]]`;
    `found` + note -> `absent`, no note. Fixed.
  - `f('\n', ';', "a")`: groups `[[None,"a"]]` -> `[["f","a"]]` (= HEAD); statements
    `f('\n', ';', "a"); g("b");` -> `[["a"],["b"]]` before and after (`;` still splits).
    Fixed.
- Pin-set re-drive (before -> after; "same" means both, and CK-2b's recorded value):
  - `')'`, `'('`, `'x'`, `L'x'`, `U'x'`, `u8'x'`: `[["f","a"]]` before and after. Same.
  - `')x'`, `'ab)c'`, `L')x'`: `[["f","a"]]` before and after (CK-1's improvement over
    HEAD's `[[None,"a"]]`). Same.
  - `'a\tb'`: `[["f","a"]]`; `'a\tb)'`: `[["f","a"],["g","b"]]`. Same.
  - `'\''`: `[["f","a"]]`. Same.
  - P-2b source `dev_err(d, "%c%s", ')', pr_state(...))`: `absent`, no note. Same.
  - EOL: `x = '\nf("a"); g("b");` -> `[["a"],["b"]]`; `c = '(\n g("a");` -> `[["a"]]`;
    `x = 'a\nf("a" "b");` -> `[["ab"]]`. Same, and identical to HEAD.
  - Whitespace/regression stubs: `dev_err(d, "%c%s", '' , ')', pr_state(...))` groups
    `[[dev_err,%c%s],[dev_err,z]]`, `absent`, no note; `' , '` and `' '` variants the
    same groups. Same; no verdict change.
  - Statement splitter cases: `f("a" '' ; 'x' "b"); g("c");` and the `{` variant ->
    `[["a"],["b"],["c"]]`; `f("a" '' , ';' "b"); g("c");` -> `[["a","b"],["c"]]`;
    `f("a" ';' "b");` -> `[["a","b"]]`. Same.
  - 5-unit residual: `'ab)cd'` groups `[[dev_err,%c%s],[pr_state,z]]` and verdict `found`
    with the note (dev_err + pr_state stub), `absent` with `helper(`; `'abcd)'` and
    `f('abcde)', "a")` and `'a b)'` -> `[[None,"a"]]`. Same, pre-existing.
  - Escapes over four characters: `'\u0029'` -> `[["f","a"]]` and `absent`;
    `'\u0029)'` -> `[["f","a"]]` and `absent` (HEAD was false-`found`, the CK-1
    improvement); `'\U0001F600)'` -> `[[None,"a"],["g","b"]]`, dev_err stub `found` +
    note. Same.
  - Extra variant recorded because it moved: `pr_info("%c%s", '\n', ')', helper(x ? LIT : "z"))`
    was `absent` (greedy) and is now `found` with the note, exactly HEAD's verdict; the
    direction is correct for a `pr_*` outer call and it is not a regression.
  - Net: no CK-2b pin changed; the only before/after moves are the three rejected stubs
    and that `pr_info` variant, all to the HEAD grouping.
- Real-card stability: `python3 -B tools/check-kmsg --offline --fixtures deck/eval/logs`
  (`--out` under /tmp) -> `140 messages, 974 message-tag checks` and
  `80 fixture lines, 362 fixture checks`; per-result counts found 450, found-words 123,
  changed 56, absent 46, not-checkable 279, unchecked 20 (CK-1b's record). Both
  `new.json` and `new.md` are `cmp`-identical to the HEAD tool's run and to the pre-edit
  (greedy) run; `.md` md5 `a532d8ad97417eadf66b0422ddad42e2`, CK-2b's `a532d8ad...`.
- Mutation check: the two new tests run against a /tmp copy with the greedy
  `{1,4}` restored both FAIL (`[None,'a']` vs `['f','a']`, 2 failures of 2).
- Suite: `Ran 1308 tests in 57.460s` / `OK` (1306 before, plus the 2 here; the CK-1b
  escape-component test still passes).
- Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.

STATUS: DONE
cost: in=150000 out=11000 (estimate)

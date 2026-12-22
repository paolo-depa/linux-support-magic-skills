# CK-1b: tighten the multi-char char-literal branch (CK-2 rejection)

## Changes

### The defect

- `CHAR_LITERAL` (shared by `CALL_OR_LITERAL` and `SOURCE_TOKEN`) had a per-character
  class `[^'\\\n]` for the 2-4 character body, which admits whitespace and any
  punctuation. In `dev_err(d, "%c%s", '' , ')', pr_state(x ? LIT : "z"))` the first two
  quotes are `''` (no body, no match), so the scan started one quote later and read the
  body between the second `'` and the `'` that opens `')'`: ` , ` (space, comma, space).
  That bogus 3-character constant left the real `)` bare, it popped `dev_err`, and the
  literal under `pr_state(` was then owned by `pr_state` and stripped: false `found`.
  At HEAD the same source is `absent` (the literal stays with `dev_err`).
- `SOURCE_TOKEN` shares `CHAR_LITERAL`, so it shared the defect: a whitespace body can
  swallow a real `;` or `{`. Measured on CK-1's pattern,
  `f("a" '' ; 'x' "b"); g("c");` gave statements `[["a","b"],["c"]]` (the `;` eaten by the
  pseudo-literal ` ; `, so `"b"` stayed in the first statement and under `f`'s call);
  HEAD and this fix give `[["a"],["b"],["c"]]` and `f` loses `"b"`. Same for `'' { 'x'`.
  So yes: one constant fixes both scanners, and the statement defect was real.

### The content model and the final pattern

One component of a C character constant is an escape sequence (a backslash and 1-4
non-newline characters, which admits `\'`, `\\`, `\n`, `\t`, `\x41` and octal escapes) or
exactly one character that is not a quote, not a backslash and not whitespace. A literal
is one component, or two to four components (the multi-character extension), each with an
optional `u8` / `L` / `U` prefix:

```
CHAR_UNIT    = r"(?:\\[^\n]{1,4}|[^'\\\n\s])"
CHAR_LITERAL = (r"(?:u8|[LuU])?'" + CHAR_UNIT + r"'"
                r"|(?:u8|[LuU])?'" + CHAR_UNIT + r"{2,4}'")
```

- The component model replaces CK-1's per-character class, so a body is now a sequence of
  character-constant characters, not any run of non-quote bytes. Whitespace is what makes
  a quote pair stop being a literal, which is exactly the failing case.
- One class for both branches, not a whitespace-free multi-char branch beside an unchanged
  single-char one: a quote and a whitespace byte are not tokens in either scanner
  (`CALL_OR_LITERAL` keeps string literals, comments, `;{}`, `#`, call names and parens;
  `SOURCE_TOKEN` keeps string literals, comments, char literals and `;{}`), so dropping
  `' '` as a literal changes no token stream. Verified: `f(' \' ', "a");` and
  `f('a b', "a");` group and split identically at HEAD, CK-1 and this fix.
- One content model with one constant (`CHAR_UNIT`) instead of inline classes keeps
  `CALL_OR_LITERAL` and `SOURCE_TOKEN` from drifting apart again.

### What it covers, and what it still cannot see

- Covers: `')'`, `'('`, `'x'`, `'a'`, `','`, escapes `'\''`, `'\\'`, `'\x41'`, `'\t'`,
  prefixed `L'x'`, `U'x'`, `u8'x'`, and the 2-4 component forms `')x'`, `'ab)c'`,
  `L')x'`, `u8')x'`, `'ab'`, `'a,b'`, `'a\tb'`, `'\r\n'`.
- Not matched, and each keeps HEAD's behaviour (the whole 2-4 branch is an addition, so
  "not matched" always means "exactly as before CK-1"):
  - `''` (empty). Safe: it has no body, so it can hide neither a paren nor a `;`.
  - a body with whitespace, e.g. `' , '` or `'a b'`. A `)` inside such a body is still
    bare and can pop a call: `dev_err(d, "%c%s", 'a b)', pr_state(...))` is false
    `found`, identical to HEAD (verified). This is the price of the fix; the direction is
    the pre-existing scanner property, and a whitespace-bearing multi-character constant
    is exotic. I chose it over the false `found` on valid `''` sources CK-2 found.
  - five or more components, e.g. `'abcdef'` or `'ab)cd'`. A `)` inside it can pop a
    call, so a following literal under a `pr_*` call can be stripped: false `found`, same
    at HEAD. This is the residual corrected in the CK-1 wording (see below).
  - an escape longer than four characters does not form one component. `'\uXXXX'` still
    ends up consumed whole, because the 2-4 component branch splits it (`\u00` + `2` +
    `9`), and a match always runs to a real closing quote, so nothing inside leaks;
    `'\U0001F600)'` (escape of 9) does not match and behaves as at HEAD. If such a body
    did not match, the fallback is HEAD's behaviour, which for a `)` inside is
    false-found, not false-absent: the only fail-safe-towards-`absent` case here is that
    no match can ever invent a literal.
- A match can only end at the first unescaped quote after its start, because a component
  never contains a bare `'`; so a literal is never consumed only halfway.

- Amendment 2026-12-22, CK-1c: the escape quantifier was made lazy (`\\[^\n]{1,4}?`); the greedy form swallowed a following quote in the escape-then-quote case (rejected in CK-2b).

### CK-1.md amendment (verbatim, one line added after its Limits bullet)

- Amendment 2026-12-22, CK-1b: the five-or-more-character residual can fail towards false-FOUND, not false-absent, because an un-consumed `)` pops the open call and the next literal under another `pr_*` call is then stripped (same at HEAD, a pre-existing scanner property); and the two-to-four branch was tightened by CK-1b so that a whitespace body (`''` then ` , ` then a quote) is no longer read as a literal.

### Tests added (`tools/test_kmsg.py`, after the CK-1 tests)

- `test_whitespace_is_not_a_character_constant_body`: the CK-2 regression stub, group
  parity with HEAD (`[["dev_err","%c%s"],["dev_err","z"]]`) and the verdict `absent`
  with no `stripped` note. The `pr_info` variant of the same source is `found` with the
  note at HEAD, at CK-1 and now: no verdict change there.
- `test_whitespace_body_quotes_hide_no_argument_and_split_no_statement`: `' , '` between
  two real arguments keeps the second argument on `dev_err`; `'' ; 'x'` and `'' { 'x'`
  still split (`[["a"],["b"],["c"]]`); a real `';'` literal still ends nothing
  (`[["a","b"],["c"]]`).
- `test_multi_character_literal_with_an_escape_component_is_consumed`: `'a\tb'` is one
  token, `'a\tb)'` is consumed whole so the `)` does not pop `f`, and the `pr_info`
  stub with `'a\tb'` is `found` with the pr_fmt strip note.

## Checks

- Regression stub `dev_err(d, "%c%s", '' , ')', pr_state(x ? LIT : "z"))`:
  HEAD `absent` -> CK-1 `found` with the strip note -> now `absent`, detail "neither
  'tcp out of' nor the full quote is in net/ipv4/tcp.c at v6.1", no note. Group parity
  with HEAD byte-for-byte (`dev_err` owns `"z"`); the `pr_info` variant of that source
  is `found` with the note at HEAD, at CK-1 and now, so it never moved.
- Pins still green, verified against HEAD and CK-1 module copies: `')'`, `'('`, `'x'`,
  `L'x'`, `U'x'`, `u8'x'` unchanged in all three; `')x'`, `'ab)c'`, `L')x'` still the
  CK-1 improvement (HEAD `[None,"a"]` -> `[["f","a"]]`), unchanged; the P-2b source
  `dev_err(d, "%c%s", ')', pr_state(x ? LIT : "z"))` absent, no note, in all three; the
  5-character residual `'ab)cd'` identical to HEAD and CK-1 (false `found`, now recorded
  as such).
- Mutation view (CK-1's pattern restored in a /tmp copy): the pinned group list becomes
  `[["dev_err","%c%s"],["pr_state","z"]]` and the pinned statement list becomes
  `[["a","b"],["c"]]`, so the two new whitespace tests catch the defect.
- Whole-deck stability: `python3 -B tools/check-kmsg --offline --fixtures deck/eval/logs`
  (the same invocation as CK-1) -> `140 messages, 974 message-tag checks` and
  `80 fixture lines, 362 fixture checks`; per-result counts identical to CK-1's record
  (found 450, found-words 123, changed 56, absent 46, not-checkable 279, unchecked 20).
  HEAD's `tools/check-kmsg` run from a /tmp copy (dev, deck, skills, tools/kmsg-check
  symlinked) gives `cmp`-identical `new.json` and `new.md` (md5 `0c6896f1...` /
  `a532d8ad...`), so the report equals both HEAD and CK-1's run: no real-card result
  moved.
- Suite: `Ran 1306 tests in 60.572s` / `OK` (1303 before, plus the 3 here).
- Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.

STATUS: DONE
cost: in=120000 out=9000 (estimate)

# P-FX: pr_fmt scanner repair (P-2 rejected cases 1 and 2)

## Changes

The scanner is `literal_call_groups` in `tools/check-kmsg`, which gives each string group of a source file its printing call. Three parts changed, all inside that function's token loop and its helpers:

- Parenthesis tracking. `CALL_OR_LITERAL` now also yields bare `(` and `)` tokens and a directive-start token. A stack holds one entry per open parenthesis: the call name for `name(`, `None` for a bare one. `)` pops. `;`, `{` and `}` clear the stack, as they already cleared the call.
- Outermost call decides. `outer_call(stack)` returns the first (bottom-most) named entry still open. So `dev_err(d, "%s", pr_state(x) ? LIT : "z")` gives LIT the call `dev_err`, and `pr_info("%s", helper(x) ? LIT : "z")` gives it `pr_info`.
- Preprocessor reset. A directive line records the stack depth at its start and its end (`directive_end`, which follows backslash continuations). When the scan passes that end, the entries the directive opened are dropped and the current group is closed. An `#if` inside an open argument list opens nothing that survives, so the enclosing call is kept.

Helpers added: `directive_end`, `outer_call`. `pr_call_site` and `cached_call_groups` are unchanged. The `PR_FMT_CALL` gate and the rest of P-1 are unchanged.

Side effect, checked: a literal after a nested call that has closed (`pr_err(fmt, foo(x), "...")`) now belongs to `pr_err`, not `foo`. That was the old "nested call takes the literal" limitation. The real-card runs show no verdict change.

Tests added to `tools/test_kmsg.py` (7, in a `P-FX` section after the P-1 tests):
- `test_pr_fmt_nested_pr_state_inside_dev_err_is_not_stripped` (P-2 case 1)
- `test_pr_fmt_closed_define_call_does_not_own_the_next_literal` (P-2 case 2, with and without the pr_fmt header)
- `test_pr_fmt_unclosed_define_call_does_not_carry_over` (unclosed `#define` call)
- `test_pr_fmt_positive_controls_stay_found` (`pr_info`, `net_info_ratelimited`)
- `test_pr_fmt_outer_pr_call_owns_a_nested_call_literal` (outer `pr_info` with nested `helper(x)`)
- `test_preprocessor_if_line_does_not_reset_an_open_call` (`#if` inside an open `pr_info` argument list)
- `test_literal_call_groups_outermost_open_call_decides` (unit: the grouping rule)

The 6 P-1 tests are unchanged. Against the pre-fix `check-kmsg`, 5 of the new tests fail (the two P-2 cases, the unclosed define, the nested outer-pr case, and the grouping unit test); the two positive controls and the `#if` test pass on both, as intended.

## Checks

- P-2 case 1 (`dev_err(dev, "%s", pr_state(x) ? "out of memory -- consider tuning tcp_mem\n" : "z");` in a `pr_fmt("TCP: ")` file): now `absent`, no strip note. Test `test_pr_fmt_nested_pr_state_inside_dev_err_is_not_stripped`.
- P-2 case 2 (`#define LOG() pr_err(fmt)` then `static const char *m = "out of memory -- consider tuning tcp_mem\n";`): now `absent`, no strip note, with and without the pr_fmt header. Test `test_pr_fmt_closed_define_call_does_not_own_the_next_literal`.
- Positive controls: `pr_info(...)` and `net_info_ratelimited(...)` in a pr_fmt file: `found` with the strip note. Nested outer `pr_info("%s", helper(x) ? LIT : "z")`: `found` with the note. `#if` inside an open `pr_info`: `found` with the note.
- Real-card stability (`check-kmsg --offline`, copies of the four cards in a scratch dir: nf-conntrack-table-full-and-tcp-memory-lines, martian-source-and-reverse-path-drops, pcie-aer-error-report-lines, nvme-timeout-and-reset-lines): the report is byte-identical to the pre-fix run (98 message-tag checks; the 7 tcp.c rows still `found` with the note).
- Whole deck (`check-kmsg --offline`, 140 messages, 974 message-tag checks): the report is byte-identical to the pre-fix run.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`: `Ran 1239 tests in 55.786s` / `OK` (1232 before plus the 7 new).
- Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.

## Limits

- Directive handling covers `#define` and `#if`-style lines by position only. A `/* */` comment that spans a directive end is not handled.
- A `;` or `{` inside an open argument list (a statement expression, a `for` header) clears the outer call. That is the old boundary behaviour, unchanged; it fails safe (absent).

STATUS: DONE
cost: in=90000 out=9000 (estimate)

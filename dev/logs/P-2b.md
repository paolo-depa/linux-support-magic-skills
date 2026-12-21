# P-2b: re-review of P-FX (pr_fmt scanner repair)

## Verdict

`approved` - both P-2 rejected cases are now `absent` with no strip note, the new paren/preprocessor surface behaves as expected, and nothing regressed. One extra contrived probe of mine (char literal `')'`) still gives a false `found`; it is not a regression and is listed under Observations for the orchestrator.

## Checks

Sources under /tmp/opencode (deleted), net/ipv4/tcp.c with `#define pr_fmt(fmt) "TCP: " fmt`, claim `TCP: out of memory -- consider tuning tcp_mem`, driven through `pick_source` + `check_message`. Expected / actual (note = the `pr_fmt prefix ... stripped` text in the detail):

- P-2 case 1, `dev_err(dev, "%s", pr_state(x) ? LIT : "z");`: absent / absent, no note.
- P-2 case 2, `#define LOG() pr_err(fmt)` then `static const char *m = LIT;`: absent / absent, no note (also without the pr_fmt header).
- Unclosed paren across lines:
  - `foo(a,\n b;\n const char *m = LIT;` (the `;` closes the statement): absent / absent. The `;` clears the stack.
  - `pr_err(a,\n b\n const char *m = LIT;` (no `)` and no `;`, not valid C): found with note. The open `pr_err` owns the next line's literal, as a real multi-line call would. This is the intended reading of an open call; real code cannot reach this shape, so judged safe.
- Nested, outer `net_info_ratelimited("%s", pr_err(a) ? LIT : "z")`: found / found, note. Also `net_info_ratelimited("%s", pr_err(a), LIT)`: found / found, note. Reverse, `dev_err(d, pr_err(LIT))`: absent / absent, no note (outer decides).
- `#define` bodies:
  - closed `pr_err(fmt)` then a literal on the same line: absent / absent.
  - closed `pr_err(fmt)` on a define line, literal on the next line: absent / absent.
  - define with a backslash continuation, literal after: absent / absent.
  - unclosed `#define LOG pr_err(` then a literal: absent / absent.
  - unrelated `#define X(a) foo(a)` before a real `pr_err(LIT)`: found / found, note.
- Parens inside strings and comments:
  - `pr_info("foo ((( %s", "a)))", LIT)`: found / found, note.
  - `pr_info(")", LIT)`: found / found, note.
  - `dev_err(d, "))) (", LIT)`: absent / absent.
  - `foo("("); pr_err("a");` then a bare literal: absent / absent (no leak).
  - `pr_info(/* ) ) */ LIT)`: found / found, note.
  - Strings and comments are matched before the bare `(` and `)` alternatives, so the tracker never counts them.
- `#if` kept: `pr_info("%s",\n#if D\n n,\n#endif\n LIT)`: found / found, note. `#ifdef A ... "%s", ( ... #else ... "%s", ( ... #endif LIT))`: found / found, note.
- Tests: the 6 P-1 tests and 7 P-FX tests are in the full suite: `Ran 1239 tests in 55.347s` / `OK`.
- tcp card: `check-kmsg --offline` on a copy of nf-conntrack-table-full-and-tcp-memory-lines (report to /tmp/opencode): 2 messages, 14 checks; the 7 `TCP: out of memory ...` rows (v4.18, v5.14, v6.12, v6.4, v6.1, v5.15, v6.8) are all `found` with `pr_fmt prefix 'TCP: ' stripped before the check; net/ipv4/tcp.c at <tag>`.
- Scope: `git status --short` shows the P-lane files tools/check-kmsg, tools/test_kmsg.py, dev/logs/P-1.md, P-2.md, P-FX.md; everything else (deck/cards/debug-artifacts, deck/index.jsonl, skill references, dev/skill-map.md, skills/user-core-analysis, tools/check-man, tools/man-check/packages.txt, tools/test_check_man_subhelp.py, dev/logs/CM-*, MR-1) belongs to other lanes and was not touched.
- Validate: `213 cards, 24 skills: 0 errors, 0 warnings`.

## Fixes applied

None.

## Observations

- Residual false `found` (my own probe, outside the listed cases, not a regression): the tracker does not tokenize C character literals, so a `')'` char argument pops the open call early. `dev_err(d, "%c%s", ')', pr_state(x ? LIT : "z"))` gives `found` with the note (expected `absent`). Needs a char literal as an argument of a non-pr call AND a nested pr_* call enclosing the literal; the pre-fix scanner gave `found` for the same source too, so the repair only narrowed the class. Checked, not applied: adding the alternative `'(?:\\.|[^'\\\n])'` to `CALL_OR_LITERAL` (before the comment alternatives) turns it `absent` and keeps `pr_info("%c", ')', LIT)` `found`. The orchestrator may route it as a small follow-up.
- `'('` char literals push a bare paren that `;` or `}` clears; harmless.
- Limits already recorded in P-FX stand (comment spanning a directive end; `;` inside an open argument list clears the call, safe direction).

STATUS: DONE
cost: in=50000 out=7000 (estimate)
- Push done 2026-12-21 at the human's request: 7962cd2..742772f  main -> main

# N7-B check-man: demote placeholder-prefix path rows

Lane N7-B, role editor, tier M. Goal: extend `names_path_or_script` so a token
that starts with `<` and contains `/` also demotes a confirmed row (decisions
entry 41 (b), N6-RV finding).

## Files changed

- `tools/check-man`: `names_path_or_script` gains the placeholder-prefix path
  test; its docstring states the new class.
- `tools/test_check_man_out.py`: `DemotePathOrScriptTest` gains two tests.
- `dev/logs/man-check-n7-2026-12-14.json`, `dev/logs/man-check-n7-2026-12-14.md`:
  the whole-deck dry run.
- `dev/logs/N7-B.md`: this log.

## Edit

`tools/check-man` line 622: after the `startswith("/")` test, a second test
returns true when a token starts with `<` and holds `/`, so a literal path below
a placeholder such as `<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h` demotes the
row. The `/` requirement keeps a bare `<PLACEHOLDER>` operand out of the rule.
The `lab` guard in `proposed_tag` still runs first. Nothing else in the tool
changed.

Check: `grep -n 'startswith("<")' tools/check-man` shows the new line inside
`names_path_or_script`; `git diff tools/check-man` shows only that line and the
docstring.

`tools/test_check_man_out.py`: `test_confirmed_row_with_placeholder_path_is_unverified`
uses the real x86-page-fault row command; `test_placeholder_without_slash_is_not_a_path`
guards the `/` requirement (`somecmd --root <PLACEHOLDER>` stays `man`).

Check: `git diff tools/test_check_man_out.py` shows exactly the two new methods.

## Dry run

Command: `PYTHONDONTWRITEBYTECODE=1 python3 tools/check-man --offline --out dev/logs/man-check-n7-2026-12-14`
(no `--apply`, no network; `--offline` reads only `dev/cache/man-check`). Exit 0,
"dry run: cards unchanged".

Comparison against `dev/logs/man-check-n6-2026-12-14.json`, row by row on the
721 records (same order, same `card`/`row` keys):

- proposed `man`: 111 -> 110; proposed `unverified`: 611.
- `result` value identical on all 721 rows; `candidates` and `images` identical.
- The only `proposed_tag` delta: `x86-page-fault-error-code-decode` row 1,
  `man` -> `unverified`, exactly as the task and the N6-RV finding predict.
  No man or lab row in the current deck carries such a token, so no other row
  moved.

## Checks

- `python3 -B -m unittest tools.test_check_man_out tools.test_check_man_parse tools.test_man`:
  30 tests, OK (28 before, +2).
- `tools/validate.py`: 212 cards, 20 skills, 0 errors, 2 warnings (the two
  heuristic `CONFIRM WITH HUMAN` warnings predate this task).
- `git status --short`: `dev/taskcommit.md`, `tools/taskcommit`,
  `tools/test_taskcommit.py` and `dev/logs/N7-0.md` are another lane's changes,
  not mine.

## Notes for the reviewer

The demotion still applies only to the report proposal; `--apply` writes it on
a later applied run. A token that holds `/` but neither starts with `/` nor
with `<` (for example a quoted `awk` pattern) is not covered: that class is the
open decision from N6-RV and is out of scope here. Cost is an estimate.

STATUS: DONE
cost: in=48000 out=2600 (estimate)

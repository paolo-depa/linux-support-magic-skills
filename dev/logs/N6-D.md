# N6-D check-man: demote path and gdb -ex rows

Lane N6-D, role editor, tier M.

## Files changed

- `tools/check-man`: `proposed_tag` plus a new helper `names_path_or_script`.
- `tools/test_check_man_out.py`: new class `DemotePathOrScriptTest` (7 tests).
- `dev/logs/N6-D.md`: this log.

## Edit

`tools/check-man`: a row whose command names a literal path or a gdb `-ex`/`-iex`
option is proposed `unverified` even when the check result is `confirmed`.
The rule lives in `names_path_or_script(command)`: after removing backticks and
surrounding whitespace, the command is split on whitespace; it returns true when
any token starts with `/` or when a token is exactly `-ex` or `-iex`. The exact
match keeps a longer option such as `--exclude-dir` out of the rule. `proposed_tag`
now returns `man` only for a confirmed row that does not match the helper; the
`lab` guard stays first, so no lab row is ever demoted. Row results, container
probing and the man cache are untouched.

Check: `grep -n names_path_or_script tools/check-man` shows the helper definition
and its single call in `proposed_tag`.

`tools/test_check_man_out.py`: class `DemotePathOrScriptTest` covers the four
acceptance cases (confirmed row with a `/var/crash/vmcore` token, confirmed row
with `-ex`, confirmed row with `-iex`, confirmed plain tool-and-flags row, lab
row with a path) and two guards (a longer option containing `ex` is not a script
option; an unconfirmed row stays `unverified`).

## Checks

- `python3 -B -m unittest tools.test_check_man_out tools.test_check_man_parse tools.test_man`:
  28 tests, OK.
- Over the N5-F report `dev/logs/man-check-2026-12-14.json`, the new predicate
  selects exactly 40 of the 151 `proposed_tag == "man"` records, as the task
  context states. Seven `lab` records also match the predicate and stay `lab`
  (the `lab` branch runs first); N6-R verifies the deck-wide effect.
- `tools/validate.py`: 212 cards, 20 skills, 0 errors, 2 warnings (the two
  heuristic `CONFIRM WITH HUMAN` warnings predate this task).

## Notes for the reviewer

The demotion is applied only in the report proposal; `--apply` writes the
proposed tag, so the 40 rows move to `unverified` on the next applied run.
Cost is an estimate.

STATUS: DONE
cost: in=42000 out=3200 (estimate)

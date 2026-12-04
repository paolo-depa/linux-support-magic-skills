# N1-A: artifacts line to [live] on 37 cards

Lane N1-A, editor tier. The 37 cards listed in /tmp/opencode/N1-A/paths.txt each
got one change: the `artifacts:` line on line 10 went from `artifacts: [kernel-log]`
(36 cards) or `artifacts: [log]` (failed-unit-triage-is-system-running-and-systemctl-failed)
to `artifacts: [live]`. No other byte changed.

## Pre-check

Before editing, each of the 37 files was confirmed to hold exactly one
`^artifacts:` line, at line 10, with the expected value: 36 times
`artifacts: [kernel-log]`, once `artifacts: [log]`. No card in the list held
any other value, so no card was skipped. No file uses CRLF.

## Edit and check

| # | Command | Result |
|---|---------|--------|
| 1 | sed -E '10s/^artifacts: \[(kernel-log\|log)\]$/artifacts: [live]/' on each of the 37 paths | 37 files edited |
| 2 | git diff -U0 -- <the 37 paths> | 37 '-' lines (36 kernel-log, 1 log) and 37 '+' lines `artifacts: [live]` |
| 3 | git diff --numstat | files=37 added=37 deleted=37, one changed line per card |
| 4 | git status --short | no card outside the list modified; only untracked dev/logs/N1-V.md (another lane, not mine) |

The `updated:` line and all other lines are untouched: diff -U0 shows no hunk
beyond the single artifacts line. No file moved or renamed.

## Validator

- `tools/validate.py --cards-dir deck/cards` -> 196 cards, 0 errors, 170 warnings (token-budget warnings, pre-existing).
- `tools/validate.py` (full, with skills) -> 41 errors, all of the form
  `skills/<skill>/references/<id>.md: differs from its source card; run tools/build.py`.
  The 41 stems are exactly the mirrors of these 37 changed cards (several cards
  are referenced by more than one skill). The error is the generated-copy drift
  the rebuild step removes; the task context forbids running tools/build.py or
  tools/export.py here, so it is left for the later rebuild step. No errors of
  any other kind.

Note for the orchestrator: full-validate `0 errors` cannot hold before the
rebuild step, because the skill reference copies still carry the old artifacts
line. With `--cards-dir deck/cards` the validator reports 0 errors.

Result: 37 cards changed, one line each, all to `artifacts: [live]`; cards tree validates clean; the only open errors are the expected generated-copy drift.
STATUS: DONE
cost: in=38000 out=2600 (estimate)

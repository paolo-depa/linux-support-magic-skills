# WF-TC taskcommit: a moved file is two paths in the staged-set check

Lanes: TC.

## Lane TC

## Scope
Changed only `tools/taskcommit`, `tools/test_taskcommit.py`, `dev/taskcommit.md`.
The tool now passes `--no-renames` wherever it reads git output as a list of
changed paths: `status_snapshot` (`git status --porcelain=v1 -z`),
`check_prestaged` (`git diff --cached --name-only -z`) and the staged-set check
in `commit_entries`. A move therefore reports the old path deleted and the new
path added instead of one rename entry that hides the old path.

## Pre-staged deletion
With a move already staged, `git add -- <old>` fails because the index no
longer holds the old path. `commit_entries` now collects paths already staged
as deleted (`git diff --cached --name-only --no-renames --diff-filter=D -z`)
and leaves those out of the `git add` call; the deletion is already staged and
the staged-set comparison still expects both paths. No other behaviour changed.

## Real repository guard
- before: `13 files changed, 358 insertions(+), 29 deletions(-)`
- after:  `13 files changed, 358 insertions(+), 29 deletions(-)`
Both lines are equal; no git state command was run against the real repository.

## Tests
- New tests: `test_move_commits_the_deleted_and_added_paths` and
  `test_prestaged_move_is_applied_and_committed`, in temporary repositories
  under `/tmp/opencode/WF-TC/`. Both assert the commit records `A` for the new
  path and `D` for the old path (`git show --no-renames --name-status`).
- `python3 -B tools/test_taskcommit.py`: 16 tests, OK.
- Without the fix: a scratch copy from `git show HEAD:tools/taskcommit` in
  `/tmp/opencode/WF-TC/nofix` ran the move test and failed with
  `taskcommit: git failed: M1: staged set differs (extra [], missing
  ['dev/notes/guide.md'])` (exit 4). The scratch copy was deleted.
- Every `tools/test_*.py` with `python3 -B`: all OK (claimcheck 22,
  eval_export 16, fixtures 5, kgrep 10, kmsg 8, lane_brief 17, man 8,
  mkmanifest 16, skeleton 10, taskcommit 16, validate 27).
- `python3 -B tools/validate.py`: 153 cards, 13 skills, 0 errors, 150 warnings.

## Files changed
- tools/taskcommit
- tools/test_taskcommit.py
- dev/taskcommit.md

lane-cost: in=52000 out=9000 (estimate)

STATUS: DONE
cost: in=52000 out=9000 (sum of the lane estimates)

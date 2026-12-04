# FU-R: remove empty scripts/ leftover

Goal: remove the empty `scripts/` folder, an empty leftover of T003, approved by the human on 2026-12-04. No commit: git does not see the change.

## Edits

- `scripts/` — removed with `rmdir` (plain `rmdir`, not `rm -r`).
  - Check: `ls -A scripts` printed nothing (exit 0) before removal.
  - Check: `git ls-files scripts` printed nothing (exit 0) before removal.
  - Check: `test -e scripts` fails after removal (folder gone).
  - `git status --short` before and after shows the same entries (modified ADRs, LICENSE, dev/taskcommit.md; untracked lane logs FU-A1, FU-LIC, FU-T1, FU-V — all other lanes, none mine); no scripts-related entry, since an untracked empty folder is invisible to git.

## Validator

- `tools/validate.py`: `196 cards, 19 skills: 0 errors, 171 warnings`. All 171 warnings are pre-existing card-size and heuristic notes in `deck/cards/`, untouched by this task.

Result: `scripts/` no longer exists; no tracked file changed; no commit needed.

STATUS: DONE
cost: in=9000 out=1200 (estimate)

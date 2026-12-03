# WF-RV2 fresh-session review of the taskcommit rename fix; verdict and audit

Lanes: TR.

## Lane TR

Real repository staged set, before: ` 13 files changed, 358 insertions(+), 29 deletions(-)`
Real repository staged set, after: ` 13 files changed, 358 insertions(+), 29 deletions(-)` (equal; no git write command was run there).

## taskcommit rename fix: fixed

### Coverage of git calls (whole tool read)
- `status --porcelain=v1 -z --untracked-files=all --no-renames` (snapshot): covered; the `R`/`C` skip branch is now dead but harmless.
- `diff --cached --name-only --no-renames -z`: covered in `check_prestaged` and in the staged-set check of `commit_entries`; the new `--diff-filter=D` call also has it.
- `ls-files -- <path>`: boolean only, lists no rename; fine. `status --short` in the report is display only. `rev-parse`, `add`, `commit`: no path list. No parsing of `->` anywhere. Every listing that is parsed uses `-z`.
- `--no-renames` also overrides `diff.renames=copies` and `status.renames=copies` (tested with both set): a copy is an add of the new path.

### Defects found
1. Skip of staged deletions was too wide (hid a wrongly missing path): `git rm --cached P` leaves P untracked on disk; entry path P with `pre-staged: P` was committed as a deletion with exit 0 and P stayed untracked (`?? dev/`). Before the change `git add` restored it and the check stopped with `missing`. Fixed: the skip needs the path to be absent from the work tree (`os.path.lexists`); otherwise `git add` runs as before. Test added; with the skip made unconditional (mutation) that test fails.
2. `tools/test_taskcommit.py` held an unrelated edit: `TMP_PARENT = /tmp/opencode/WF-TC` used as temp parent when it exists. Lane-specific, outside the fix. Removed.
3. Doc line extended to say what the skip does and does not do (dev/taskcommit.md).
Tests added: space and non-ASCII names (staged move), prestaged move plus another staged path (refused, exit 1, HEAD unchanged), staged deletion of a file still on disk (exit 4, `missing`, HEAD unchanged).

### Other checks (scratch repositories, temp dir under /tmp/opencode/WF-TR, removed)
- Move unstaged and move prestaged (both paths in `pre-staged`): commit has `D old` and `A new` (name-status with `--no-renames`). Confirmed.
- Rename with large content change: same result, both paths. Copy (old modified, new identical copy, copies config on): commit has both, new as `A`. Passed.
- Space and non-ASCII names, unstaged and staged: exit 0, both paths committed (`-z` is already used everywhere; no quoting issue; the tool itself needs no change).
- Move between two entries, unstaged, M1 owns old, M2 owns new: two commits, exit 0. Same move prestaged with both paths in `pre-staged`: stops at M1 with `staged set differs (extra [new], missing [])`, exit 4, because every pre-staged path is in the index at the first commit. This is older behaviour, unchanged, and is the right refusal; a batch that has pre-staged paths must hold them in one entry. Item for the human.
- Staged outside path (user staged `dev/other.md`, not in `pre-staged`): refused at start, exit 1, HEAD unchanged. Also with a staged deletion of an unrelated file: refused, exit 1. The skip only filters paths of the entry (`paths`), so it cannot stage anything outside the expected set; a staged path outside the entry still shows as `extra`.
- Behaviour change worth knowing: a manifest that listed only the new path in `pre-staged` (the git rename view) is now refused; both paths are needed. Documented in dev/taskcommit.md line of step 5.
- Unchanged elsewhere: the diff of the three files holds no other edit. `--no-renames` needs git 2.18 or newer for `status` (host git 2.56.1; older versions not checked).

### Mutations (scratch copy of tools/, removed)
- `--no-renames` removed from the staged-set check in `commit_entries`: 3 tests fail (move unstaged, move prestaged, non-ASCII move).
- `--no-renames` removed from `status_snapshot`: 2 tests fail (prestaged move, non-ASCII move).
- `os.path.lexists` condition removed: the rm-cached test fails.

### Runs
- `python3 -B tools/test_taskcommit.py`: 19 tests OK (16 in the M worker version plus 3 added).
- Every `tools/test_*.py` with `python3 -B`: all OK.
- `tools/validate.py`: 153 cards, 13 skills: 0 errors, 150 warnings.

Files changed: tools/taskcommit, tools/test_taskcommit.py, dev/taskcommit.md. Audit: /tmp/opencode/WF-TR/audit-WF-TR.md.

Result: fixed.

lane-cost: in=60000 out=9000 (estimate)

STATUS: DONE
cost: in=60000 out=9000 (sum of the lane estimates)

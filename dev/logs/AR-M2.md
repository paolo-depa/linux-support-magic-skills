# AR-M2: fresh-session review of AR-M1 (`deleted` key in tools/mkmanifest)

Task AR-M2, lane AR-M2, reviewer tier H. Reviewed `git diff` of `tools/mkmanifest`, `tools/test_mkmanifest.py` and `dev/lane-brief.md` section 4b against `dev/logs/AR-M1.md`, `tools/taskcommit` and `dev/taskcommit.md`.

## AR-M1: fixed

Defects found:
- Rule 4 (generated and card paths): `forbidden_path()` was applied to `path` only, so `deleted: deck/index.jsonl`, `deleted: dist/...` or `deleted: skills/<s>/references/<f>` built a manifest. taskcommit would then commit those deletions in the task entry, before the last `generated` entry that owns them. Fixed: `forbidden_path(value, key)` now runs for both keys and the refusal names the key.
- Decision on card paths: a `deleted: deck/cards/<topic>/<id>.md` is allowed. A card moved to another topic folder has an old path that `card` cannot name (taskcommit lists a move as an old path deleted and a new path added), and taskcommit's own verdict check then needs `<id>: approved` or `fixed`. The `path` refusal of `deck/cards/` is unchanged.
- No other defect. Nothing wrong in the writer's log; the lane-brief diff also holds the line-3 edit and the section 6 and 7 removal, which belong to AR-A2 (logged in `dev/logs/AR-A2.md`), not to AR-M1.

Judgement per point:
1. `path` unchanged: the order (forbidden, debug name, symlink, missing file), the messages (`` `path`: ... ``) and the emission order are as before; the old tests pass unchanged.
2. `deleted`: absent path only (an existing file or folder is refused, naming `deleted`); debug name and symlink (file or folder on the way) refused; form errors exit 2 through `check_path_form`; a duplicate with any other path of any entry goes through `add_path`; `questions` and `generated` reject the key as not a key of the entry (exit 2). Residual, not a defect: a `deleted` path whose parent is a regular file counts as absent; taskcommit then reports an entry with no change.
3. The output is an ordinary `path:` line; the round-trip test feeds the manifest to `tools/taskcommit` (dry run, temporary repository, tracked file deleted in the work tree) and sees `would stage:` for the file. mkmanifest runs no git.
4. See the fix above.
5. The seven writer tests prove each rule; I added `test_deleted_key_refuses_generated_paths_but_allows_a_card_path`. Section 4b now states the generated refusal and the card exception. No unrelated change in the three files.

Changes (my edits): `tools/mkmanifest` (`forbidden_path(value, key)`; `check_paths` calls it for both keys), `tools/test_mkmanifest.py` (one new test), `dev/lane-brief.md` section 4b (one sentence).

## Audit rows

Not applicable: tool code, no card claim changed; `dev/AUDIT.md` untouched.

## Checks

- `python3 -B tools/test_mkmanifest.py`: 32 tests OK, exit 0.
- Every `tools/test_*.py` (18 files) run one by one with `python3 -B`: all exit 0.
- `python3 -B tools/validate.py`: exit 0 (196 cards, 19 skills, 0 errors, 171 warnings).
- `python3 -B tools/export.py --check`: exit 0 (196 records OK).
- `python3 -B tools/build.py --check`: exit 0 (19 skills, references up to date).
- `python3 -B tools/eval.py --fail-under 0.8`: exit 0, overall recall 0.98.

Unchecked: the real-tree acceptance runs of AR-M1 were not repeated; taskcommit `--apply` with a deletion (only the dry run is tested).

Result: verdict fixed; the orchestrator may commit the three tool files with the log.

STATUS: DONE
cost: in=90000 out=9000 (estimate)

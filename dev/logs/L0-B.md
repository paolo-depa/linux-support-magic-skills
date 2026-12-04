# L0-B: should four tools use lib.fence_step?

Task L0-B, lane L0-B, editor, tier H. Read-only analysis; this log is the only file changed.

Script (read-only, outside the repository): `/tmp/opencode/L0-B/fence_diff.py`
Run: `cd /home/depa/git/linux4AI; PYTHONDONTWRITEBYTECODE=1 python3 /tmp/opencode/L0-B/fence_diff.py`

## Method

- Files scanned (253): 196 `deck/cards/*/*.md`, 19 `skills/*/SKILL.md`, 27 `dev/*.md`, 11 `dev/backlog/templates/*.md`.
- Cards and SKILL.md are cut at the front matter first (`lib.split_front_matter`), as the tools do, so line numbers are file line numbers.
- State (a): naive rule, a line that starts with three backticks at column 0 toggles. State (b): `lib.fence_step(line.strip(), state)`.
- A line is reported when the state after the line differs between (a) and (b).
- Supplementary, outside the spec set: the 270 `dev/logs/*.md` files were scanned too, because `taskcommit` reads lane logs.

## Result

- Differing lines in the spec set: 0 of 253 files.
- Differing lines in `dev/logs/*.md` (supplementary): 0 of 270 files.
- Fence lines in the spec set start with three backticks only (161 plain, plus python, markdown, console, yaml openers in the spec and supplementary sets). A grep found no indented fence line and no tilde fence line, no four-backtick fence and no backtick opener holding another backtick.
- Sanity check of the two rules on synthetic lines (not files): an indented three-backtick line and `~~~` differ (naive: not a fence, fence_step: opens), and a four-backtick line is handled alike. This shows the script can see a difference; none exists in the files.

Differing file:line list: none.

## Decision per tool

| Tool | Current rule | Differing lines in the files it reads | Decision |
|---|---|---|---|
| `tools/_lib.py` `sections` (line 182-195, toggle at 185-186) | naive toggle on `line.startswith("```")`, before the `## ` test | 0 (card bodies, 196 files) | KEEP: no file changes outcome today; a change would not alter any file. |
| `tools/skeleton` `split_body` (line 169-185, toggle at 173-174) | same naive toggle | 0 (19 SKILL.md bodies) | KEEP: same reason. |
| `tools/hedgelint` `load_card` (line 218-226, toggle at 223-224; the fence line is skipped by `continue`) | same naive toggle | 0 (card bodies, 196 files) | KEEP: same reason. |
| `tools/taskcommit` `table_check` (line 472-489, toggle at 479-480; a fence line also closes the open table run) | same naive toggle | 0 in the spec set (the tool reads lane logs and audit files, not these files); 0 in the 270 `dev/logs/*.md` | KEEP: same reason; the files it reads are not in the spec set and the supplementary scan found nothing either. Audit files (`dev/AUDIT.md`, `dev/research-audit.md`) are `dev/*.md` and also show 0. |

Overall: KEEP all four. No line differs today, so moving to `lib.fence_step` would not alter any file or any tool output on the current tree.

## Notes for a human (not a MOVE plan)

- The two rules can differ only for an indented fence, a tilde fence, a fence of four or more backticks used as an outer wrapper, a closer carrying text, or a backtick opener with a backtick in its info string. None occurs now. Whether the tools should be robust against future files of that kind is a design choice, not evidence from the tree. `lib.fence_step` is already shared by `claimcheck`, `lane-brief` and `lanecheck` (`tools/test_lib.py` `test_T_one_copy` forbids a private copy there), so a move would be a consistency step only.
- Because of the KEEP, no per-tool edit and no test cases are proposed. If the human nevertheless approves a MOVE later, the edit per tool would replace the `startswith("```")` toggle by `fence = lib.fence_step(line.strip(), fence)` with `fenced = fence is not None`, and the cases to add to `FenceTest` would be: an indented fence line, a tilde fence, a four-backtick wrapper around a three-backtick block holding a `## ` line, and a heading line inside such a block. Note `hedgelint` and `taskcommit` skip the fence line itself; that behaviour would need a decision (check whether the state before or after the line is used). This paragraph is unverified as an edit plan; no tool was changed or run in modified form.

## Checks

- `git status --short`: only `dev/logs/L0-B.md` is mine. Not mine (other lanes): `dev/backlog/EXECUTION.md`, `dev/backlog/templates/writer.md`, `dev/orchestrator-checklist.md`, `dev/logs/L0-D.md`, `dev/logs/L0-E.md`, `dev/logs/L0-V.md`, `tools/room`, `tools/state`, `tools/test_room.py`, `tools/test_state.py`.
- `tools/validate.py` (run once, end): `196 cards, 19 skills: 0 errors, 171 warnings`.

Result: KEEP for all four tools; 0 differing lines in 253 spec files and 0 in 270 supplementary lane logs.
STATUS: DONE
cost: in=26000 out=4500 (estimate)

# WF-1 workflow templates and brief: editor, check, skill roles, log-format rules

Lanes: W1.

## Lane W1

Task WF-1, lane WF-1, role writer (tier M). Epic E11 showed that format slips in lane logs and borrowed roles cost extra round trips; human approved this workflow fix on 2026-12-03.

## Edits

1. New `dev/backlog/templates/editor.md`: role `editor` for non-card edits; exact edits, `grep` plus `git diff --stat` per edit, one `tools/validate.py` at the end, log, delete nothing in the repository, reply.
2. New `dev/backlog/templates/check.md`: role `check` for read-only checks and snapshots; listed commands with `PYTHONDONTWRITEBYTECODE=1` for python, exit code and one result line each, `cp` + `sha256sum` into `/tmp/opencode/TASK_ID/`, `sha256sum -c` and `cmp`, `git status --short` before and after, delete only own files, reply.
3. New `dev/backlog/templates/skill-writer.md`: role `skill-writer` for one skill; read brief, `dev/skeleton.md`, model skill; `tools/skeleton --new` with one `--card` per dealt card; fill `#!` headers and card order; hand-written intro, numbered Workflow with `references/<id>.md` and `Done when`, relays `CONFIRM WITH HUMAN`, names every dealt card; one or two Rules lines, pointer-only Gotchas, no new fact; skeleton, build (retry, never touch another skill folder), validate; 1,000-token body, no `TODO(skeleton)`, no `skills-ref`, no `export.py`.
4. New `dev/backlog/templates/skill-reviewer.md`: role `skill-reviewer`; fresh session; per-skill checks of Workflow cards, `CONFIRM WITH HUMAN` relay, no new fact, Gotcha pointers, description trigger first/double-quoted/under 300 characters/no trigger overlap in `dev/skill-map.md`, standard Rules first, every dealt card named, 1,000-token body, `#!` headers and topics, no fact the deck lacks; verdict heading `## <skill-name>: <verdict>`; audit table for fixed skills; two routing scenarios; `skeleton --check`, `build --check`, `validate.py`; kill no process.
5. `dev/backlog/templates/dispatch.md`: ROLE list now `writer, reviewer, reviewer2, runner, survey, commit, editor, check, skill-writer or skill-reviewer`; nothing else changed.
6. `dev/backlog/PROTOCOL.md`, section Worker prompts: added `editor.md`, `check.md`, `skill-writer.md`, `skill-reviewer.md` to the template list; nothing else.
7. `dev/worker-brief.md`: section 2 gained the git-ignored-deletion and kill-no-process bullet; section 7 gained the H1 log line, the exact `STATUS:` line, the plain-integer cost line and the audit-file shape bullets.

Checks: `grep` on each edited file confirmed the new text; `git diff --stat` for the tracked files shows only `dev/backlog/PROTOCOL.md`, `dev/backlog/templates/dispatch.md`, `dev/worker-brief.md`; the four new templates are untracked, as expected. `tools/mkmanifest` also shows modified: it is another lane's concurrent edit, not touched here.

Template sizes (characters/3.5): editor 292, check 385, skill-writer 475, skill-reviewer 468.

`tools/validate.py` (with `PYTHONDONTWRITEBYTECODE=1`): 0 errors, 176 warnings, exit 0. Warnings are pre-existing card size warnings.

`tools/__pycache__` exists from 2026-12-02, before this task; left in place per the task rule.

Result: four templates added and three documents updated as listed.

lane-cost: in=14000 out=3500 (estimate)

STATUS: DONE
cost: in=14000 out=3500 (sum of the lane estimates)

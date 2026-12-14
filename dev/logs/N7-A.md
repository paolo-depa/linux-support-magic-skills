# N7-A: taskcommit debug-artifact guard exempts `.md` card names

Task N7-A. Lane: N7-A. Role: editor. Tier: M.

Goal: the debug-artifact guard in `tools/taskcommit` (`resolve_paths`, `check_manifest` chain) refused the N6 card `deck/cards/vmcore/vmcoreinfo-note-contents.md` because DEBUG_GLOBS `vmcore*` matched the filename and no override exists (decisions entry 41 (a), which cost a human-approved plain commit, N6-VC). Refine it: refuse a manifest path only when its last component matches a DEBUG_GLOBS name and does not end in `.md`. Folders stay refused.

## Edits

1. `tools/taskcommit` line 336: the guard now reads
   `if lib.debug_name(parts[-1]) and not parts[-1].endswith(".md"):`.
   Check: `sed -n '334,338p' tools/taskcommit` shows the new condition; `grep -n 'endswith(".md")' tools/taskcommit` finds it at line 336. The folder case needs no extra code: for `deck/cards/vmcore/` the last component is `vmcore`, which does not end in `.md`, so it still refuses.
2. `dev/taskcommit.md` line 81: the safety rule now states the `.md` exemption and names the passing card path and the still-refused folder and names.
   Check: `sed -n '81p' dev/taskcommit.md`.
3. `tools/test_taskcommit.py`: `test_debug_names_refused` keeps its refused list and gains `core.x` and `x.debug`; new `test_debug_glob_keeps_md_names_and_refuses_folders` refuses `path: deck/cards/vmcore/` (exit 1, nothing staged, HEAD unchanged) and accepts `deck/cards/vmcore/vmcoreinfo-note-contents.md` under `--apply` with a `verdict-log` (exit 0, no debug-artifact refusal, path in the commit).
   Check: `grep -n 'debug_glob_keeps_md\|core.x' tools/test_taskcommit.py`.

## One acceptance item that does not hold

The acceptance names `x.core` as a path that stays refused. No pinned glob matches it:
`lib.debug_name("x.core")` is False, because `core.*` is a prefix glob (it matches
`core.4242` and `core.x`, not `x.core`). Measured locally against `tools/_lib.py`, and
`tools/test_lib.py` pins both the five-glob tuple and the matching names, so the result is
the tool's, not a reading. That item was therefore left out of the test list; the test uses
`core.x` (matched by `core.*`) for the same suffix case, and `x.debug` (matched by
`*.debug`). Widening DEBUG_GLOBS to cover `*.core` would change the shared glob set in
`tools/_lib.py`, used by `snapshot` and `mkmanifest` too, so it is not this task's edit.

## Tests and validation

- `python3 -B -m unittest tools.test_taskcommit`: 21 tests, OK.
- `python3 -B -m unittest tools.test_lib`: 14 tests, OK (globs untouched).
- `python3 -B tools/validate.py`: 212 cards, 20 skills: 0 errors, 2 warnings (two
  pre-existing `CONFIRM WITH HUMAN` heuristics in cards I did not touch).

## Files outside this lane

`git status --short` also lists `tools/check-man`, `tools/test_check_man_out.py` (modified)
and `dev/logs/N7-0.md`, `dev/logs/N7-B.md`, `dev/logs/man-check-n7-2026-12-14.json`,
`dev/logs/man-check-n7-2026-12-14.md` (untracked). None of those are mine.

Result: the guard now refuses a debug-artifact name only when the last component is not a `.md`, so the vmcoreinfo card passes while folders and real artifact names stay refused.

STATUS: DONE
cost: in=21000 out=2600 (estimate)

# FU-R2a: fresh review of FU-C1 (shared helpers in tools/_lib.py)

Task FU-R2a, lane FU-R2a, reviewer, tier H. Reviewed the uncommitted working tree against `dev/logs/FU-C0.md` points 1, 2, 5 and 6. Evidence: `git diff`, `git show HEAD:tools/<tool>` (copied to `/tmp/opencode/FU-R2a/old/`), the saved copies `/tmp/opencode/FU-C1/{_lib.py,taskcommit,mkmanifest}` (`cmp` shows them identical to HEAD, exit 0 each), and scratch copies under `/tmp/opencode/FU-R2a/`. No file outside the log was edited.

## FU-C1: approved

## 1. Behaviour equivalence (old vs new helper, same inputs)

Command: `python3 /tmp/opencode/FU-R2a/equiv.py` (extracts each old function or regex from HEAD with `ast`, runs it and the new `_lib` helper on the same inputs). Exit 0. Result: 4 differences, all the accepted `\d` to `[0-9]` change.

| Helper | Old copies compared | Inputs | Result |
|---|---|---|---|
| `DEBUG_GLOBS` | snapshot, taskcommit, mkmanifest | tuple equality | equal |
| `debug_name` | snapshot, taskcommit, mkmanifest inline loop | 20028 names (the 12 task names, case variants, `core.`, newline, NUL, glob characters, random strings) | no difference |
| `is_inside` | snapshot, taskcommit, mkmanifest | 3 bases x 5 paths, includes `/a/b` vs `/a/bc` | no difference |
| `fence_step` | claimcheck, lane-brief, lanecheck | 18 lines (backtick, tilde, 4-run, inline backtick, text after closer, U+200E, blank) x 5 states, plus 3000 random 8-line sequences per tool | no difference |
| `printable` | claimcheck (with limit 0, 1, 3, 80, None), lanecheck | 3000 random texts plus Cc, Cf (U+200E, U+202E, U+00AD, U+FEFF, U+061C, U+E0001), pipe, tab, NL, DEL | no difference |
| `printable` ledger wrapper | ledger old (pipe mapped in one pass) | same texts | no difference (new `lib.printable(text).replace("\|", " ")`) |
| lanecheck `COST_RE` | old regex vs the rebuilt one | 26 cost lines (trailing text, no `(estimate)`, newline, tab, extra space, sign, decimal, non-ASCII digits) | no difference |
| ledger `COST_RE`, `LANE_RE` | old vs rebuilt | 22 values, compared group by group | no difference |
| mkmanifest `COST_IN_LINE` vs `lane_cost` scan | old prefix regex vs `startswith` + `cost_numbers` | 26 lines | 2 differences, accepted (`cost: in=<Arabic-Indic 1> out=2` and `out=<2>`: old gives numbers, new gives none) |
| taskcommit inline `re.match(r"in=(\d+) out=(\d+)")` vs `cost_numbers` | | 22 values | same 2 differences, accepted |

Tilde fences, control and format characters and cost lines with trailing text: no difference. The `_lib.fence_step` body is the claimcheck body, character for character (diff read). lane-brief and lanecheck docstrings dropped with their function.

## 2. Safety rule attack (debug-artifact refusal)

Script `/tmp/opencode/FU-R2a/attack.sh TOOLSDIR`: scratch git repository under `/tmp/opencode/FU-R2a/work/repo`, files named in `dev/notes/` and at the root, a copy in `dev/notes/sub/`, and two symlinks (`link.md` to a file, `linkcore.md` to `core.4242`). Run once with the new tools and once with HEAD tools (`oldfull/`); `diff attack-old.out attack-new.out` printed nothing (identical, exit 0).

| Tool, command form | Refused (exit 1, "debug artifact name is refused"): vmcore, vmcore-5.14.0, vmlinux, vmlinux-5.14.0-1, core, core.4242, app.debug, and `dev/notes/sub/vmcore` | Kept: notes.md, scoreboard.md, mycore, a.debug.md, corefile, `sub/notes.md` | Symlinks |
|---|---|---|---|
| `snapshot --root R --dest D <name>` | all 8 exit 1 | all 6 exit 0 | exit 1 "a symlink is refused" (both) |
| `taskcommit <manifest> --input-root I` (dry run, `path:` line) | all 8 exit 1 | all 6 exit 3 (passed the name check; stopped at the check step because the scratch repo has no `tools/export.py`; message is not a debug refusal) | exit 1 symlink (both) |
| `mkmanifest <spec> --root R`, `path:` | all 8 exit 1 | all 6 exit 0 | exit 1 symlink (both) |
| `mkmanifest`, `deleted:` | all 8 exit 1 | exit 1 "exists" while the file exists; exit 0 for all 5 after the files were removed | exit 1 symlink |

Per-tool test breakage in a scratch copy (`/tmp/opencode/FU-R2a/scratch/tools`, run `python3 test_<tool>.py`; each failing run exit 1; baseline of the four files exit 0):

| Break | test_snapshot | test_taskcommit | test_mkmanifest | test_lib |
|---|---|---|---|---|
| drop `vmlinux*` | 2 fail | 2 fail | 4 fail | 3 fail |
| drop `core.*` | 1 | 1 | 2 | 2 |
| drop `*.debug` | 1 | 1 | 2 | 2 |
| drop `vmcore*` | 3 | 2 | 4 | 3 |
| drop exact `core` | 1 | 1 | 2 | 2 |
| widen `core.*` to `core*` | 1 | 1 | 1 | 2 |
| `debug_name` always False | 8 | 7 | 14 | 7 |
| `debug_name` exact match only | 7 | 6 | 12 | 6 |
| `debug_name` suffix `.debug` only | 7 | 6 | 12 | 6 |
| tool-local weak check (`startswith('vmcore')`) in snapshot | 5 fail | - | - | - |
| same in taskcommit | - | 5 fail | - | - |
| same in mkmanifest | - | - | 10 fail (both tests) | - |
| debug check removed in snapshot (`if False`) | 8 fail | - | - | - |

Each of the three per-tool tests fails when `DEBUG_GLOBS` or `debug_name` is broken, and when the tool's own call is replaced.

## 3. tools/test_lib.py

T-glob pins the five-tuple (scratch: six globs gives 1 failure, exit 1). T-one-copy fails (exit 1) when a local `def debug_name` is added to snapshot, a local `DEBUG_GLOBS = ("vmcore*",)` to taskcommit, a local `def is_inside` to mkmanifest, a local `def fence_step` to claimcheck. Limit seen: the guard greps `def <name>` and the double-quoted `"vmcore*"`; a copy with another spelling (single quotes, other name) would pass this guard, but a copy that is not called changes nothing, and a copy that is called is caught by the per-tool tests (section 2).

## 4. Bytecode

Seven tools, each copied with `_lib.py` into a clean directory, `env -u PYTHONDONTWRITEBYTECODE python3 <tool> --help`: exit 0 and no `__pycache__` for all seven. `sys.dont_write_bytecode = True` precedes `import _lib` in each (lines: claimcheck 47/49, lane-brief 35/37, lanecheck 42/44, ledger 33/35, snapshot 33/35, taskcommit 29/31, mkmanifest 23/24). `test_lib.py` T-pyc passes. `tools/__pycache__` already existed (git-ignored) and was left alone.

## 5. Diff scope

12 changed tracked files under `tools/` plus the new `tools/test_lib.py`; the diff has no unrelated edit. `tools/test_validate.py` belongs to FU-C2 and was not judged. `Card.topic` is gone (`grep -rn "\.topic\b" tools/` exit 1, 0 hits; `CARD_KEYS` keeps `"topic"`). An `ast` check of the eight changed tool files lists no unused import. `fnmatch` stays only in `lanecheck` (used at line 255); `unicodedata` stays only in `_lib.py`. Minor, not changed: ledger's two-line `printable` lost its docstring.

## 6. Full run (working tree, `PYTHONDONTWRITEBYTECODE=1`)

- 19 `tools/test_*.py` files: all `OK` (289 tests; per-file counts in `/tmp/opencode/FU-R2a/alltests.out`, deleted with the scratch). The exit codes printed by that loop are not trustworthy (read in a subshell); every file printed `OK`.
- `python3 tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings; exit 0.
- `python3 tools/export.py --check`: 196 records OK; exit 0.
- `python3 tools/build.py --check`: 19 skills, references up to date; exit 0.
- `python3 tools/eval.py --fail-under 0.98`: overall 0.98; exit 0.

Result: no defect found in point 1, 2, 5 or 6. Unchecked: behaviour of ledger/lane-brief/claimcheck beyond their existing tests (the helper-level comparison covers the changed code).

STATUS: DONE
cost: in=150000 out=14000 (estimate)

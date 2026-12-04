# FU-C1: shared helpers, Card.topic removal, debug-name proofs

Task FU-C1, lane C1, editor, tier M. Design source: `dev/logs/FU-C0.md` points 1, 2, 5 and 6. No commit was made. Where the page and the code disagreed, nothing was changed; no such disagreement was found.

## Saved copies before the first edit

Copied, before any edit, to `/tmp/opencode/FU-C1/` (outside the repository, as the fallback committer of design point 6, risk 1):

- `/tmp/opencode/FU-C1/_lib.py`
- `/tmp/opencode/FU-C1/taskcommit`
- `/tmp/opencode/FU-C1/mkmanifest`

## Point 1a to 1d: helpers in tools/_lib.py

Added after `tokens()` and before `split_front_matter`, with the imports `fnmatch` and `unicodedata`:

- `DEBUG_GLOBS` with the five globs, and `is_inside(base, path)`, `debug_name(name)` (1a).
- `fence_step(line, fence)`, body and docstring copied from claimcheck (1b).
- `printable(text, limit=None)` (1c).
- `COST_PREFIX`, `LANE_COST_PREFIX`, `COST_NUMBERS = r"in=([0-9]+) out=([0-9]+)"` and `cost_numbers(value)` (1d, the accepted `[0-9]` digits rule).

## Point 2: Card.topic

Deleted the `topic` property from `Card`. `id` and `rel` stay. `CARD_KEYS` still holds `"topic"`.

- Before: the old `_lib.py` had one `def topic`; `grep -rn "\.topic\b" tools/` had 0 hits before and 0 after (no reader).
- After: `grep -n "def topic" tools/_lib.py` has 0 hits.

## Point 1e and 1f: tool changes

| Tool | Change |
|---|---|
| `tools/claimcheck` | added the flag, path and `import _lib as lib` block; removed the local `printable` and `fence_step`; calls now `lib.printable`, `lib.fence_step`; removed `import unicodedata` |
| `tools/lanecheck` | kept its import block; removed the local `printable` and `fence_step`; calls now `lib.*`; removed `import unicodedata`; `COST_RE` now built from `re.escape(lib.COST_PREFIX)` and `lib.COST_NUMBERS`; the lane and cost prefix checks use `lib.LANE_COST_PREFIX` and `lib.COST_PREFIX` |
| `tools/lane-brief` | added only the flag line before the existing `import _lib as lib`; removed the local `fence_step`; calls now `lib.fence_step`; deleted `FENCE_CHARS` |
| `tools/ledger` | added the import block; removed `import unicodedata`; kept a two-line `printable` wrapper around `lib.printable` that maps the pipe; removed the local cost prefixes; `COST_RE` and `LANE_RE` built from `lib.COST_NUMBERS`; parse uses the `lib` prefixes |
| `tools/snapshot` | added the import block; removed `import fnmatch`, `DEBUG_GLOBS`, `is_inside` and `debug_name`; calls now `lib.is_inside`, `lib.debug_name` |
| `tools/mkmanifest` | added only `sys.dont_write_bytecode = True` before `import _lib`; removed `import fnmatch`, `DEBUG_GLOBS`, `is_inside` and `COST_IN_LINE`; debug check is `_lib.debug_name(parts[-1])`; `lane_cost` scans for `_lib.COST_PREFIX` and uses `_lib.cost_numbers`; `check_out` uses `_lib.is_inside`; the two `log-cost` emitters use `_lib.COST_PREFIX` |
| `tools/taskcommit` | added the import block; removed `import fnmatch`, `DEBUG_GLOBS`, `is_inside` and `debug_name`; calls now `lib.*`; `COST_PREFIX` and `LANE_COST_PREFIX` are aliases of the `lib` names; the lane-sum line uses `lib.cost_numbers` |

- `tools/task` and `tools/kgrep` were not changed (point 1f).

## Point 1g and 5: tests

- New `tools/test_lib.py`: T-glob, T-debug, T-inside, T-fence, T-print, T-cost, T-one-copy and T-pyc. Its four helper classes passed right after the `_lib.py` edit; the full file passes after the tool migration (T-one-copy and T-pyc need the moved copies gone).
- `tools/test_snapshot.py`: new `test_4b_debug_names`.
- `tools/test_taskcommit.py`: new `test_debug_names_refused`, plus the `_lib.py` copy in `make_repo`.
- `tools/test_mkmanifest.py`: extended `test_path_cannot_escape_or_name_taskcommit_refusals` and `test_deleted_key_refuses_debug_name_and_symlink` with the refused and kept name lists, plus the `_lib.py` copy in `init_repo`.
- The three per-tool debug tests were run against the unchanged tools before the move and passed: snapshot 1 test, taskcommit 1 test, mkmanifest 2 tests.

## Test counts, before and after

Before (18 files, 277 tests) and after (19 files, 289 tests). Every file kept its count; snapshot 10 to 11, taskcommit 19 to 20, mkmanifest 32 to 32, all others equal. New `test_lib.py`: 9 tests.

## Checks

- `python3 tools/test_lib.py` and every other `tools/test_*.py`: 19 files, all `OK`.
- `tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings.
- `tools/export.py --check`: 196 records OK; exit 0.
- `tools/build.py --check`: references up to date; exit 0.
- `tools/eval.py --fail-under 0.98`: overall 0.98; exit 0.
- `grep` for `DEBUG_GLOBS`, `is_inside`, `debug_name`, `fence_step` and `printable`: one definition each in `tools/_lib.py`, plus ledger's two-line `printable` wrapper.

Result: point 1, point 2 and point 5 implemented as the page says; no commit.

STATUS: DONE
cost: in=190000 out=18000 (estimate)

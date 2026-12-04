# L0-H: ast-based one-copy guard in tools/test_lib.py

Lane L0-H, tier M, editor. This log replaces the earlier blocked one; the
shapes that blocked it (`tools/ledger:60` wrapper, `tools/taskcommit:53-54`
aliases) are explicitly allowed by the current spec.

## Files changed

- `tools/test_lib.py`
- `dev/logs/L0-H.md` (this file)

Other files shown by `git status --short` (backlog, decisions, other lane
logs, `tools/room`, `tools/state`) belong to other lanes and are not mine.

## Edits and checks

1. Added `import ast` and the guard sets `HELPER_NAMES`, `CONSTANT_NAMES`,
   `DEBUG_STRINGS`, `LIB_MODULES` near `TOOLS`.
   Check: `grep -n 'import ast' tools/test_lib.py` -> line 12.
2. Replaced the substring body of `OneCopyTest` with `modules()` and three
   AST tests: `test_T_no_local_helper` (def of a shared helper must call
   `lib.NAME`), `test_T_no_local_constant` (top-level assignment must be the
   `lib.NAME` alias), `test_T_no_debug_string` (no string constant equal to
   `vmcore*`, `vmlinux*`, `core.*`, `*.debug`). Added `_target_names`.
   Check: `grep -nE 'def test_T_no_local_helper|def test_T_no_local_constant|def test_T_no_debug_string'`
   -> lines 119, 138, 162.
3. `GlobTest`, `FenceTest`, `PrintTest`, `CostTest`, `NoBytecodeTest`
   unchanged; `git diff -U0 tools/test_lib.py` hunks touch only the import,
   the constants and `OneCopyTest`.
4. Real tree passes: `python3 tools/test_lib.py` -> Ran 11 tests, OK.
5. `python3 tools/validate.py` -> 196 cards, 19 skills: 0 errors, 171
   warnings (all pre-existing card token warnings).

## Mutation proof

Copies under `/tmp/opencode/L0-H/`; the real `tools/` tree was never edited.
Mutations were appended to a copy of `tools/snapshot`; the comparison copy
was pristine. Command in the copy: `python3 tools/test_lib.py OneCopyTest`.

Table 1, forbidden shapes (test must fail on the mutant and pass on the
unmodified copy):

| Row | Mutation | Mutant | Clean copy |
| --- | --- | --- | --- |
| 1 | `def is_inside(base, path): return path == base` | FAILED (failures=1) | OK |
| 2 | `def printable(text): return text` | FAILED (failures=1) | OK |
| 3 | `DEBUG_GLOBS = ('vmcore*', 'vmlinux*', 'core', 'core.*', '*.debug')` | FAILED (failures=5) | OK |
| 4 | `SAMPLE = ('vmcore*',)` | FAILED (failures=1) | OK |
| 5 | `COST_NUMBERS = r"x"` | FAILED (failures=1) | OK |
| 6 | `COST_PREFIX = "cost: "` | FAILED (failures=1) | OK |

Row 3 has five failures: one for the literal assignment plus one per debug
glob string.

Table 2, allowed shapes (test must pass):

| Row | Added shape | Result |
| --- | --- | --- |
| A | `def printable(text): return lib.printable(text)` | OK |
| B | `COST_PREFIX = lib.COST_PREFIX` | OK |

`clean-copy` baseline before each row: rc=0, OK.

STATUS: DONE
cost: in=24000 out=2600 (estimate)

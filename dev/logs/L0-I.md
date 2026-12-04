# L0-I: tools/task imports _lib, plus a smoke test

Lane L0-I, tier M, editor. Task: make `tools/task` import `tools/_lib.py`, add
`tools/test_task.py`, and extend `tools/test_lib.py` as `/tmp/opencode/L0-I/spec.md`
says. This spec replaces an earlier one; the previous blocked log at this path is
overwritten.

May change only: `tools/task`, `tools/test_task.py`, `tools/test_lib.py`, this log.
Fact sources: `/tmp/opencode/L0-I/spec.md`, `tools/room`, `tools/test_ledger.py`.

## Files changed

- `tools/task` - imports `_lib` and drops its local `tokens()`.
- `tools/test_task.py` - new smoke test (6 cases).
- `tools/test_lib.py` - two edits per spec.
- `dev/logs/L0-I.md` - this log.

## Edits and checks

`tools/task`:

- After the stdlib imports added the `tools/room` pattern: `sys.dont_write_bytecode
  = True` with a comment, then `sys.path.insert(0, str(Path(__file__).resolve()
  .parent))` and `import _lib as lib  # noqa: E402` (`tools/task:20-22`).
- Deleted the local `def tokens(text)` and changed both call sites to `lib.tokens`:
  `fit_budget` (`tools/task:253`) and the stderr line (`tools/task:302`). Nothing
  else changed; `import math` is left in place because the spec says change
  nothing else.

Before/after output was captured first as `PYTHONDONTWRITEBYTECODE=1 python3
tools/task ...` into `/tmp/opencode/L0-I/a{1,2,3}.{out,err}` (T019; T019 T020;
T019 --no-spec), then the same three into `b1..b3`. `cmp` reported every pair
identical, stdout and stderr:

    out1 identical  err1 identical
    out2 identical  err2 identical
    out3 identical  err3 identical

`tools/test_task.py` (new, style of `tools/test_ledger.py`): each case builds its
own temp repository (`dev/backlog/INDEX.md` with three Tasks rows, the third with
a Needs cell naming the first two; `dev/card-spec.md` with the four digest
sections) and a temp copy of `tools/task` and `tools/_lib.py`. Cases:

1. task block, DEPENDENCIES block and CARD SPEC block are printed; the Needs row
   lists T001 and T002.
2. `--no-spec` omits the CARD SPEC block and spec text.
3. unknown id exits 2 with an error line and empty stdout.
4. missing `INDEX.md` exits 2 with `not found`.
5. last stderr line is `tokens=N budget=2400 tasks=1` with `N ==
   math.ceil(len(stdout)/3.5)`.
6. with `PYTHONDONTWRITEBYTECODE` unset no `__pycache__` appears in the copy.

Checks: `grep -n "def test_" tools/test_task.py` lists the six cases.

`tools/test_lib.py` (re-read after the L0-H rewrite; exactly two edits):

1. added the string `"task"` to the `TOOLS` tuple used by the no-bytecode test
   (`tools/test_lib.py:27-28`).
2. added `OneCopyTest.test_T_task_has_no_tokens_copy` (`tools/test_lib.py:174`),
   which parses `tools/task` with `ast` and fails if the module body defines a
   top-level `tokens`. `tokens` was NOT added to `HELPER_NAMES` or any generic
   list, because `tools/check-man` defines its own word-splitting `tokens()`.

Checks: `grep -n '"task"\|test_T_task_has_no_tokens_copy' tools/test_lib.py`
shows both edits.

## Test and mutant results

- `python3 tools/test_task.py` -> Ran 6 tests, OK.
- `python3 tools/test_lib.py` -> Ran 12 tests, OK.
- Mutant proof: copied `tools/test_lib.py`, `tools/_lib.py` and `tools/task` into
  `/tmp/opencode/L0-I/mutant/` and appended `def tokens(text): return 0` to the
  copy. `python3 test_lib.py OneCopyTest.test_T_task_has_no_tokens_copy` there
  -> FAILED (AssertionError: tokens unexpectedly found). The same method on the
  real edited `tools/task` -> OK.
- `python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings`.

`git status --short` shows only `tools/task` and `tools/test_lib.py` modified and
`tools/test_task.py` plus this log new. The other modified and untracked paths
belong to other lanes and were not touched.

Result: `tools/task` now calls `lib.tokens`; the new smoke test and the two
`test_lib.py` edits pass, and the new guard fails on a mutant.

STATUS: DONE
cost: in=16000 out=2600 (estimate)

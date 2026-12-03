# WF-2 mkmanifest path key with tests

Lanes: W2.

## Lane W2

Task: add an optional repeated `path` key to `task` and `verdict` entries of
`tools/mkmanifest` so a manifest no longer needs a hand edit for non-card files.

## Changes

- `tools/mkmanifest`
  - `path` added to the accepted keys of `verdict` and `task` only; it stays an
    unknown key (exit 2) in `questions` and `generated`.
  - Form check at parse time (exit 2): empty, leading slash, trailing slash,
    glob character (`*?[]`), `..` or an empty component.
  - Resolution before the manifest is built: forbidden locations are refused
    first (exit 1) - `deck/index.jsonl`, `deck/cards/`, `dist/`,
    `skills/<name>/references/` - then a missing or non-regular file (exit 1).
    Each message names the key and the reason.
  - `path:` lines are emitted after the entry's built-in paths (cards, or the
    verdict's `dev/AUDIT.md` and log) and before the entry's `log:` line, in
    spec order. Duplicates (within one entry or across entries) reuse the
    existing `add_path` refusal.
  - Specs without `path` produce the same bytes: the golden test still passes.
- `tools/test_mkmanifest.py`: new tests for two task `path` keys and their
  position, a verdict `path`, a taskcommit dry-run round trip with both keys,
  every refusal (missing, repeat, two entries, four forbidden locations), every
  spec error (absolute, `..`, glob, trailing slash, empty, key in questions and
  in generated) and the unchanged golden output.
- `dev/lane-brief.md` section 4b: `path` added to the `verdict` and `task` rows
  of the key table plus one rule line; nothing else touched.

## Verification

- `python3 -B tools/test_mkmanifest.py`: 15 tests, OK.
- Every `tools/test_*.py` with `python3 -B`: all OK (claimcheck 22, eval_export
  16, fixtures 5, kgrep 10, kmsg 8, lane_brief 17, man 8, mkmanifest 15,
  skeleton 10, taskcommit 14, validate 24).
- `python3 -B tools/validate.py`: 0 errors, 176 warnings (unchanged card budget
  warnings).

## Note

`git diff --stat` also lists `dev/backlog/PROTOCOL.md`,
`dev/backlog/templates/dispatch.md`, `dev/worker-brief.md` and four untracked
files under `dev/backlog/templates/`; they were already modified/untracked
before this task and were not touched here. This task changed only the three
named files.

lane-cost: in=60000 out=7000 (estimate)

STATUS: DONE
cost: in=60000 out=7000 (sum of the lane estimates)

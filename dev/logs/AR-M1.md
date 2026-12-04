# AR-M1: `deleted` spec key in `tools/mkmanifest`

Task AR-M1, lane AR-M1, editor tier M. Added a repeatable `deleted: <path>` spec key to `tools/mkmanifest` for `verdict` and `task` entries.

Files changed:
- `tools/mkmanifest`: `deleted` added to `ENTRY_KEYS` for `verdict` and `task`; `path` and `deleted` now share one ordered list of `(value, key)` pairs; `check_paths` applies the `path` form, debug-artifact-name, symlink and one-entry-per-path checks, and refuses an existing file or folder for `deleted`; both keys emit `path: <file>`.
- `tools/test_mkmanifest.py`: seven new tests: absent file emitted as `path:` in key order, existing file and folder refused, form errors exit 2, debug name and symlink refused, duplicate refused, key not allowed on `questions` and `generated`, and a taskcommit round trip that deletes one tracked file.
- `dev/lane-brief.md` section 4b: `deleted: <file>` added to the `verdict` and `task` rows and a `Deleted key` rule bullet.

Checks:
- `grep -n "deleted" tools/mkmanifest dev/lane-brief.md`: the key is in `ENTRY_KEYS`, the parser, the check and the docs.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/test_mkmanifest.py`: 31 tests OK.
- All 18 `tools/test_*.py` files run with the same environment: all ok.
- `tools/validate.py`: 0 errors, 171 warnings (the warnings are the existing card token-budget warnings).
- Acceptance against the real tree: `deleted: tools/nonexistent-file` builds and emits `path: tools/nonexistent-file`; `deleted: tools/_lib.py` refuses with exit 1 and names `deleted`.
- The other paths in `git status --short` (runbook deletions, `tools/convert`, other modified docs and new lane logs) belong to other lanes and were not touched.

Result: the `deleted` key is supported on `verdict` and `task` entries, emits an ordinary `path:` line, and never runs git.

STATUS: DONE
cost: in=30000 out=4000 (estimate)

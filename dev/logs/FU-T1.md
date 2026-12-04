# FU-T1: Editor - update validate.yml bullet in taskcommit.md

## Files changed
- `dev/taskcommit.md` line 109: replaced bullet text

## Edits
- Line 109: `.github/workflows/validate.yml` hard-codes four tests; this tool globs.
  -> `.github/workflows/validate.yml` runs every `tools/test_*.py`; this tool globs the same way.
  - grep 'hard-codes four tests' in dev/taskcommit.md: no matches (check passed)
  - git diff dev/taskcommit.md: only that one line changed

## Validator
- `python3 tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings (pre-existing)

Result: single-line edit applied; no other file touched.

STATUS: DONE
cost: in=12000 out=3000 (estimate)

# N4-T: align the validator size warning with the 700-token limit

Role: editor. Tier: M. Human approval for this edit under tools/: 2026-12-05.

## Pre-check
- `grep -rn TOKEN_WARN tools/` before the edit: only tools/validate.py lines 36, 388, 389. No other tool reads TOKEN_WARN or the 600 warning.
- tools/room has its own `ROOMS = (560, 600, 700)` constant and does not read TOKEN_WARN or the validator warning; left unchanged (read only).
- tools/lanecheck line 410 (help text "may be 600 to 700 and are valid") does not describe the warning; left unchanged as required (no code or message change).

## Edits
1. tools/validate.py: line 36 is now `TOKEN_MIN, TOKEN_ERROR = 120, 700`; the `elif tokens > TOKEN_WARN` warning branch is removed; the error branch (`> TOKEN_ERROR`) and the minimum check are unchanged. Check: `grep -rn TOKEN_WARN tools/` prints nothing.
2. tools/test_validate.py: new helper `pad_to_tokens` (inserts a filler bullet before `## Commands` so the whole file is exactly the target token count, characters / 3.5 rounded up, as in tools/_lib.py `tokens`), and two tests:
   - `test_tokens_between_600_and_700_is_quiet`: card padded to 650 tokens, exit 0, no size line for the card, no "budget" text.
   - `test_tokens_over_700_still_errors`: card padded to 701 tokens, fails with `~701 tokens exceeds the hard limit 700`.
   Check: `python3 tools/test_validate.py` -> 26 tests OK; `python3 tools/test_lanecheck.py` -> 9 tests OK.
3. dev/card-spec.md line 59: "Over 600 is a warning, over 700 an error." -> "Over 700 is an error; there is no size warning." `Split instead of trimming meaning.` kept. Line 83: `over 600 tokens; ` removed from the Warnings list; all other warnings kept. Checked with grep.
4. tools/lanecheck docstring line 19: removed "(it warns above 600)"; the rest of the sentence (560 or less can end at 600 to 700 after review, still valid, hard limit 700) kept. Diff is that one docstring line only.

## Validator
- Before: 211 cards, 20 skills: 0 errors, 185 warnings.
- After: 211 cards, 20 skills: 0 errors, 2 warnings.
- Remaining warnings: 2 x "command may change state; no CONFIRM WITH HUMAN" lint. All 183 removed warnings were the "over the 600 budget" size warning.

## Git status
- Mine: tools/validate.py, tools/test_validate.py, tools/lanecheck, dev/card-spec.md, dev/logs/N4-T.md.
- Not mine (other lanes): dev/e4a-fact-survey.md (modified), dev/logs/N4-K.md, dev/logs/N4-V.md (untracked).
- Temporary files: none left (test temp dirs are cleaned by tearDown). tools/__pycache__ not touched.

Result: 600-token warning removed, 700 error kept and tested, docs aligned; 0 errors, 185 -> 2 warnings.
STATUS: DONE
cost: in=30000 out=4000 (estimate)

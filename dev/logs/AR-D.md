# AR-D: decision record for the architecture cleanup A and B

Task AR-D. Lane: AR-D. Role: editor. Tier: M. Local only. Facts from `dev/decisions.md`, `dev/logs/AR-A1.md` to `AR-A5.md` and `AR-B1.md` to `AR-B3.md`, `/tmp/opencode/arch-review/AR-TOOLS.md` and `AR-DOCS.md`, and the task goal.

## Files changed

- `dev/decisions.md`
- `dev/logs/AR-D.md` (this log)

## Edits and checks

1. Entry 13, bullet `CI hard-codes four tests`: kept the old text and appended `Fixed: the workflow loops over every `tools/test_*.py` (commit f88fab1).`
   - Check: `git diff dev/decisions.md` shows the one appended sentence on that line.
   - Check of the fact: `.github/workflows/validate.yml:33` holds `for f in tools/test_*.py; do`; `git show --stat f88fab1` is the CI commit `E5-P1a: CI runs every tools/test_*.py`.
2. Appended entry 34, title `Architecture cleanup A and B (T082) and what stays open.`, after entry 33, with Context, Options, Recommendation and Status, plus the eight open items (a) to (h) as lettered bullets under Status.
   - Check: `grep -cE '^[0-9]+\. ' dev/decisions.md` is 34 and the headings run 1 to 34 unbroken; `git diff` shows entry 34 as an addition only, entries 1 to 33 untouched apart from the entry 13 sentence.
   - Content check: the done list (T082, `runbooks/`, `tools/convert`, `_lib.py`, `validate.py`, `build.py`, PROTOCOL Deletions, workflow-v4 sections 10 to 12 and 9 and 8, lane-brief 6 and 7 and 5, skill-map 2, 3, 6 and 7) matches AR-A1, AR-A2, AR-A3, AR-B1, AR-B2 and AR-B3; open items (a), (b), (c), (e), (f), (g), (h) match AR-DOCS F3 and F5 and AR-TOOLS F3 to F7; (d) is the ADR list given in the task goal.
   - Format check: no table, no pipe character, list nesting stays at the entry, field and bullet levels used by entries 24, 29 and 30. Entry 13's `Status: one fixed here, three open.` line is left as written, because the task allows only the appended sentence.

## Validator

`PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (exit 0); the warnings are the pre-existing card-size and state-change heuristics, none from this file.

## Not mine

`git status --short` also shows the modified and deleted files of lanes AR-A1 to AR-A5 and AR-B1 to AR-B3 and their untracked logs (`AR-V.md` too); none is touched here.

Result: entry 13 carries the fix sentence and entry 34 records the decided cleanup and the eight open items; entries 1 to 33 otherwise unchanged and still numbered 1 to 33; validator 0 errors.

STATUS: DONE
cost: in=17000 out=1500 (estimate)

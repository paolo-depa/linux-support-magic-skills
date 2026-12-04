# FU-LIC2 - LICENSE: fix bare SOURCES.md path to dev/SOURCES.md

Lane: FU-LIC2. Role: editor. Tier: M.

Goal: in LICENSE line 12 change `see SOURCES.md` to `see dev/SOURCES.md`;
rewrap only if the line gets longer than the other lines of that paragraph;
keep every other word, the license names and the attribution unchanged.

May change only: LICENSE, dev/logs/FU-LIC2.md.
Fact sources: LICENSE contents and `ls dev` (confirms dev/SOURCES.md exists).

## Edits

- LICENSE line 12: `matter where it has any; see SOURCES.md and
  dev/adr/0001-licensing-and-original-wording.md.` ->
  `matter where it has any; see dev/SOURCES.md and
  dev/adr/0001-licensing-and-original-wording.md.`
  - Check: `grep -n 'see SOURCES.md' LICENSE` -> none.
  - Check: `grep -n 'see dev/SOURCES.md' LICENSE` -> matches line 12.
  - No rewrap: the paragraph lines measure 79, 76, 91 chars; line 12 was
    already the longest because of the unbreakable
    `dev/adr/0001-licensing-and-original-wording.md` token, and adding `dev/`
    leaves it the longest by the same token. Rewrapping would move text onto
    the adjacent line and add diff hunks beyond this path change, so the line
    stays as is and the diff is minimal.

## Diff check

`git diff HEAD -- LICENSE` shows the earlier FU-LIC edits (cards/tools/paths)
plus only this path change on the final line. No other LICENSE words moved.

## Validator

`python3 tools/validate.py` -> 196 cards, 19 skills: 0 errors, 171 warnings
(pre-existing size/heuristic warnings, none from this edit).

## Untouched

Other modified/deleted/untracked paths in `git status --short` belong to other
lanes, not this task.

Result: line 12 now points at dev/SOURCES.md; validation 0 errors.

STATUS: DONE
cost: in=9000 out=900 (estimate)

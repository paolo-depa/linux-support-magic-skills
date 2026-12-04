# AR-A3: remove stale sections 2, 3, 6, 7 from the skill map

Lane: AR-A3. Role: editor. Tier: M. Local only.

## Files changed

- `dev/skill-map.md`
- `dev/logs/AR-A3.md` (this log)

Other paths shown by `git status --short` are not mine (other lanes): `.gitattributes`, `.github/ISSUE_TEMPLATE/card-request.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/validate.yml`, `CONTRIBUTING.md`, `dev/AUDIT.md`, `dev/SOURCES.md`, `dev/backlog/templates/commit.md`, `dev/taskcommit.md`, `docs/INSTALL.md`, and untracked `dev/logs/AR-A4.md`, `dev/logs/AR-A5.md`, `dev/logs/AR-V.md`.

## Edits and checks

1. Deleted the four sections and their content: `## 2. Unassigned cards and counts`, `## 3. Hand sizes, from the index`, `## 6. Existing skills`, `## 7. Not checked`. Check: `grep -n '^## ' dev/skill-map.md` now shows only headings 0, 1, 4 and 5.
2. Removed the dated section 0 note that said entries 8 to 17, the section-2 counts and the verdict totals were stale. Check: `grep -c 'Note 2026-12-03' dev/skill-map.md` = 0.
3. Removed the `(section 2)` pointer from section 0 point 7, which referred to a deleted section. The decision text stays. Check: `git diff` shows one line changed in section 0, no other point touched.

Sections 1, 4 and 5 and the rest of section 0 are unchanged. Section 1's title `## 1. Per skill (23 skills of `dev/skill-set.md`)` is untouched, as instructed; it still says 23 while `tools/validate.py` reports 19 skills, so the number is stale and is reported here, not edited.

## References to deleted sections, found by grep in dev/ and tools/

Not edited (outside the two allowed files, or in a section the task says to keep unchanged); reported as the task allows:

- `dev/skill-map.md` section 5, decision 6: `(section 2)` still points at the deleted section. Left because the task says keep section 5 unchanged; this is the one remaining in-file pointer.
- `dev/decisions.md:276`: "the section 2 counts are still stale".
- `dev/logs/T078-i.md:21`: "five rows in section 2 of the map".
- `dev/logs/E12-D.md:34,36`: "section-3 rows" and "section 3 hand-size rows".
- `dev/logs/E12-D.md:42`: "the section-2 counts".
- `dev/logs/G5-R.md:7`: "section 2 counts and weak-fit table; section 3 hand sizes".
- `dev/logs/G5-R.md:34`: "in both section 1 and section 3".

No reference to a deleted skill-map section was found in `tools/`; the `section N` hits there name `dev/skeleton.md` or `dev/workflow-v4.md`, not the map.

Checked, not references to the deleted sections (they mean the skill number under section 1, not a heading): `dev/logs/E13-Z.md:11,12` (skills 6 and 22), `dev/logs/SR.md:23,50` (skills 2 and 7), `dev/AUDIT.md:1264` (skill 14), `dev/logs/T076-e11.md:59` (skills 15, 16), `dev/logs/T129.md:9` (skill 17), `dev/logs/T136.md:4` and `T136b.md:5` (skill 20).

## Validator

`PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (exit 0); the warnings are card sizes, none about this edit.

Result: sections 2, 3, 6 and 7 deleted, the stale dated note and the section-0 pointer to section 2 removed; section 1 unchanged including its stale "23 skills" title; the section-5 pointer and external references are listed above; validator 0 errors.

STATUS: DONE
cost: in=23000 out=1700 (estimate)

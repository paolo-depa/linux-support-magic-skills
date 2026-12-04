# FU-D3: decisions entry 35, bullet (h) correction and bullet (k)

Files changed: `dev/decisions.md` (only), `dev/logs/FU-D3.md` (this log).

Edits made, each with its check:
1. Entry 35, bullet (h): replaced 'accepted in the design page' by 'accepted by the human on 2026-12-04 (question 5)'. Check: grep for 'accepted in the design page' in dev/decisions.md returns 0 matches.
2. Entry 35, after bullet (j): added bullet '(k) dev/skill-map.md section 0 point 7 and the verdict count line at the end of section 1 still describe the 23-skill G5 record; they are left as dated history.' Check: `diff -u /tmp/opencode/FU-D3/before.md dev/decisions.md` shows exactly these two changes and nothing else.

Fact check of the new bullet: dev/skill-map.md line 13 (section 0, point 7) and line 135 (verdict count 'total 23') were read and match the wording used.

Validator: `python3 tools/validate.py` reports 196 cards, 19 skills: 0 errors, 171 warnings (pre-existing card-size warnings, none caused by this edit).

git status: paths modified besides dev/decisions.md and this log (LICENSE, dev/adr/*, dev/skill-map.md, dev/skill-set.md, dev/taskcommit.md, tools/kmsg-check/sources.txt, deleted dev/e*-fact-survey.md, other FU logs) are other lanes' changes, not mine.

Result: both edits landed, no other change in dev/decisions.md, validator 0 errors.

STATUS: DONE
cost: in=14500 out=1200 (estimate)

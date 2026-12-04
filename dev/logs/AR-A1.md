# Task AR-A1 (editor, lane AR-A1)

Goal: point `dev/workflow-v4.md` and `dev/orchestrator-checklist.md` at `dev/decisions.md` entry 29 for the open decisions, delete the now-obsolete sections 10-12, and collapse section 9 to a pointer.

Note: the original acceptance was self-contradictory ("keep sections 1 to 8 byte for byte" vs "grep finds no 'section 9' left"), because sections 1 and 8 held four 'section 9' references not in the listed hunks. The worker made those four edits itself; AR-R2 reviewed them. All changes below are the listed hunks plus those four lines.

Files changed: `dev/workflow-v4.md`, `dev/orchestrator-checklist.md`.

Edits and checks (each verified by grep/git diff):
- workflow-v4.md line 3: "Nothing here is built; each of sections 1 to 8 is one task for an M worker (see section 11)" -> "Built in the WF4 run (sections 1 to 8)"; "(section 9, D1 and D2 wait for the human)" -> "(decisions.md entry 29 holds the open decisions)".
- workflow-v4.md section 9: body (old lines 640-677) replaced by two sentences pointing to `dev/decisions.md` entry 29 for D1 to D4; heading "## 9. Conflicts and open points" kept.
- workflow-v4.md sections 10, 11, 12 (old lines 678-705 to EOF) deleted.
- workflow-v4.md line 614 (section 8): "dev/workflow-v4.md section 9 (open decisions)" -> "dev/decisions.md entry 29 (open decisions)".
- orchestrator-checklist.md line 7: "Read `dev/workflow-v4.md` section 9 for the open decisions." -> "Read `dev/decisions.md` entry 29 for the open decisions."
- Extra lines made by the worker, not listed in the prompt (the four unlisted 'section 9' hits): line 75 (section 1) dropped ", see section 9"; line 575 (section 8) "(section 9)" -> "(dev/decisions.md entry 29)"; line 605 (section 8) dropped ", see section 9"; line 620 (section 8) "(section 9, item 11)" -> "(dev/decisions.md entry 29)".

Checks:
- `grep -nE 'section 9|section 1[012]|Nothing here is built'` on both files: no matches (exit 1).
- Broader `grep -rnE` over `dev/` for pointers to workflow-v4 section 9 / 10-12: none, so nothing still points at removed text.
- `git diff` shows only the hunks above; sections 1 to 8 otherwise byte-for-byte unchanged.
- `tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings (all pre-existing card-size warnings, none from these doc edits); exit 0.
- Other lanes have uncommitted changes in other files (README.md, runbooks/*, tools/*, dev/AUDIT.md, dev/SOURCES.md, dev/skill-map.md, dev/taskcommit.md, dev/backlog/PROTOCOL.md, dev/backlog/templates/commit.md, .github/*, etc.) and lane logs AR-A2, AR-B1, AR-B2, AR-B3; none are touched by this lane.

Result: both files now point at `dev/decisions.md` entry 29; sections 10-12 removed; section 9 reduced to a two-sentence pointer; validator 0 errors.

STATUS: DONE
cost: in=16000 out=1800 (estimate)

# FU-S1 skill set and map edit

Files changed: `dev/skill-set.md`, `dev/skill-map.md`.

## Edits and checks

- `dev/skill-set.md`: removed the four rows of skills with no folder under `skills/`. From the New skills table: `kernel-oops-triage`, `user-core-analysis`, `debug-artifact-building`. From the added list: `log-triage`. They now appear only in the new section.
- `dev/skill-set.md`: final line now reads `Final set: 19 skills, one folder each under skills/.` (grep `23 skills` -> none in either file).
- `dev/skill-set.md`: added `## Planned, not built` listing the four names with their old scope text.
- `dev/skill-set.md`: deleted `## Runbooks`, `## T002 deletion list` and the sentence `Skills, scripts/install.sh and docs/INSTALL.md stay.` (grep `T002 deletion list` -> none).
- `dev/skill-set.md`: kept `### Correction after the log-inspection analysis`. It still names things that exist: the six runbooks under `dev/research/recovered/`, `dev/log-inspection.md`, commit `9cc9291`, and tasks T153/T157/T159.
- `dev/skill-set.md`: checked each remaining name against `ls skills`: all 19 folders appear once each as a skill row. Note: `hardware-memory-evidence`, `kernel-hang-analysis`, `package-and-livepatch-forensics`, `stuck-process-debugging` and `support-archive-reading` also occur a second time in retained prose (a Why cell and the Overlap rule), which this task did not allow changing.
- `dev/skill-map.md`: heading changed to `## 1. Per skill (skills of `dev/skill-set.md`)`. Nothing else changed.

## Other lanes

`git status --short` shows other modified/untracked paths that are not mine: `LICENSE`, `dev/adr/0005`, `0007`, `0009`, `0011`, `0012`, `0013`, `dev/taskcommit.md`, and untracked `dev/logs/FU-A1.md`, `FU-LIC.md`, `FU-R.md`, `FU-T1.md`, `FU-V.md`. My diff touches only `dev/skill-set.md` and `dev/skill-map.md`.

## Validation

`tools/validate.py`: `196 cards, 19 skills: 0 errors, 171 warnings` (the warnings are pre-existing card-size warnings, not caused by this edit).

STATUS: DONE
cost: in=12000 out=1400 (estimate)

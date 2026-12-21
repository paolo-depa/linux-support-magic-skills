# MR-2: fresh review of MR-1 (map residue + gotcha return)

## Verdict
`approved` - both MR-1 changes are true against the tree; no defect found, no edit made.

## Checks
- Five skills (references.txt id lines vs `references/` file count, both committed and clean in `git status`): stuck-process-debugging 9/9, systemd-investigation 12/12, access-control-forensics 8/8, time-dns-tls 6/6, vendor-escalation-package 4/4. Each references.txt has a non-empty hand. Verdicts `built and reviewed` are supported.
- Kept gaps: the SSSD, systemd-resolved and case-summary cards do not exist in `deck/cards/` (`ls deck/cards/*/ | grep -iE 'sssd|resolved|case-summary'` empty) and no references.txt of the three skills matches those words, so the gaps are real and correctly named as postponed.
- Header: `find deck/cards -name '*.md' | wc -l` = 213; topic folders = 13; per-folder counts (binary-analysis 10, debug-artifacts 18, ha-cluster 7, hardware 18, kernel-log 37, live-system 16, packages 5, performance 30, process-core 14, support-bundles 5, system-log 34, time-dns-tls 4, vmcore 15) equal the header text exactly.
- Tally: entries numbered 24 (`^### N.`); verdict lines: 7 can start now, 12 built and reviewed, 5 not assessed, 0 partly, 0 blocked. Matches the count line.
- Gotcha: line `- Frames without libraries: gdb-core-missing-libraries-and-sysroot` is back after the core-file line. The card exists at `deck/cards/process-core/` and is still in references.txt (and step 4). Diff, hunk by hunk: intro, steps 2, 3, 4, 5, 7 lose only filler words ("a", "is", "are", "the", "before gdb"); no card id, no CONFIRM line (step 6 untouched), no `unverified` wording changed. Step 4 order is still kept by "First ... Then ...". Body by the validator measure (`split_front_matter` + `lib.tokens`): 996 (under 1000).
- room/skeleton/validate: `tools/room` whole-file 1120; `skeleton --check`: `23 skills, up to date`; `validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Suite: `Ran 1239 tests` / `OK`.
- Status scope: `git status --short` shows only ` M dev/skill-map.md`, ` M skills/user-core-analysis/SKILL.md`, `?? dev/logs/MR-1.md` (plus this log). The diff of SKILL.md touches only hand-written body (workflow wording and one gotcha line); Cards dealt and Rules are unmoved; `deck/index.jsonl`, `dist/` and every `references/` are untouched. No `__pycache__` left.

## Fixes applied
None.

STATUS: DONE
cost: in=60000 out=4000 (estimate)
- Push done 2026-12-21 at the human's request: b18942c..b2678d3  main -> main

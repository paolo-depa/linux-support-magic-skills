# DH-5: fresh review of DH-4 (doc folds)

Date 2026-12-22. Review only; no edit to the three docs. No network, no git write.

## Verdict
`DH batch: approved`

## Checks
- Fact (a), skill-map notes. T106: `dev/logs/T106.md` and `dev/logs/T111.md` - T111 records "Nine cards" for `stuck-process-debugging` (9 reference files today). T111 also measured the union at build time: 9 + 10 cards, 3 shared, union 16 cards. Today's `skills/*/references/`: `stuck-process-debugging` 9 ids, `kernel-hang-analysis` 10 ids; shared ids (sort, uniq -d): `hung-task-blocked-report-lines-decode`, `hung-task-knobs-and-live-d-state-evidence`, `nfs-hang-d-state-and-killable-waits`; `sort -u` union = 16. The 16-card ceiling is `dev/skill-map.md` line 15. Review of the skill: `dev/logs/T076-e10.md` section "stuck-process-debugging: fixed" (scope names T111). Human decision: `dev/decisions-archive.md` entry 25 (answered 2026-12-03), bullet "`stuck-process-debugging` stays separate from `kernel-hang-analysis` (answers G5 decision 4)". All claims verified.
- Fact (b), worker-brief -B line: advice only, text equals the minimal fix in `dev/logs/RB-4.md` item (j). Consistent with the tools: the tests set `PYTHONDONTWRITEBYTECODE=1` for subprocesses (`tools/test_lane_brief.py`, `test_mkmanifest.py`, `test_claimcheck.py`, `test_eval_export.py` usage line); `dev/backlog/templates/check.md` rule 2 already requires it. The line sits in section 2 right after the "never delete a git-ignored folder" bullet it prevents the need for.
- Fact (c), entry 44 (b): `git log` shows `1678a06 N14-K: check-kmsg B8 user-space tool label and COMMAND_STARTS names`; its `tools/check-kmsg` hunk adds `"stress-ng", "valgrind",`; the current `tools/check-kmsg` line 71 names both inside COMMAND_STARTS. Verified.
- Convention: in all three files the original sentences are intact and each note is appended after them, marked "Note 2026-12-22", "Settled 2026-12-22" or "(note 2026-12-22: ...)". No history rewritten. The Reason cell of skill-map row 2 ("decide again at T106") is kept as the original; the Proposal note states the resolution.
- Scope: `git diff --stat` = decisions.md 1 line, skill-map.md 3 lines (10, 171, 193), worker-brief.md +1; 5 insertions, 4 deletions, three files only. The decisions.md hunk is the entry-44 (b) line alone. Untracked in the tree besides DH-4.md: `dev/logs/RB-6.md` (another lane's log, not part of the DH batch, not reviewed here).
- Form: pipe count of skill-map row 2 is 5 before and 5 after (none added to a cell); no new nesting; the lines read in one pass.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `216 cards, 24 skills: 0 errors, 0 warnings`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1309 tests in 55.616s` / `OK`.

## Fixes applied
None.

STATUS: DONE
cost: in=60000 out=3500 (estimate)

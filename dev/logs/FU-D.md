# FU-D: decisions source repoints, entry 34 pointer and entry 35

## Files changed
- `dev/decisions.md` only (plus this log).

## Edits and checks
1. Line 3, sources sentence: `dev/e3-fact-survey.md` -> `the E3 survey (retired 2026-12-04, in git history)`.
   - check: `git diff` hunk 1 shows only this line; grep `e3-fact-survey` line 3 -> no match.
2. Entry 3 (line 17): `in dev/e3-fact-survey.md` -> `in the E3 survey (retired 2026-12-04, in git history)`.
   - check: `git diff` hunk 2 shows only this line.
3. Entry 19 (line 118): `dev/e10-fact-survey.md section 4` -> `the E10 survey (retired 2026-12-04, in git history) section 4`.
   - check: `git diff` hunk 3 shows only this line; grep `e10-fact-survey` -> no match.
4. Entry 34 Status line (line 305): appended ` Its open items (a) to (h) are answered in entry 35.` after `as lettered bullets:`.
   - check: `git diff` hunk 4 shows the same line plus the appended sentence only.
5. Entry 35 appended after entry 34 in the same format (numbered title, Context, Options and status as bullets, Recommendation, Status).
   - check: `grep -c '^[0-9]\+\. ' dev/decisions.md` -> 35; last headings are 33, 34, 35 at lines 294, 301, 315.

## Fact checks against the named logs
- push: `git rev-list --count 7ffa153..33d286a` -> 23; `git log -1 --oneline origin/main` and `git log -1 --oneline 7ffa153` -> `33d286a` / `7ffa153`. CONFIRMED.
- (a) LICENSE: `sed -n 12p LICENSE` -> `... see SOURCES.md and dev/adr/0001-...`; FU-LIC.md notes the same remaining root-path mismatch. CONFIRMED.
- (b) 19 skills, four under "Planned, not built", skill-map section 1 title: FU-S1.md. CONFIRMED.
- (c) surveys retired, evidence in git history, `dev/logs/E5-S0.md` and `dev/logs/E10-S0.md`: FU-E1.md and both files exist. CONFIRMED.
- (d) six ADR notes, 0009 also e10: FU-A1.md. CONFIRMED.
- (e) empty `scripts/` removed: FU-R.md and `test -e scripts` -> absent. CONFIRMED.
- (i) taskcommit hard-coded-tests line fixed: FU-T1.md and `grep` line 109. CONFIRMED.
- (f) and (h): the named source `dev/logs/FU-C0.md` does NOT exist at edit time, and `tools/_lib.py` still defines `Card.topic` (line 21). Both facts are recorded as the goal states them (the tool round is described as "below", i.e. future); they could not be checked against the named log. This is a gap, not a contradiction with the logs that exist.

## Acceptance conflict (for the orchestrator)
- `grep -n -E 'e3-fact-survey|e5-fact-survey|e10-fact-survey' dev/decisions.md` still matches line 308: entry 34 bullet (c) names `dev/e3-fact-survey.md`, e5 and e10.
- That line is outside edits 1 to 3; the goal says "Do not renumber, delete or reword any other entry or line" and "entries 1 to 34 otherwise unchanged", so I left it as history. The acceptance clause "grep ... finds nothing" can be met only by rewording entry 34 bullet (c), which the goal forbids. The two clauses cannot both hold; flagged for a human decision.

## Other checks
- `git diff --stat dev/decisions.md` -> 20 insertions, 4 deletions (the three repoints, the entry 34 Status line, entry 35).
- Plain Markdown: no table added, no pipe in a cell, no nesting deeper than two bullet levels.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (pre-existing).
- `git status --short` shows `dev/decisions.md` as mine; other modified/untracked paths (LICENSE, six ADRs, dev/skill-set.md, dev/skill-map.md, dev/taskcommit.md, tools/kmsg-check/sources.txt, deleted surveys, other FU logs) belong to other lanes, not this task.

Result: three mentions repointed, entry 34 pointer appended, entry 35 added; one acceptance clause conflicts with the no-rewording rule (line 308) and is reported above. No file outside the allowed set touched.

STATUS: DONE
cost: in=26000 out=4200 (estimate)

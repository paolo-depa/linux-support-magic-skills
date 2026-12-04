# N1-B editor lane: remove e11/e12 fact-survey files

Task N1-B. Lane: N1-B. Role: editor. Tier: L.

Goal: delete exactly dev/e11-fact-survey.md and dev/e12-fact-survey.md; their
history stays in git. This goal overrides the editor "delete nothing" rule for
these two files only. May change only: the two survey files and this log.

## Edits

### Pre-delete fact check (the only facts used)

Ran `grep -rn 'e11-fact-survey' tools/` and `grep -rn 'e12-fact-survey' tools/`.
Both returned no match (grep exit code 1 = no lines matched). So no file under
tools/ names either survey file by literal name: no tool and no test reads them.

- tools/lane_brief reads dev/*-fact-survey.md by glob, not by these literal
  names; that is on purpose and stays unchanged. The grep above finds no
  literal reference, which is the expected state.
- The tests build their own surveys and do not reference these two files; they
  stay unchanged.
- Mentions of these files in other pages are left as history; none edited.

### Deletions

- Deleted dev/e11-fact-survey.md. Check: `git status --short` shows
  ` D dev/e11-fact-survey.md` (deleted, still in git history).
- Deleted dev/e12-fact-survey.md. Check: `git status --short` shows
  ` D dev/e12-fact-survey.md` (deleted, still in git history).

Scope check: `git status --short` shows other ` M` card and skill files and
untracked `dev/logs/N1-A.md` / `dev/logs/N1-V.md`. Those belong to other lanes
editing in parallel; none are mine. This lane touches only the two deletions
and this log.

## Verification

- `PYTHONDONTWRITEBYTECODE=1 python3 tools/test_lane_brief.py`:
  `Ran 17 tests ... OK`, exit 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py`:
  `196 cards, 19 skills: 0 errors, 170 warnings`, exit 0. The warnings are
  pre-existing token-budget and CONFIRM-heuristic notes on unrelated cards, not
  caused by this lane.
- No file under tools/ names either survey file (grep, exit 1 both times).
- Both files are gone; only their git history remains.

Result: two survey files deleted; grep and validator clean; test passes.

STATUS: DONE
cost: in=12000 out=1500 (estimate)

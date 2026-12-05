# N2-ED: point three pages at the network rule

Task N2-ED. Lane: N2-ED. Goal: replace the old local-only wording in three pages with a pointer to the network rule in `dev/worker-brief.md` section 1.
May change only: dev/backlog/review-core.md, dev/skeleton.md, dev/lane-brief.md, dev/logs/N2-ED.md
Fact sources: `dev/worker-brief.md` section 1 (the network rule); the four described lines.

## Edits

| File | Line | Change | Check |
|---|---|---|---|
| dev/backlog/review-core.md | 7 | Kept the local-source list, added public pages read by HTTPS GET or web search under the network rule of `dev/worker-brief.md` section 1, and the unstored-page rule (only `unverified`, Quote `none`); still one bullet. | `grep -n "Use local sources only"` finds nothing; `grep -n "network rule"` finds the line. |
| dev/skeleton.md | 42 | Replaced the local-only sentence: the network rule of `dev/worker-brief.md` section 1 (and PROTOCOL.md Hard stops) binds those who build this repo; a skill runs on an analysis host and may install a debug package behind CONFIRM. | `grep -n "No local-only line"` finds nothing; `grep -n "network rule"` finds the line. |
| dev/lane-brief.md | 39 | Changed "the fetch list" to "open items". | diff shows the single word change. |
| dev/lane-brief.md | 151 | Added "a public page read under the network rule of `dev/worker-brief.md` section 1" to the Source options. | `grep -n "public page read under the network rule"` finds the line. |

## Checks

- `git diff --numstat` for my files: `1 1 dev/backlog/review-core.md`, `2 2 dev/lane-brief.md`, `1 1 dev/skeleton.md`; the only other tracked change is `dev/e4a-fact-survey.md` (`40 0`), which another lane edits.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/test_lane_brief.py` exit 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/test_skeleton.py` exit 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/validate.py` exit 0: 209 cards, 19 skills: 0 errors, 180 warnings.

Result: the four lines are changed as asked and nothing else tracked is mine.

STATUS: DONE
cost: in=9000 out=700 (estimate)

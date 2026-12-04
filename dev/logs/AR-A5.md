# AR-A5 stale statements in docs, AUDIT, SOURCES, commit template, taskcommit doc

Lane AR-A5, tier M, editor. Facts from the five named files, `dev/adr/0004-rag-corpus-of-cards.md`, `tools/build.py --help` and `git ls-files`.

## Edits and checks

1. `docs/INSTALL.md` line 77: dropped the T095/old-runbook-tree note; now says the build copies the cards named in each skill's `references.txt` from `deck/cards/` into `references/` as real files and then writes the archives, so the checkout must hold `deck/cards/` (wording from `tools/build.py --help`). Check: `grep -n "references.txt" docs/INSTALL.md` -> line 77.
2. `dev/AUDIT.md` line 3: `docs/adr/0002-runbooks-with-fixed-template.md` -> `dev/adr/0002-runbooks-with-fixed-template.md`. Check: `git ls-files dev/adr/` lists that path; `git diff dev/AUDIT.md` shows one line, unchanged otherwise. Check: `grep -n "dev/adr/0002" dev/AUDIT.md` -> line 3.
3. `dev/SOURCES.md` line 3: "Every runbook lists its own primary sources" -> "A card may list its own primary sources in front matter (`sources:`); the field is optional (ADR 0004, decision 4)." Line 16: removed the missing `docs/runbook-template.md` from the row, keeping `AGENTS.md`. Check: `ls docs/` shows only `INSTALL.md`; `grep -n "runbook-template" dev/SOURCES.md` -> no match.
4. `dev/backlog/templates/commit.md` line 7: "Planned: `tools/taskcommit` will run these steps; this template stays until it exists." -> "`tools/taskcommit` runs these steps; this template describes them." Check: `grep -n "taskcommit" dev/backlog/templates/commit.md` -> line 7.
5. `dev/taskcommit.md`: deleted the bullet stating that `commit.md` and `worker-brief.md` are untracked. Check: `git ls-files dev/backlog/templates/commit.md dev/worker-brief.md` shows both tracked; `grep -n "untracked now" dev/taskcommit.md` -> no match.

No other line of `dev/AUDIT.md` was touched; no change outside the five permitted files.

## Verification

- `python3 tools/test_mkprompt.py` -> 11 tests OK, exit 0.
- `python3 tools/test_taskcommit.py` -> 19 tests OK, exit 0.
- `python3 tools/validate.py` -> 196 cards, 19 skills: 0 errors, 171 warnings (pre-existing token-budget warnings).
- `git status --short` shows other lanes' modified/untracked files (`.gitattributes`, `.github/*`, `CONTRIBUTING.md`, `dev/logs/AR-A4.md`, `dev/logs/AR-V.md`); none of them are mine.
- Repo-wide grep for the removed sentences (`T095 rewrites`, `untracked now`, `docs/adr/0002`, `runbook-template`, `Every runbook lists`, `will run these steps`) finds no match in the edited files; remaining hits are ADR 0002's own historical text and old `dev/logs/T003.md`, `T005.md` entries, which are outside this task.

## Result

Five stale statements corrected; checks pass.

STATUS: DONE
cost: in=9200 out=1450 (estimate)

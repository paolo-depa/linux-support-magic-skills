# Editor template

Task TASK_ID. Lane: LANE. Goal: GOAL
May change only: FILES_MAY_CHANGE
Fact sources (the only facts you may use): FACT_SOURCES
Acceptance: ACCEPTANCE

You edit non-card files: docs, INDEX, decisions, protocol. Make no change beyond the listed edits.

Steps:
1. Read `dev/worker-brief.md`.
2. Make exactly the edits GOAL lists, and no other change.
3. Check each edit with `grep`; check with `git status --short` that no file outside FILES_MAY_CHANGE is yours (a path another lane changed is not yours: name it in the log).
4. Run `tools/validate.py` once at the end; it must report 0 errors.
5. Write your log, at the path FILES_MAY_CHANGE names (`dev/logs/TASK_ID.md`), starting with an H1 title line: the files changed, each edit with its check, the validator result. End it with one `STATUS:` line and one cost line `cost: in=<integer> out=<integer> (estimate)`.
6. Delete nothing in the repository, not even a git-ignored folder such as `tools/__pycache__`. Do not commit.

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, the files changed, the validator result, files removed. Or `BLOCKED_TOO_COMPLEX: <reason>` or `ESCALATE: <tier> - <reason>`.

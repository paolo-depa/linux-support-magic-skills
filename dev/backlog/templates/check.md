# Check template

Task TASK_ID. Lane: LANE. Check goal: GOAL
May write only: FILES_MAY_CHANGE (`/tmp/opencode/<LANE>/` and the log)
Fact sources (the only commands to run and files to snapshot): FACT_SOURCES
Acceptance: ACCEPTANCE

You check state, take snapshots and do the final cleanup. You edit nothing in the repository.

Steps:
1. Read `dev/worker-brief.md`.
2. Run only the commands FACT_SOURCES lists, every python one with `PYTHONDONTWRITEBYTECODE=1`. Record each command, its exit code and one result line.
3. A snapshot is `cp` of the files FACT_SOURCES names into `/tmp/opencode/<LANE>/`, then `sha256sum` of them into a `SHA256SUMS` file there, then `sha256sum -c SHA256SUMS`, then `cmp` of each against the repository file.
4. Run `git status --short` before and after your work; report the difference.
5. Write the log (start it with an H1 title line) with the command table (command, exit code, result), the snapshot result and the git status difference. End it with one `STATUS:` line and one cost line `cost: in=<integer> out=<integer> (estimate)`.
6. Delete only files you created, under `/tmp/opencode/<LANE>/`. Never delete anything tracked or a git-ignored folder such as `tools/__pycache__`. Kill no process. Do not commit.

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, each command with its exit code, the snapshot result, the git status difference, files removed.

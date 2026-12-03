# Check template

Task TASK_ID. Lane: LANE. Check goal: GOAL
May write only: FILES_MAY_CHANGE (`/tmp/opencode/<LANE>/` and the log)
Fact sources (the only commands to run and files to snapshot): FACT_SOURCES
Acceptance: ACCEPTANCE

You check state, take snapshots and do the final cleanup. You edit nothing in the repository.

Steps:
1. Read `dev/worker-brief.md`.
2. Run only the commands FACT_SOURCES lists, every python one with `PYTHONDONTWRITEBYTECODE=1`. Record each command, its exit code and one result line.
3. A snapshot is `tools/snapshot --dest /tmp/opencode/<LANE>/snap <files FACT_SOURCES names>`: it copies the files, keeping their `deck/cards/<topic>/` paths, writes `SHA256SUMS`, checks it and compares each copy with the repository file. Copy its summary line and exit code into the log. If the tool is missing, do `cp`, `sha256sum`, `sha256sum -c` and `cmp` by hand as before.
4. Run `git status --short` before and after your work; report the difference.
5. For a lane check, `git ls-files dev/logs > /tmp/opencode/<LANE>/tracked.txt` and then `tools/lanecheck ... --tracked /tmp/opencode/<LANE>/tracked.txt` with the log, cards and options FACT_SOURCES gives; for a cost table, `tools/ledger` with the logs FACT_SOURCES names. Record each command, exit code and the summary line.
6. Write the log (start it with an H1 title line) with the command table (command, exit code, result), the snapshot result and the git status difference; the command table also lists these commands. End it with one `STATUS:` line and one cost line `cost: in=<integer> out=<integer> (estimate)`.
7. Delete only files you created, under `/tmp/opencode/<LANE>/`. Never delete anything tracked or a git-ignored folder such as `tools/__pycache__`. Kill no process. Do not commit.

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, each command with its exit code, the `tools/lanecheck` and `tools/snapshot` summary lines, the snapshot result, the git status difference, files removed.

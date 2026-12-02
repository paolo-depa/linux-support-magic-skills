# Writer template

Task TASK_ID. Lane: LANE. Goal: GOAL
May change only: FILES_MAY_CHANGE
Fact sources (the only facts you may use): FACT_SOURCES
Acceptance: ACCEPTANCE

Steps:
1. Read `dev/worker-brief.md`. Show the task row with `tools/task TASK_ID`. Read the survey section named in the row. Read nothing else.
2. Design the card split first. Aim at about 550 tokens per card so review fixes fit under 700; if a card would pass 700 tokens, split it or stop with `STATUS: BLOCKED_TOO_COMPLEX`.
3. Write each card. Take every fact from FACT_SOURCES; where none exists write `not checked` or tag `unverified`.
4. Per card, run `tools/validate.py`, then `tools/check-man --offline` or `tools/check-kmsg --offline` as the task needs. Never run them without `--offline`. Set tags by the brief, not stronger than the tool proposes.
5. Per card, append to `dev/logs/TASK_ID.md` at once: a claims table (claim, source, provable locally yes or no, tag). For each kernel claim it names the exact `tools/kgrep` command and its per-tag result; for each host claim the exact command or man page.
6. Draft retrieval check, after the cards validate. Write the draft questions to `/tmp/opencode/<LANE>/Q.jsonl`, then run:
   - `python3 tools/export.py --out /tmp/opencode/<LANE>/index.jsonl` (never the default path)
   - `python3 tools/eval.py --chunks /tmp/opencode/<LANE>/index.jsonl --questions /tmp/opencode/<LANE>/Q.jsonl --show-misses`
   Log the misses in `dev/logs/TASK_ID.md`. A miss is reported, not fixed by editing the card to fit.
7. End the log with one `STATUS:` line and one cost line, marked as an estimate.
8. Never write `deck/index.jsonl`; `tools/export.py` runs only with `--out` under `/tmp/opencode/`. Do not run `tools/build.py`. Do not commit.

Reply: `DONE`, the cards with token counts, validator result, the claims you could not check, temporary files removed. Or `BLOCKED_TOO_COMPLEX: <reason>` or `ESCALATE: <tier> - <reason>`.

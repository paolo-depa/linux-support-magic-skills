# Writer template

Task TASK_ID. Lane: LANE. Goal: GOAL
May change only: FILES_MAY_CHANGE
Fact sources (the only facts you may use): FACT_SOURCES
Acceptance: ACCEPTANCE

Steps:
1. Read `dev/worker-brief.md`. Show the task row with `tools/task TASK_ID`. Run `tools/lane-brief LANE`: it prints the survey's shared rules and your lane's blocks. Read that output, not the survey file. If it exits with an error, do not read the survey: write `STATUS: NEEDS_INPUT: lane-brief` with its error line and stop. Read nothing else.
2. Design the card split first. Hard limit 560 tokens per card on the validator's measure (characters divided by 3.5), so review fixes fit under 700. A card that would pass 560: split it, or stop with `STATUS: BLOCKED_TOO_COMPLEX`. Never cut sourced content to fit. Measure each card with `tools/room` before the validator run.
3. Write each card. Take every fact from FACT_SOURCES; where none exists write `not checked` or tag `unverified`.
4. Per card, run `tools/validate.py`, then `tools/check-man --offline` or `tools/check-kmsg --offline` as the task needs. Never run them without `--offline`. Their report goes under `/tmp/opencode/` (the default of `tools/check-man` after WF4-5); a `dev/logs/man-check-*` file that you find in `git status` is not yours: name it in the log and leave it. Set tags by the brief, not stronger than the tool proposes.
5. Per card, append to your log at once a claims table with exactly these columns:
   `| Claim | Source | Provable locally? | Quote | Command and result | Tag |`
   - Claim: start with an id (`C1.`); one claim per row; two quotes for one claim means two rows.
   - Quote: `man: <page> :: "<string>"` or `file: <path> :: "<string>"`, where the string is a fragment of at most 15 words copied as it stands in the local page, without `"` or `|`. Write `none` for a kernel claim (its `tools/kgrep` command and per-tag result go in Command and result) and for any claim with no local page.
6. Self-check, per card, before the tool run: read each claim again next to its Quote. Cut or narrow every claim that says more than the quote does (words such as any, all, only, always, a default, a version, a family). Then run `tools/hedgelint <card file>` for each card (a report; it never fails). Re-read every `FLAG` line against the Quote and narrow or cut the sentence; a `HEDGED` line needs no change; list the count of `FLAG` lines you left, with the reason, in the log. A meaning you know but the page does not state: remove it, or write `not checked` or tag `unverified`.
7. Run `tools/claimcheck <your log>`. Fix every `missing` and `no-page` row: re-read the page, narrow the claim or correct the quote; never change a quote to fit a claim you did not read. Cut every `LONG` quote to the fact. Finish only when it exits 0; exit 2 means a malformed table or Quote token, and the message names FILE:LINE. A `no-quote` row may stay only with tag `unverified`; name those claims in your reply. The tool proves that the quote occurs in this host's page, not that the claim is right or that other families agree.
8. Draft retrieval check, after the cards validate. Write the draft questions to `/tmp/opencode/<LANE>/Q.jsonl`, then run:
   - `python3 tools/export.py --out /tmp/opencode/<LANE>/index.jsonl` (never the default path)
   - `python3 tools/eval.py --chunks /tmp/opencode/<LANE>/index.jsonl --questions /tmp/opencode/<LANE>/Q.jsonl --show-misses`
   Log the misses in your log. A miss is reported, not fixed by editing the card to fit.
9. End the log with one `STATUS:` line and one cost line, marked as an estimate. Then run `tools/lanecheck --log <your log> --claimcheck --no-stray <your card files>` and fix every FAIL line before you reply; the stray check is for the orchestrator.
10. Never write `deck/index.jsonl`; `tools/export.py` runs only with `--out` under `/tmp/opencode/`. Do not run `tools/build.py`. Do not commit.

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, the cards with token counts, validator result, `tools/claimcheck` counts, `tools/hedgelint` FLAG count, the claims you could not check, temporary files removed. Or `BLOCKED_TOO_COMPLEX: <reason>` or `ESCALATE: <tier> - <reason>`.

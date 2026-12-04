# WF5-R review of the workflow v5 documents (fresh H session, 2026-12-04)

One fresh reviewer lane; documents only, no card or tool.

## Lane REV

Checks run in the order of the brief. Result: no authority problem; the runner rule agrees across all files; small wording and truth defects fixed in six files. `tools/validate.py`: 196 cards, 19 skills, 0 errors (171 warnings, none new). `python3 tools/test_mkprompt.py`: 11 tests OK. `tools/mkprompt runner` and `tools/mkprompt reviewer2` built into scratch files: exit 0, reply-cap line last (scratch files removed).

1. Authority: no sentence touches the ADR list. The AGENTS.md sentence that weaker-tier work enters the deck only after the strongest tier logs `approved` or `fixed` is intact: PROTOCOL.md says the strongest-tier reviewer "still gives every card's verdict" and reviewer2.md keeps the verdict step. No tool, card, skill, schema, topic or ADR changed (git status shows only the listed documents plus WF5 logs).
2. Consistency: runner.md, reviewer2.md, PROTOCOL.md, decisions entry 33, checklist and review-core agree on the runner rule and on `SKIPPED` and `skipped=<n>`. Old-rule places found by grep (no edit; outside my list or history): `dev/decisions.md` entries 29 (D1 listed open), 30 ("D1 to D4 of entry 29 stay open") and 31 ("D1 to D3 ... still open") are dated history and entry 33 answers D1; `dev/workflow-v4.md` lines 643 to 703 call D1 open (a dated design page); `dev/backlog/EXECUTION.md` H-2P row says the runner "executes every command of a claims table" (still true: commands only). `tools/` has no text of the old rule. `tools/` has no reader of the `trial:` line.
3. Truth: `tools/lanecheck --limit 700 --no-stray` exists (`--limit` 1 to 700, `--no-stray`). `tools/ledger`, `tools/mkprompt ROLE LANE TASK` (roles come from the templates folder) and `tools/fetch-sources` exist as named; `tools/fetch-sources` decodes every body as UTF-8 and refuses the rest, so "a PDF or any binary file" is right. Manifest rows are marked `yes` or `no`, and a `-` URL needs `no` and `-` (so "NOT APPROVED" is survey wording). The audit table `| Old claim | New claim | Source |` under `## <id>` with an H1 first matches `dev/taskcommit.md` and `dev/worker-brief.md`. review-core is 2094 characters, about 600 tokens (limit 650); handoff.md about 1 page.

## dev/backlog/review-core.md: fixed
- Title and intro said "every pass-2 and card-reviewer lane", but only reviewer2.md points here. New: "every pass-2 reviewer lane", with the pointer to reviewer2.md.
- Log path `/tmp/opencode/<LANE>/log.md` was stated as fixed while reviewer2.md step 6 says `dev/logs/TASK_ID.md`. New: the file the dispatch prompt names (a lane file that taskcommit merges); same for the audit file. Why: the two files disagreed.
- Old: "a state-changing step outside Pitfalls or without a `CONFIRM WITH HUMAN` line". New: "a state-changing command with no `CONFIRM WITH HUMAN: <impact>` line before it". Why: "outside Pitfalls" is in no card-spec or AGENTS.md rule; card-spec says a step that changes state is preceded by the line.
- Old: "write questions" under Never. New: "write or change a question unless the prompt names the question draft". Why: reviewer2.md lets the reviewer edit a question draft.

## dev/backlog/handoff.md: fixed
- Save path `dev/logs/<EPIC>-H<n>.md` became `dev/logs/<EPIC>-handoff-<n>.md`. Why: `H1` to `H9` are the names of H-tier runs in EXECUTION.md.

## dev/backlog/EXECUTION.md: fixed
- Rule 10: "every row NOT APPROVED, a URL only when a local file names it" became: manifest `dev/fetch/<name>.txt`, every row marked `no`, a `-` URL and destination unless a local file names the address. Why: `tools/fetch-sources` accepts only `yes` or `no`, and `-` rows are its own form.
- Rule 10: "`tools/fetch-sources` runs" became "(rows changed to `yes`), a human or network-enabled orchestrator runs `tools/fetch-sources` (rule 9)". Why: the passive wording hid rule 9.
- Status line, Runs row ("E13 done and pushed": `git status -sb` shows main level with origin/main), rules 11 and 12: approved. Rule 11 fits PROTOCOL's two attempts per tier.

## dev/backlog/templates/survey.md: fixed
- "If the epic has no source inventory yet" (not decidable by the worker) became "If the task is the source inventory of a new epic". Added: a draft `dev/fetch/<name>.txt` with every row marked `no`, only if the prompt names the file. Why: rule 10 asks for a draft manifest that the template did not mention.

## dev/backlog/templates/runner.md: fixed
- Not-run list "a kernel claim" became "a kernel claim with no command". Why: a kernel claim with a runnable command (for example `tools/kgrep`) is runnable under step 2; the old text would also have labelled it "quote-only".

## dev/backlog/templates/reviewer2.md: fixed
- SKIPPED row sentence now adds "(use `tools/kgrep` for a kernel claim)". Why: kernel claims are SKIPPED now, and step 2 named kgrep only for CANNOT-RUN rows.
- The `review-core.md` read step and the no-AGREE-row calibration rule: approved.

## dev/backlog/PROTOCOL.md: approved
Runner paragraph is consistent with decision 33 and keeps the verdict rule.

## dev/orchestrator-checklist.md: approved
D1 answered, D2 left open, D3 and D4 untouched: matches entry 33.

## dev/decisions.md: approved
Entry 33 only; it records what the human decided and keeps D2 to D4 open.

## For the human
- Entries 29, 30, 31 of `dev/decisions.md` and `dev/workflow-v4.md` still say D1 is open. I left them (dated history; the brief limits decisions.md to entry 33). Say if you want a one-line "answered in entry 33" pointer in entry 29.
- Rule 11 says a non-L worker is "resumed once in the same session"; whether the provider allows a resume after a rate limit was not checked.
- The reviewer2 trial line still uses `reran=1-per-card`; with SKIPPED rows the runner trial lines are not comparable with the E13 trial lines (all rows run).

Result: DONE, six files fixed, three approved.

lane-cost: in=260000 out=14000 (estimate)

STATUS: DONE
cost: in=260000 out=14000 (sum of the lane estimates)

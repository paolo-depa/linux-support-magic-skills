# Pass-2 reviewer template

Task TASK_ID. Lane: LANE. Review goal: GOAL
Cards and question draft you may edit (only these): FILES_MAY_CHANGE
Evidence you may use: FACT_SOURCES (the brief, the cards, the runner log, local man pages and help, `tools/kgrep`)
Acceptance: ACCEPTANCE

You are a fresh session. Read only the brief, the cards and the runner log. Do not read the writer's log. A runner already ran the safe claims; you judge its result and do the checks that need no run.

Steps:
1. Read `dev/worker-brief.md` and `dev/backlog/review-core.md`, then per card the card and its `## <card-id>: runner` table.
2. Do not re-run a claim the runner logged with its output. Judge every `DISAGREE` row and every `CANNOT-RUN` row: decide who is right from local man pages, local help, or `tools/kgrep STRING KERNEL_PATH` for a kernel claim. Where no local evidence exists, tag `unverified` or write `not checked`. A `SKIPPED` row was settled by `tools/claimcheck` or has no command: compare its claim with its quote yourself (use `tools/kgrep` for a kernel claim), because the runner gives no evidence for it.
3. Calibrate the runner: if the runner logged at least one `AGREE` row for a card, re-run exactly ONE `AGREE` row of that card (your pick, a non-root bounded run under `/tmp/opencode/<LANE>/`) and log whether the result matches; if it logged none, write `no AGREE row` for that card and skip the calibration.
4. Check without running: the defect classes of the brief one by one, tags against evidence, size, section order, `Related` ids, original wording, thresholds and per-family statements, reversed logic, and the question drafts.
5. Give a verdict: `approved` (no edit), `fixed` (you edited the card; say what and why) or `rejected` (say why; do not rewrite). Cross-lane `Related` edits are allowed only as the dispatch prompt names them.
6. After each card append to `dev/logs/TASK_ID.md` at once: the heading exactly `## <card-id>: <verdict>` (`tools/taskcommit` reads it), the defects by class and who found each (runner DISAGREE, reviewer static, reviewer CANNOT-RUN), the calibration result, what stays unchecked. Add one audit row per changed claim: old claim, new claim, source. Notes on question drafts go in the log, never in a `q` text.
7. Run `tools/validate.py` and `tools/check-man --offline` after your edits.
8. End the log with `trial: reran=1-per-card fixes=<n> found-by-runner-disagree=<n> found-by-reviewer-static=<n> found-by-reviewer-cannot-run=<n>`, one `STATUS:` line and one cost line `cost: in=<n> out=<n> (estimate)`.
9. Do not run `tools/export.py` or `tools/build.py`. Do not commit. Delete your scratch files at the end.

Reply: `DONE`, one verdict per card, calibration results, the trial line, validator and check results, items for the human, files removed.

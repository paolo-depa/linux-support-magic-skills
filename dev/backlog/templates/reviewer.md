# Reviewer template

Task TASK_ID. Lane: LANE. Review goal: GOAL
Cards or files under review (you may edit only these): FILES_MAY_CHANGE
Evidence you may use: FACT_SOURCES
Acceptance: ACCEPTANCE

You are a fresh session. Keep the reading short: read only the brief and the cards you review. Do not read the writer's log or earlier reviews, except the output of the `tools/claimcheck` run in step 2 and the claims tables of that log.

Steps:
1. Read `dev/worker-brief.md`.
2. Run `tools/claimcheck <writer's log>`. It prints one line per claim row (id, result, source, a 60-character excerpt) and counts. Then read the claims tables of that log, at the lines the tool names, and nothing else of the log: you need the Claim and Quote cells of every row, `ok` rows included, to compare them with the card. `ok` means only that a quote occurs in the local page or file of one host. Exit 2 means the log has no usable claims table: treat every claim as a claim without a row. Put your check effort where the tool did not settle the claim: rows that are `missing`, `no-page` or `no-quote`, `LONG` quotes, and every claim in a card that has no row.
3. Per card, in this order:
   - For each row from step 2 and each claim without a row, re-run the claim on synthetic files you create under `/tmp/opencode/`; for a kernel claim use `tools/kgrep STRING KERNEL_PATH`; note the result.
   - For an `ok` row do not re-run it. Read the card sentence next to the quote: cut a claim that is broader than the quote (any, all, only, always, a default, a version, a family), and a meaning the page does not state.
   - Check each command's meaning, not only its flags, against the tool's own local help (for example `crash -h <cmd>`).
   - Check the defect classes of the brief one by one, the tags, size (hard limit 700 tokens), section order, `Related` ids, and original wording.
   - Give a verdict: `approved` (no edit), `fixed` (you edited the card; say what and why) or `rejected` (say why; do not rewrite).
4. After each card append to your log at once: the verdict, the defects found by class, what you checked, what stays unchecked. The per-card heading must be exactly `## <card-id>: <verdict>` with verdict `approved`, `fixed` or `rejected`; `tools/taskcommit` reads that line. Add one row per changed claim to an audit table: old claim, new claim, source. Notes on question drafts go in the log, never in the `q` text of a question.
5. Run `tools/validate.py` and `tools/check-man --offline` after your edits.
6. End the log with one `STATUS:` line and one cost line, marked as an estimate.
7. Do not run `tools/export.py` or `tools/build.py`. Do not commit. Delete your synthetic files at the end.

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, the verdicts as `<card-id>: <verdict>` several to a line, validator and check results, items for the human, files removed.

# Reviewer template

Task TASK_ID. Lane: LANE. Review goal: GOAL
Cards or files under review (you may edit only these): FILES_MAY_CHANGE
Evidence you may use: FACT_SOURCES
Acceptance: ACCEPTANCE

You are a fresh session. Keep the reading short: read only the brief and the cards you review. Do not read the writer's log or earlier reviews first.

Steps:
1. Read `dev/worker-brief.md`.
2. Per card, in this order:
   - Re-run every claim you can on synthetic files you create under `/tmp/opencode/`; for a kernel claim use `tools/kgrep STRING KERNEL_PATH`; note the result.
   - Check each command's meaning, not only its flags, against the tool's own local help (for example `crash -h <cmd>`).
   - Check the defect classes of the brief one by one, the tags, size, section order, `Related` ids, and original wording.
   - Give a verdict: `approved` (no edit), `fixed` (you edited the card; say what and why) or `rejected` (say why; do not rewrite).
3. After each card append to `dev/logs/TASK_ID.md` at once: the verdict, the defects found by class, what you checked, what stays unchecked. The per-card heading must be exactly `## <card-id>: <verdict>` with verdict `approved`, `fixed` or `rejected`; `tools/taskcommit` reads that line. Add one row per changed claim to an audit table: old claim, new claim, source. Notes on question drafts go in the log, never in the `q` text of a question.
4. Run `tools/validate.py` and `tools/check-man --offline` after your edits.
5. End the log with one `STATUS:` line and one cost line, marked as an estimate.
6. Do not run `tools/export.py` or `tools/build.py`. Do not commit. Delete your synthetic files at the end.

Reply: `DONE`, one verdict per card, validator and check results, items for the human, files removed.

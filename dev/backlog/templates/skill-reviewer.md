# Skill-reviewer template

Task TASK_ID. Lane: LANE. Review goal: GOAL
Skills under review (you may edit only these): FILES_MAY_CHANGE
Evidence you may use: FACT_SOURCES
Acceptance: ACCEPTANCE

You are a fresh session. Read only the brief, the skills, their dealt cards and `dev/skill-map.md`.

Steps:
1. Read `dev/worker-brief.md`.
2. Per skill, read each dealt card and check: every Workflow step uses the right cards and relays that card's `CONFIRM WITH HUMAN` line; no step states a fact not in a dealt card; every dealt card is named.
3. Each Gotcha: a short pointer to card ids that restates nothing; a reversed or invented trap is a defect.
4. Check the description: trigger first, double-quoted, under 300 characters, not overlapping a sibling's trigger in `dev/skill-map.md`. Check the standard `Rules` lines come first and intact, the `#!` headers and topics, the body at most 1,000 tokens, and no fact the deck lacks.
5. Give each skill a verdict `approved`, `fixed` or `rejected` under the heading exactly `## <skill-name>: <verdict>`. Per fixed skill add an audit file with a `## <skill-name>` heading and a table `| Old claim | New claim | Source |`.
6. Per skill, log two routing scenarios: one message that should trigger it, one near miss with the skill that should win.
7. Run `python3 tools/skeleton --check`, `python3 tools/build.py --check` and `tools/validate.py`.
8. End the log with one `STATUS:` line and one cost line. Kill no process; delete only your own files. Do not commit.

Reply in at most 8 lines; the details are in the log. `DONE`, the verdicts as `<skill-name>: <verdict>`, check results, files removed.

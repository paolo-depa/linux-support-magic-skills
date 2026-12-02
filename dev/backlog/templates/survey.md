# Survey template

Task TASK_ID. Lane: LANE. Survey goal: GOAL
Write only: FILES_MAY_CHANGE
Material you may read: FACT_SOURCES
Acceptance: ACCEPTANCE

A survey finds out which facts a later writer can prove locally and which need a source that is not here. It writes no card and fetches nothing.

Steps:
1. Read `dev/worker-brief.md`. Show the task rows with `tools/task TASK_ID`.
2. Per task row, plan the card split: one topic per card, each card expected to stay within 700 tokens.
3. Per task row, list the claims the cards will need. For each claim check, with local reads only, whether the caches or the local tools can prove it.
4. Per task row, rank what is missing as a fetch list. The ranking is advice only. Mark every item `NOT APPROVED`; a human decides on any network use.
5. Do not guess a missing fact. Write `not checked`.

Output file shape (per task row):
- `## <task id>: <topic>`
- `### Card split`: card id, one line of scope.
- `### Claims`: table with columns Claim, Source, Provable locally?, How, Exact command and result per tag. Source is a local file or tool, or `none`. A claim marked `yes` must have its command and its result in that column: for a kernel claim the `tools/kgrep` command and its per-tag result, for a host claim the command; write `none` if it is not provable.
- `### Fetch list (NOT APPROVED)`: ranked lines, each with what it would settle and which claims depend on it.

Reply: `DONE`, the output path, counts of claims provable and not provable locally, the top three fetch items, temporary files removed.

# Survey template

Task TASK_ID. Lane: LANE. Survey goal: GOAL
Write only: FILES_MAY_CHANGE
Material you may read: FACT_SOURCES
Acceptance: ACCEPTANCE

A survey finds out which facts a later writer can prove locally and which need a source that is not here. It writes no card. It reads sources directly: local files, tools, man pages and caches and, under the network rule of `dev/worker-brief.md` section 1, public pages and text files (HTTPS GET) and web search. It installs, clones and pushes nothing.

The survey lane reads its sources directly (lane rule 10 of `dev/backlog/EXECUTION.md`): there is no source-inventory stage, no draft fetch manifest and no stop for a human fetch approval. Write the claims tables at once.

Steps:
1. Read `dev/worker-brief.md`. Show the task rows with `tools/task TASK_ID`.
2. Per task row, plan the card split: one topic per card, each card expected to stay within 560 tokens (the writer's hard limit).
3. Per task row, list the claims the cards will need. For each claim check whether the caches or the local tools can prove it, and where a local man page or file can, copy a short quote from it. Read a public page when a claim needs one. A fact that comes only from a page you did not store gets only the tag `unverified`, and its claim row has Quote `none`; never quote a page from memory.
4. Per task row, rank what is still missing after that reading as an open-items list. The ranking is advice only. An item that only a forbidden step could settle (brief section 1) says so, and a human decides on it.
5. Do not guess a missing fact. Write `not checked`.
6. Put everything a lane's writer needs into lane blocks (below). Run `tools/lane-brief <NAME>` for every lane NAME that a lane block names and read the first lines; any error is yours to fix. `tools/lane-brief` finds the survey by its file name `dev/<name>-fact-survey.md`; a lane name that another such survey with markers already uses makes the choice ambiguous, so pick a new lane name. Run `tools/claimcheck <survey file>`; fix `missing` and `no-page` rows and cut `LONG` quotes.

Lane blocks. A writer reads the survey only through `tools/lane-brief LANE`, so a rule or row outside a block never reaches it. Each marker is an HTML comment alone on its line (invisible when rendered):
- `<!-- lane: shared -->` opens rules for every lane: evidence labels, the writer rules (safety, tags, thresholds), links to existing cards.
- `<!-- lane: NAME -->` opens a block for the lane NAME, the same string as the LANE field of the dispatch prompt; `<!-- lane: NAME1, NAME2 -->` serves two lanes. A lane may have several blocks.
- `<!-- /lane -->` closes the block. Blocks do not nest and must be closed. Markers inside a fenced code block are ignored.
- A lane block holds that lane's rules, its card split and its claims tables. Headings inside a block are H3 or deeper. Write a blank line after the open marker and before the close marker.
- Prose for humans (inputs, decisions for the human, the open items) stays outside the blocks and is never shown to a writer.

Output file shape (per task row):
- `## <task id>: <topic>`
- `### Card split`: card id, one line of scope (inside the lane's block).
- `### Claims`: table with exactly these columns: `| Claim | Source | Provable locally? | Quote | Command and result | Tag |`. Claim starts with an id (`S101-3.`); one claim per row. Source is a local file or tool, the URL of a page you read, or `none`. Quote is `man: <page> :: "<string>"` or `file: <path> :: "<string>"` (string: at most 15 words copied from the local page, without `"` or `|`) or `none`. A claim marked `yes` has its command and result in Command and result: for a kernel claim the `tools/kgrep` command and its per-tag result (Quote `none`), for a host claim the command; write `none` if it is not provable. Inside the lane's block. A claim whose only source is an unstored page is marked `no` in Provable locally?, has tag `unverified` and Quote `none`.
- `### Open items`: ranked lines, each with what it would settle and which claims depend on it (outside the blocks).

Reply in at most 8 lines; the details are in the log. The lines: `DONE`, the output path, counts of claims provable and not provable locally, `tools/claimcheck` counts, the top three open items, temporary files removed.

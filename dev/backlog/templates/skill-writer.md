# Skill-writer template

Task TASK_ID. Lane: LANE. Goal: GOAL
You create the one new skill that GOAL names (SKILL_NAME below).
May change only: FILES_MAY_CHANGE (`skills/SKILL_NAME/` and the log)
Fact sources (the only facts you may use): FACT_SOURCES
Acceptance: ACCEPTANCE

Steps:
1. Read `dev/worker-brief.md`, `dev/skeleton.md` and the model skill that FACT_SOURCES names.
2. Run `tools/skeleton --new SKILL_NAME` with one `--card <id>` per dealt card; see `--help`.
3. Fill the `#!` headers of `skills/SKILL_NAME/references.txt`: `title`; `description` (trigger first, under 300 characters, no `"`: the generator adds quotes); `compatibility`; `topics` (every dealt card's topic). Put the card ids in the reading order the prompt gives.
4. Write the intro and a numbered `## Workflow`: each step names its cards as `references/<id>.md`, ends with a `Done when` line, relays any `CONFIRM WITH HUMAN` line of its card, and every dealt card is named.
5. Add one or two extra `## Rules` lines (behavior limits only). `## Gotchas`: one short line each, with card ids, never a flag, path, number or sentence copied from a card. State no new fact.
6. Run `python3 tools/skeleton`, `python3 tools/build.py`, then `tools/validate.py`. If build stops on another lane's half-written skill, retry later; never touch another skill folder.
7. Body at most 1,000 tokens; no `TODO(skeleton)` left; checks as in `dev/skeleton.md` section 5. Do not run `skills-ref` or `tools/export.py`. End the log with one `STATUS:` line and one cost line. Do not commit.

Reply in at most 8 lines; the details are in the log. `DONE`, the skill, token count, check results, files removed. Or `BLOCKED_TOO_COMPLEX: <reason>`.

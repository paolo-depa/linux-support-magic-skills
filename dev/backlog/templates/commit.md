# Commit template

Task TASK_ID. Lane: LANE. Goal: GOAL
Expected changed paths: FILES_MAY_CHANGE
Required evidence: ACCEPTANCE

Planned: `tools/taskcommit` will run these steps; this template stays until it exists.

Steps:
1. Read `dev/worker-brief.md`. Confirm that `dev/logs/TASK_ID.md` ends with `STATUS: DONE` and holds a verdict `approved` or `fixed` for every card of the task. If a card has no verdict or is `rejected`, stop.
2. Run the checks chain, in this order, and stop on the first failure: `tools/validate.py`, then the tool checks named in ACCEPTANCE.
3. Run `git status --porcelain` (read only). Compare its paths with FILES_MAY_CHANGE and the cards named in the log. Stop on any path outside the expected set, or any expected path missing.
4. Stop also when: a debug artifact or customer data is among the paths, a generated file (`deck/index.jsonl`, `skills/*/references/`, `dist/`) is not part of this task, or the task's work and its verdict are not in the same set.
5. Stage exact paths only: `git add <path> ...`. Never `git add -A` or `git add .`.
6. Commit with a subject that starts with `TASK_ID` followed by a short summary; put the reason in the body when content was removed.
7. Do not push. Do not amend, reset or clean.

Reply: `DONE <short hash>`, the committed paths, the checks and their results. Or `STOPPED: <condition>` with nothing staged.

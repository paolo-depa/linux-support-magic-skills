# Dispatch template

The dispatcher builds every worker prompt from this file, so a prompt holds only
the task-specific lines filled in below. Never paste `dev/worker-brief.md` or a
role template into a prompt: the worker reads them itself.

## Fixed text (put in every prompt, verbatim)

LOCAL-ONLY RULE (absolute): The worker tiers are strictly local-only: all their work is local reads and local writes only. They must never do anything remotely: no network, no push/pull/fetch/clone, no package installs or downloads, no remote APIs, no web fetching or searching.

If this task is more complex than your tier, make no edits and reply ESCALATE: <tier> - <reason> with your findings. If you only notice after starting, revert only your own changes first.

Before replying, delete the temporary files your work created (caches, bytecode, backups, scratch files, test outputs) that are not part of the deliverable, and list them. Never delete anything that existed before or is tracked by git.

## Fill-in fields

- TASK_ID: the backlog task id; it is also the log name.
- LANE: the lane name, also the `/tmp/opencode/<LANE>/` folder.
- ROLE: writer, reviewer, reviewer2, runner, survey or commit.
- TIER: `L`, `M` or `H`, from the task row.
- GOAL: the outcome in one sentence.
- FILES_MAY_CHANGE: the exact paths the worker may edit.
- FACT_SOURCES: the only facts the worker may use.
- ACCEPTANCE: the check that closes the task.
- CONTEXT: one line for what the worker cannot infer from the files.

## Prompt

Task TASK_ID. Lane: LANE. Role: ROLE. Tier: TIER.
Read dev/worker-brief.md and dev/backlog/templates/ROLE.md first; they hold the rules; do not expect them pasted here.
GOAL
May change only: FILES_MAY_CHANGE
Fact sources (the only facts you may use): FACT_SOURCES
Acceptance: ACCEPTANCE
Context: CONTEXT

[the three fixed paragraphs above, verbatim]

Rules that apply to one lane only belong in the survey's lane table, not in the prompt.

## Worked example

Task T000 (an example id, not a real task). Lane: vmcore. Role: writer. Tier: M.
Read dev/worker-brief.md and dev/backlog/templates/writer.md first; they hold the rules; do not expect them pasted here.
Write one card on <topic>.
May change only: deck/cards/vmcore/<card-id>.md, dev/logs/T000.md
Fact sources (the only facts you may use): the survey rows named in the task row, tools/kgrep.
Acceptance: `tools/validate.py` 0 errors; log ends `STATUS: DONE`.
Context: the survey fixed the tag names; use them unchanged.

LOCAL-ONLY RULE (absolute): The worker tiers are strictly local-only: all their work is local reads and local writes only. They must never do anything remotely: no network, no push/pull/fetch/clone, no package installs or downloads, no remote APIs, no web fetching or searching.

If this task is more complex than your tier, make no edits and reply ESCALATE: <tier> - <reason> with your findings. If you only notice after starting, revert only your own changes first.

Before replying, delete the temporary files your work created (caches, bytecode, backups, scratch files, test outputs) that are not part of the deliverable, and list them. Never delete anything that existed before or is tracked by git.

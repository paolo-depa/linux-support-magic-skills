# Dispatch template

The dispatcher builds every worker prompt from this file, so a prompt holds only
the task-specific lines filled in below. Never paste `dev/worker-brief.md` or a
role template into a prompt: the worker reads them itself.

## Fixed text (put in every prompt, verbatim)

LOCAL-ONLY RULE (absolute): The worker tiers are strictly local-only: all their work is local reads and local writes only. They must never do anything remotely: no network, no push/pull/fetch/clone, no package installs or downloads, no remote APIs, no web fetching or searching.

If this task is more complex than your tier, make no edits and reply ESCALATE: <tier> - <reason> with your findings. If you only notice after starting, revert only your own changes first.

Before replying, delete the temporary files your work created (caches, bytecode, backups, scratch files, test outputs) that are not part of the deliverable, and list them. Never delete anything that existed before or is tracked by git.

Reply in at most 8 lines; the details are in the log.

## Fill-in fields

- TASK_ID: the backlog task id; it is also the log name.
- LANE: the lane name, also the `/tmp/opencode/<LANE>/` folder and the name in the survey's lane blocks (`<!-- lane: LANE -->`).
- ROLE: writer, reviewer, reviewer2, runner, survey, commit, editor, check, skill-writer or skill-reviewer.
- TIER: `L`, `M` or `H`, from the task row.
- GOAL: the outcome in one sentence.
- FILES_MAY_CHANGE: the exact paths the worker may edit.
- FACT_SOURCES: the only facts the worker may use. For a writer: the `tools/lane-brief LANE` output, not the whole survey.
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

[the fixed text above, verbatim: the three paragraphs and the reply-cap line]

Rules that apply to one lane only live in the survey, in that lane's blocks (`<!-- lane: LANE -->`, printed by `tools/lane-brief LANE`), never in the prompt. If the survey lacks a rule the lane needs, the survey author adds it to the lane block; the dispatcher does not add it to the prompt. CONTEXT stays one line.

## Worked example

Task T000 (an example id, not a real task). Lane: vmcore. Role: writer. Tier: M.
Read dev/worker-brief.md and dev/backlog/templates/writer.md first; they hold the rules; do not expect them pasted here.
Write one card on <topic>.
May change only: deck/cards/vmcore/<card-id>.md, dev/logs/T000.md
Fact sources (the only facts you may use): the output of `tools/lane-brief vmcore` (the survey's shared and vmcore blocks), tools/kgrep.
Acceptance: `tools/validate.py` 0 errors; `tools/claimcheck dev/logs/T000.md` exit 0; log ends `STATUS: DONE`.
Context: the vmcore lane block fixed the tag names; use them unchanged.

LOCAL-ONLY RULE (absolute): The worker tiers are strictly local-only: all their work is local reads and local writes only. They must never do anything remotely: no network, no push/pull/fetch/clone, no package installs or downloads, no remote APIs, no web fetching or searching.

If this task is more complex than your tier, make no edits and reply ESCALATE: <tier> - <reason> with your findings. If you only notice after starting, revert only your own changes first.

Before replying, delete the temporary files your work created (caches, bytecode, backups, scratch files, test outputs) that are not part of the deliverable, and list them. Never delete anything that existed before or is tracked by git.

Reply in at most 8 lines; the details are in the log.

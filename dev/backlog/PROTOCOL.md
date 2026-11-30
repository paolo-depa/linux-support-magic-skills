# Backlog protocol

How tasks in `INDEX.md` are assigned, run, flagged and reviewed. Development material only; never part of the deck.

## Goal

A deck of cards plus agent skills for human L3 engineers using an AI-assisted tool. Topics: post-mortem inspection (vmcore, process cores), reverse engineering of apps and kernel, and the expertise to build debug artifacts (artifacts themselves are never committed). Vocabulary in `dev/adr/0005-deck-vocabulary.md`. Target is x86_64; other architectures are postponed.

## Tiers and weights

| Tier | Typical work | Rule of thumb |
| - | - | - |
| L | Mechanical edits with a pass/fail check: moves, deletes, reshaping existing text, running tools | All inputs are local files; no judgment on facts or risk |
| M | Bounded writing or coding from given inputs | Facts come from the listed inputs; output is checkable by a tool |
| H | Design, version-sensitive facts, risk calls, conflict resolution, review | A wrong answer costs more than the task |

Points: 1 trivial, 2 small, 3 moderate, 5 hard. Points measure thinking effort, not size.

## Task lifecycle

Every task ends with exactly one line in `dev/logs/<task-id>.md` (tracked in git; they hold the review verdicts):

- `STATUS: DONE` - done condition met and checks pass.
- `STATUS: BLOCKED_TOO_COMPLEX: <reason>` - the weaker tier hands it up. Not a failure.
- `STATUS: NEEDS_INPUT: <what>` - a human or another task must supply something.

An L or M worker must write `BLOCKED_TOO_COMPLEX` instead of guessing when any of these holds:

1. The validator still fails after two fix attempts.
2. A needed fact is not in the listed inputs.
3. Inputs conflict, or a version- or release-specific claim is uncertain.
4. A step must be classified for risk (changes state, loses data, reboots).
5. A card stays over its token limit after two trims.
6. The task needs files beyond its listed inputs.

Escalation: a blocked task moves up one tier, with its log. Each tier gets at most two attempts. Nothing moves down.

## Cost log

Each task log records `cost: in=<tokens> out=<tokens>` (approximate, from the provider's usage view) and the tier that ran it. T079 reads these to compare tiers and decide the review policy.

## Review rule

Every card and skill written by L or M is reviewed by H before it enters the deck. The reviewer approves, fixes or rejects, and writes the verdict (`approved`, `fixed`, `rejected`) to the task log. Only `approved` or `fixed` work is merged. Work from H is spot-checked by a human when asked.

Command tags: `man` (checked against the tool's man page or `--help` for that family), `unverified`, `lab` (human only). Review tasks use the man-check report and examine only commands it could not confirm.

## Parallelism

- Run tasks of the same tier in parallel; a tier lane shares one provider.
- Run different tiers in parallel only as separate subagent sessions on that tier's provider. Otherwise run them in sequence.
- A task never edits files owned by another task in the same wave. No task commits generated files; the epic's integrate task does.

## Commits

One commit per task, message starts with the task id. Push only on a human's request.

## Deletions

T002 deletes only what T006 lists as not needed, plus `scripts/github-setup.sh` and the generated root files `INDEX.md`, `index.json`, `llms.txt` (replaced by the deck index). Skills, `scripts/install.sh` and `docs/INSTALL.md` stay until T006 decides otherwise. Nothing else is deleted without a human's yes.

## Hard stops

No deleting or moving outside a task's listed paths. No `lab` or `reviewed` markers set by any worker.

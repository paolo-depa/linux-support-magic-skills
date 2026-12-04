# Phase handoff note (template)

The orchestrator writes one note at every gate, so the next phase or a new session starts from it and not from the whole conversation. Keep it to one page (about 400 tokens). Save it as `dev/logs/<EPIC>-handoff-<n>.md` (an H1, then these headings) and commit it with the phase's batch.

## State
- Epic, phase and gate; `HEAD` (short hash); commits ahead of origin; pushed or not.
- Counts that matter (cards, questions, skills, recall).

## Decisions
- Answered at this gate: id, the answer, one line of why.
- Still open: id, the question in plain words, the options, my recommendation.

## In flight
- Lanes running or finished but not merged: lane name, task, state, where its log is under `/tmp/opencode/`.
- Brief files and manifests the next phase needs (paths under `/tmp/opencode/`).

## Traps
- Anything the next run must not forget: a size limit that bit, a tool quirk, a permission, a not-approved fetch.

## Next
- The line `Next run: <id> - tier <L|M|H> - <what must be true first>`.

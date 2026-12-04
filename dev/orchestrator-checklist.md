# Orchestrator checklist

This page is the orchestrator's pre-flight and authority gate for one run.

## Read before planning

Read `AGENTS.md`, `dev/GLOSSARY.md`, every accepted file in `dev/adr/`, `dev/card-spec.md`, `dev/backlog/PROTOCOL.md`, `dev/worker-brief.md`, `dev/backlog/EXECUTION.md` (status and lane rules), `dev/decisions.md` (open items) and `git status --short`. Read the epic's survey through `tools/lane-brief` for each lane, never the whole file. Read `dev/decisions.md` entry 29 for the open decisions.

## Ask the human before

Any action beyond the approved plan needs a human decision first. Ask before: a network step or `tools/fetch-sources --fetch`; a change under `tools/`, `dev/adr/` or `AGENTS.md`, or any `allow-protected` or `allow-status` line; a change of the review policy (the runner, reviewer and pass-2 reviewer templates, `PROTOCOL.md`; decision D2 is open; D1 was answered on 2026-12-04 (option b: the runner runs only claims with a runnable command)); a change of card size rules or a card split of existing cards (D3); the man-check cache extension (D4); a new card id, or a rename, reuse or removal of one; more lanes than the cap of rule 3; deleting a lane file by hand; a push.

## Tools instead of typed commands

- `tools/mkprompt`: the dispatch prompt.
- `tools/lane-brief`: the survey slice for one lane.
- `tools/lanecheck`: size, log lines, claimcheck, stray files and the Related-only proof.
- `tools/claimcheck`: the quote check.
- `tools/hedgelint`: the broad-word report.
- `tools/ledger`: the cost table.
- `tools/snapshot`: the copy, sums and compare of a snapshot.
- `tools/mkmanifest` then `tools/taskcommit`: the manifest and the commits.
- `tools/fetch-sources`: human only, see the rule above.
- `tools/room`: the size of a card by the validator measure and the room left.
- `tools/state`: the deck counts.

# Orchestrator checklist

This page is the orchestrator's pre-flight and authority gate for one run.

## Read before planning

Read `dev/digest.md` and run `tools/state` first; together they give the rules, the tools and the counts. Open a long page only when the task touches it: `AGENTS.md`, `dev/GLOSSARY.md`, the accepted files in `dev/adr/`, `dev/card-spec.md`, `dev/backlog/PROTOCOL.md`, `dev/worker-brief.md`, `dev/backlog/EXECUTION.md` (status and lane rules), `dev/decisions.md` (open items; entry 29 holds the open decisions) and `git status --short`. `AGENTS.md` itself still says to read the glossary, the ADRs, the card spec and `PROTOCOL.md` before any change; the digest does not replace that for a change to the repository. Read the epic's survey through `tools/lane-brief` for each lane, never the whole file.

## Ask the human before

Any action beyond the approved plan needs a human decision first. Ask before: a network step that the worker network rule forbids (`dev/worker-brief.md` section 1) outside the lab-lane exception, or `tools/fetch-sources --fetch`; a change under `tools/`, `dev/adr/` or `AGENTS.md`, or any `allow-protected` or `allow-status` line; a change of the review policy (the runner, reviewer and pass-2 reviewer templates, `PROTOCOL.md`; decision D2 is open; D1 was answered on 2026-12-04 (option b: the runner runs only claims with a runnable command)); a change of card size rules or a card split of existing cards (D3); the man-check cache extension (D4); a new card id, or a rename, reuse or removal of one; more lanes than the cap of rule 3; deleting a lane file by hand; a push. Lab-lane exception (`tools/lab` tasks; ADR 0014, `dev/lab.md`): image pulls and installs only in lab containers and VMs, only via `tools/lab`, only from `dev/lab/sources.txt`, only as the approved epic plan names; anything unlisted: stop, ask the human; without approval, draft alternatives or ask to abandon the run; no credentials, not even registration codes; the workstation gets no worker install and no card step.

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

## Run economy

- Build every prompt of a run in a single helper dispatch, or call `tools/mkprompt` directly when the human allows the shell; never spend one helper on each prompt.
- When the previous handoff note was already verified in this session, run no separate preflight lane; put the state check into the acceptance lines of the first lane instead.
- A check or preflight lane opens no more than three files and runs each command only once.
- A job of four commits or fewer without parallel lanes goes to one worker session plus the commit steps, not to a plan split into many lanes.

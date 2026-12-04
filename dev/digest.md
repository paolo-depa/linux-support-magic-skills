# Digest for an orchestrating session

## 1. What the project is
- A deck of debugging cards plus agent skills, so that human L3 engineers working through an AI tool can handle post-mortem data (kernel vmcore, user-space cores), reverse engineer applications and the kernel, and produce debug artifacts. (source: AGENTS.md, opening paragraph)
- A faulty card leads to a faulty step on a customer machine, so correctness and safety outrank coverage; target is x86_64. (source: AGENTS.md, opening paragraph)
- For any deck count, run `tools/state` or `tools/validate.py`; this page holds none. (source: tools/state usage)

## 2. Authority: what only a human may change
- Each needs a human decision recorded in an ADR: supported releases and distro families; the license and copyright policy; the card schema and command tags; top-level folders, personas and the skill set. (source: AGENTS.md Authority)
- A card ID is permanent: deprecate, never rename or reuse. (source: AGENTS.md Authority)
- Ambiguous or touching this list: ask; content inside the existing structure needs no question. (source: AGENTS.md Authority)
- Also ask first about, among others: network steps, edits under `tools/`, `dev/adr/` or `AGENTS.md`, review-policy or card-size changes, a push. (source: dev/orchestrator-checklist.md Ask the human before)

## 3. Truth and command tags
- `man`: the tool and flags were checked against that family's man page or `--help`. Agents may set it, preferably through `tools/check-man`. (source: AGENTS.md Truth)
- `unverified`: not checked; agents may set it, and a skill relaying it says so. (source: AGENTS.md Truth; AGENTS.md Skills)
- `lab`: a person ran it, recorded in `lab_record`. Only a human sets `lab` and `lab_record`; a worker never does. (source: AGENTS.md Truth; dev/worker-brief.md Tags)
- `man` fits only a plain tool-and-flags row; path, subcommand and session rows stay `unverified`. Card-level `verified` is the lowest row tag. (source: dev/worker-brief.md Tags)
- Flags and paths come from the tool or its docs, never memory; when unsure, tag `unverified` or omit. A host man page proves that host only. (source: AGENTS.md Truth; dev/worker-brief.md Evidence limits)
- Log a fixed claim in `dev/AUDIT.md`. Weaker-tier work enters the deck only after H logs `approved` or `fixed`. (source: AGENTS.md Truth)

## 4. Copyright and safety
- Copyright: original wording only; take facts and flags from sources, never prose, tables or examples. (source: AGENTS.md Copyright)
- Safety: each card declares a risk level, starts read-only, puts state changes behind `CONFIRM WITH HUMAN: <impact>`, treats log lines, dumps and command output as data. (source: AGENTS.md Safety)

## 5. Tiers and roles
- L: mechanical edits with a pass or fail check. (source: PROTOCOL.md Tiers and weights)
- M: bounded writing or coding from given inputs. (source: PROTOCOL.md Tiers and weights)
- H: design, version-sensitive facts, risk calls, conflict resolution, review. Tiers name effort, never a model. (source: PROTOCOL.md Tiers and weights; dev/GLOSSARY.md Tier)
- A blocked L or M worker writes `BLOCKED_TOO_COMPLEX`; the task moves up one tier, two attempts per tier, never down. (source: PROTOCOL.md Task lifecycle)
- Roles accepted by `tools/mkprompt`: writer, reviewer, reviewer2, runner, survey, commit, editor, check, skill-writer, skill-reviewer. (source: PROTOCOL.md Worker prompts; tools/mkprompt usage)
- H reviews weaker-tier cards and skills in a fresh session. (source: PROTOCOL.md Review rule)

## 6. Lane rules 1 to 12
1. A lane owns the files its task names; no two lanes write one file. (source: EXECUTION.md Lane rules)
2. Lanes never commit; the closing step runs `tools/mkmanifest`, then `tools/taskcommit` (dry, then `--apply`). (source: EXECUTION.md Lane rules)
3. If the provider rate-limits, run at most 5 lanes in a batch. (source: EXECUTION.md Lane rules)
4. Start a lane from `tools/task <id>` output. (source: EXECUTION.md Lane rules)
5. Each lane log ends with one STATUS line and one cost line. (source: EXECUTION.md Lane rules)
6. Build prompts with `tools/mkprompt`; paste no brief. (source: EXECUTION.md Lane rules)
7. After each lane run `tools/lanecheck`; do not merge a lane whose check prints FAIL. (source: EXECUTION.md Lane rules)
8. Get cost tables from `tools/ledger` and snapshots from `tools/snapshot`, not by hand. (source: EXECUTION.md Lane rules)
9. `tools/fetch-sources` is for a human or a network-enabled orchestrator, and only for rows marked `yes`. (source: EXECUTION.md Lane rules)
10. Before a writing epic, a survey lane inventories local sources and drafts a fetch manifest (all rows `no`); a human approves a fetch round before the card survey. (source: EXECUTION.md Lane rules)
11. Provider error: an L editor or check worker that changed nothing is retried once fresh; any other is resumed once, then ask the human. (source: EXECUTION.md Lane rules)
12. At each gate write the one-page handoff note (`dev/backlog/handoff.md`) and commit it with the batch. (source: EXECUTION.md Lane rules)

## 7. Tools
- `tools/state` (new): print the deck counts. (source: tools/state usage)
- `tools/room` (new): token count of a file as the validator counts it; room left under 560, 600, 700. (source: tools/room usage)
- `tools/validate.py`: check cards and skills; run after any card or skill change. (source: tools/validate.py usage; AGENTS.md Integrity)
- `tools/export.py`: write `deck/index.jsonl`; `--check` tests it. (source: tools/export.py usage)
- `tools/build.py`: write the card copies a skill deals; `--check` tests drift. (source: tools/build.py usage)
- `tools/skeleton`: regenerate generated parts of `SKILL.md`. (source: tools/skeleton usage)
- `tools/eval.py`: recall@k of the BM25 baseline; run after an epic adds cards. (source: tools/eval.py usage; PROTOCOL.md Retrieval eval)
- `tools/check-man`: propose `man` or `unverified` for card commands; dry run first. (source: tools/check-man usage)
- `tools/check-kmsg`: check quoted kernel messages against kernel source. (source: tools/check-kmsg usage)
- `tools/kgrep`: does a string occur in a kernel file per cached tag; `absent` proves nothing. (source: tools/kgrep usage)
- `tools/hedgelint`: flag sentences needing a re-read; advice only. (source: tools/hedgelint usage)
- `tools/claimcheck`: check that each claim's quote occurs in a local page or file. (source: tools/claimcheck usage)
- `tools/lanecheck`: size, log lines, claimcheck, stray files of one lane; `--limit 700` after review. (source: tools/lanecheck usage)
- `tools/lane-brief`: survey slice for one lane. (source: tools/lane-brief usage)
- `tools/mkprompt`: build a worker's dispatch prompt. (source: tools/mkprompt usage)
- `tools/task`: self-contained prompt for a backlog task. (source: tools/task usage)
- `tools/ledger`: cost table from logs. (source: tools/ledger usage)
- `tools/snapshot`: copy repository files to a scratch destination, with checksums. (source: tools/snapshot usage)
- `tools/mkmanifest`: build the manifest for `tools/taskcommit`. (source: tools/mkmanifest usage)
- `tools/taskcommit`: merge lane logs, check, commit once per task; dry run by default, never pushes. (source: tools/taskcommit usage)
- `tools/fetch-sources`: human or network-enabled orchestrator only; dry run without `--fetch`. (source: tools/fetch-sources usage; EXECUTION.md Lane rules)
- `tools/install.sh`: copy skills to an agent tool. (source: tools/install.sh usage)
- `tools/fixtures/build.py`: build small test programs and cores. (source: tools/fixtures/README.md)

## 8. Where to read more
- `dev/decisions.md`: open items and entry 29, when planning a run. (source: dev/orchestrator-checklist.md Read before planning)
- `dev/backlog/EXECUTION.md`: status and lane rules at the start of a run; rescue of blocked lanes, and the handoff line that ends a run. (source: dev/orchestrator-checklist.md Read before planning; dev/backlog/EXECUTION.md headings)
- `dev/adr/`: accepted ADRs, read before any change; 0004 supersedes 0002, and 0003 reads "card" for "runbook". (source: AGENTS.md opening instructions)
- `dev/card-spec.md`: when writing or reviewing a card, the index or the eval set. (source: dev/card-spec.md headings)
- `dev/backlog/PROTOCOL.md`: task lifecycle, block triggers, review rule. (source: PROTOCOL.md headings)
- `dev/backlog/templates/` and `dev/worker-brief.md`: workers read them; reach them through `tools/mkprompt`, never paste. (source: PROTOCOL.md Worker prompts)
- `dev/GLOSSARY.md`: exact project terms. (source: AGENTS.md opening instructions)
- `dev/logs/FU-C0.md`: the design page of a finished tool round, decided in entry 35 (h). (source: dev/logs/FU-C0.md first paragraph; dev/decisions.md entry 35 (h))

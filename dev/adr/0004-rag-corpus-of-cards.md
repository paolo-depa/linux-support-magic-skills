---
status: accepted
supersedes: 0002
amends: 0001, 0003
amended_by: 0005, 0015
---

# RAG corpus of self-contained cards, with agent skills on top

> Vocabulary and layout amended by 0005: `corpus/` is now `deck/`, *chunk* is *record*, `signals` is `symptoms`, `kind` is `type`, and the topics are renamed. Read "corpus" in this record as "deck".

The deliverables are (a) a retrieval corpus for human L3 engineers using an AI-assisted tool and (b) agent skills that carry the same expertise. Topics: post-mortem inspection (vmcore, user-space cores), reverse engineering of applications and the kernel, and the expertise to build debug artifacts. Debug artifacts themselves are never committed; the content teaches an agent how to build them. Target is x86_64; other architectures are postponed. Runbooks are not a deliverable; their content is reused only as cards where it serves these goals.

## Decisions

1. **Unit.** A card is one self-contained topic of 120 to 700 tokens. It repeats its own metadata (topic, families, releases, architecture, tools, artifact type) so a retrieved chunk makes sense alone. A deterministic export turns cards into a chunk file (JSONL) with a context header for the vector store. Exact schema: `dev/card-spec.md` (T010).
2. **Skills stay deliverables.** ADR 0003 remains in force with "runbook" read as "card": each skill follows agentskills.io and bundles generated copies of the cards it needs in `references/`. The skill set is re-scoped to the new goal in T006; the install tooling stays.
3. **Command verification against the man stays.** Every command in a card carries a tag: `man` (flags and syntax checked against the tool's man page or `--help` for that family and release), `unverified`, or `lab` (human-set with a recorded run). The card-level value is the lowest tag used. A tool-assisted check runs inside per-family containers (T015, T016) so most `man` tags are earned by a script, not by a model.
4. **No source requirement and no provenance field.** The URL-per-claim rule is released; `sources` is optional. Cards carry no review marker. Correctness is enforced by the command tags above and by a process gate: a card from a weaker tier enters the corpus only after the strongest tier logs an `approved` verdict in `dev/logs` (see `dev/backlog/PROTOCOL.md`).
5. **Human markers stay human.** Only a person sets `lab_record`.
6. **Unchanged from ADR 0001.** CC-BY-4.0 for text, Apache-2.0 for code, original wording, vendor catalogs paraphrased and never copied as tables.
7. **Layout.** `corpus/` holds deliverable content (cards, export, eval set), `skills/` holds skills, `tools/` holds scripts, `docs/` holds user-facing docs, `dev/` holds backlog, ADRs, glossary, research and agent logs. Research and caches are git-ignored; task logs under `dev/logs/` are tracked, because they hold the review verdicts of the review gate.
8. **Process.** Work is split by effort tier and reviewed by the strongest tier, as in `dev/backlog/PROTOCOL.md`.

## Considered options

- **Keep runbooks as the deliverable.** Rejected: they are step lists, not retrieval units.
- **Require a primary URL for every claim.** Rejected: it blocks reuse of useful unsourced material and ties every cheap-tier task to web research. Command correctness is checked against man pages instead.
- **A provenance field on each card.** Rejected: it adds a label without adding assurance; the review gate and command tags do the work.
- **Drop skills.** Rejected: skills are an intended deliverable.

## Consequences

- Lower assurance for knowledge claims than a sourced corpus. Mitigated by review of every card from the weaker tiers, the retrieval eval set, and exposing command tags as retrieval metadata so the consuming tool can warn about unverified commands.
- `AGENTS.md`, the glossary, the validator and the skill build must change (T004, T011, T095).
- Existing research notes can be ported and then reviewed, instead of being re-sourced first.

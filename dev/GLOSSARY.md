# linux-support-magic-skills

A **deck of debugging cards** for Linux, plus agent skills, that help human L3 engineers work post-mortem data (vmcores, process cores), reverse engineer applications and the kernel, and build the debug artifacts needed to read either. The card-and-deck vocabulary comes from a card-collection analogy; decisions in `adr/0005-deck-vocabulary.md`.

## Language

**Deck**:
The whole collection: one folder per topic under `deck/cards/`, the generated index `deck/index.jsonl`, and the eval set `deck/eval/`.
_Avoid_: Corpus, library, knowledge base, wiki

**Card**:
One self-contained topic of 120 to 700 tokens with fixed front matter and sections, written so a retrieved record makes sense alone. The unit of retrieval and of review.
_Avoid_: Runbook, page, module, note, entry

**Type**:
The card's type line: `concept`, `howto`, `reference`, `pitfall` or `decode`. It says what the card is, not what it is about.
_Avoid_: Kind, category, class

**Symptom**:
One of 2 to 6 short phrases in a card's front matter: the words a user would type or paste. They are retrieval hooks, not a diagnosis.
_Avoid_: Signal, keyword, tag

**Record**:
One card's exported form in `deck/index.jsonl`: the context header line plus the body, with the front matter as metadata. One record per card, never split.
_Avoid_: Chunk, passage, fragment, document

**Index**:
The generated `deck/index.jsonl`, sorted by `id`, byte-identical on rerun. It is what a retrieval tool loads.
_Avoid_: Export, dump, vector store

**Skill**:
An Agent Skills (agentskills.io) folder with a `SKILL.md` that holds a workflow and **deals** the cards it needs: generated copies in `references/`. A skill is a selection from the deck, not a second copy of it.
_Avoid_: Prompt, agent, playbook, deck

**Hand**:
The set of cards one skill deals, that is, the files in its `references/`. Informal; used in prose, not in front matter.
_Avoid_: Bundle, package

**Errata**:
`dev/AUDIT.md`: the log of corrected claims. Informal alias from the analogy; no file is named after it.
_Avoid_: Changelog, fixes

**Ruling**:
A single entry in a card's `Pitfalls` section. Informal alias from the analogy; there is no separate field.
_Avoid_: Note, caveat

**L3**:
The target persona: engineers who receive escalated cases and work them to root cause or to vendor or upstream escalation. The user of the deck is that engineer's AI-assisted tool.
_Avoid_: Support team, SRE, operator

**Post-mortem data**:
Evidence captured after a failure: kernel vmcore, process core, kernel logs, sysstat archives, sosreport and supportconfig bundles. Cards work on this data, not on a live system.
_Avoid_: Logs, dumps (when the kind matters)

**Debug artifact**:
Anything needed to read post-mortem data or trace code: vmlinux, debuginfo, a debug kernel build, a build with symbols. Never committed; cards teach how to build or fetch one.
_Avoid_: Symbols, binaries

**Distro family**:
One of `rhel`, `sles` or `debian`, the unit at which commands are allowed to differ. Ubuntu is a sub-label of `debian`, used only where it diverges.
_Avoid_: Distro, OS, flavor

**Supported release**:
A specific enterprise release the deck commits to covering: RHEL 8/9/10, SLES 15 SP6/SP7 and 16, Debian 12/13, Ubuntu Server LTS 22.04/24.04. Home and desktop distros are out of scope. Architecture is x86_64.
_Avoid_: Version, target

**Command tag**:
A per-command label stating how far the command was checked: `man` (tool and flags checked against that family's man page or `--help`), `unverified` (not checked), or `lab` (a lab run: written by the lab tool from its own run, recorded as a run id in `lab_record`). The card-level `verified` value is the lowest tag over the card's subject rows (all rows when no `tool` is declared).
_Avoid_: Confidence, status

**Subject tool**:
The one tool a card teaches, named by the optional `tool:` key in front matter. The card's subject rows are its command rows not led by a different tool.
_Avoid_: Main tool, primary tool

**Man-check**:
The scripted check (`tools/check-man`) that runs in per-family container images and proposes `man` or `unverified` for each command. It shows that syntax is documented, not that the command behaves as the card says. Design: `man-check.md`.
_Avoid_: Verification run, lab test

**Lab**:
The unattended local test lab where card commands are run: containers for read-only steps that do not depend on the kernel, virtual machines for the rest. It runs on the workstation, never in a public cloud.
_Avoid_: Sandbox, test bench

**Lab tool**:
`tools/lab`, the only writer of the `lab` command tag. Design: `dev/lab.md`.
_Avoid_: Test runner

**Lab run**:
One run of one command row by the lab tool, with a result file under `dev/lab/results/`.
_Avoid_: Test run, sandbox run

**Tier**:
Effort class of a task: L (mechanical), M (bounded writing or coding from given inputs), H (design, version-sensitive facts, risk, review). Tiers are named by effort, never by model.
_Avoid_: Level, model size

**Review gate**:
The rule that work from a weaker tier enters the deck only after the strongest tier logs `approved` or `fixed` in the task log. Cards carry no review marker. Lab tags written by the lab tool are the one exception (ADR 0014); edits of card text stay gated.
_Avoid_: Sign-off flag, reviewed flag

**Eval set**:
`deck/eval/questions.jsonl`: questions an engineer would ask with the card ids that must be retrieved. Measured as recall@k with a BM25 baseline.
_Avoid_: Test set, benchmark

**Primary source**:
Vendor or upstream documentation (kernel.org, upstream project docs, Red Hat, SUSE, Debian, Ubuntu, hardware vendors). Cards may list URLs in the optional `sources` field; it is not required.
_Avoid_: Reference, link

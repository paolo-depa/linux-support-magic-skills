# linux-support-magic-skills

A deck of Linux debugging cards and [Agent Skills](https://agentskills.io) for **L3 support engineers**: reading logs, inspecting vmcores and process cores, reverse engineering binaries, and building the debug artifacts needed to read either. Written so a small, locally hosted model can follow it.

Most of an L3 day is reading logs, so log triage is a first-class part of the deck (see `dev/log-inspection.md`), not a side note.

> **Trust model.** Every command carries a tag: `man` (checked against that family's man page or `--help`, mostly by `tools/check-man`), `unverified` (not checked), or `lab` (a person ran it). Nothing is `lab` yet and no card is human-reviewed. Quoted log messages are checked against kernel source by `tools/check-kmsg`. Agents using these skills say "unverified" when they relay unverified commands. Read anything before running it on a production system.

## Scope

| | |
| - | - |
| Audience | L3 support engineers working escalated cases, mostly offline on artifacts (vmcore, core, logs, sosreport, supportconfig) |
| Architecture | x86_64 |
| Families | `rhel`, `sles`, `debian` (Ubuntu as a sub-label) |
| Releases | RHEL 8, 9, 10; SLES 15 SP6, SP7, 16; Debian 12, 13; Ubuntu 22.04, 24.04 |
| Out of scope | Fedora, openSUSE, Arch, desktop distros, L1/L2 triage |

## Quick start

Install the skills into your agent tool:

```bash
npx skills@latest add paolo-depa/linux-support-magic-skills -a <agent>   # online
tools/install.sh --tool <tool> --scope user                              # from a checkout
tools/install.sh --tool <tool> --from linux-support-magic-skills.tar.gz  # air-gapped
```

Per-tool folders, invocation syntax and local-model setups are in [docs/INSTALL.md](docs/INSTALL.md).

Without an agent, read the cards directly: `deck/cards/<topic>/<id>.md`. The topics are `vmcore`, `kernel-log`, `system-log`, `process-core`, `binary-analysis`, `debug-artifacts`, `support-bundles`, `performance`, `live-system`, `packages`, `time-dns-tls`, `ha-cluster` and `hardware`; each card names one topic, gives one command per family and says what the output means.

## How it is organised

| Path | Purpose |
| - | - |
| `deck/cards/<topic>/<id>.md` | The cards: one topic each, 120 to 700 tokens, permanent ids |
| `deck/index.jsonl` | Generated index, one record per card, what a retrieval tool loads |
| `deck/eval/questions.jsonl` | Retrieval questions, including pasted log lines |
| `skills/<name>/` | Agent Skills; a skill deals the cards it needs in `references/` |
| `tools/` | `build.py`, `check-kmsg`, `check-man`, `claimcheck`, `eval.py`, `export.py`, `fetch-sources`, `fixtures/build.py`, `hedgelint`, `install.sh`, `kgrep`, `lane-brief`, `lanecheck`, `ledger`, `levelc`, `mkmanifest`, `mkprompt`, `skeleton`, `snapshot`, `task`, `taskcommit`, `validate.py` |
| `dev/` | Backlog, decisions (ADRs), glossary, card spec, research notes, task logs |
| `AGENTS.md` | Rules for agents and contributors; `dev/GLOSSARY.md` defines the words |

Vocabulary: a **deck** holds cards; a **card** is one topic; a **skill** deals a hand of cards for one kind of case; a **record** is one card's exported form. Decisions in `dev/adr/0005-deck-vocabulary.md`.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). In short: write in your own words, check every command against the tool's documentation, cover rhel, sles and debian, mark risk honestly, then `python3 tools/validate.py` and `python3 tools/export.py --check` must pass.

Found a wrong command or claim? Open an issue with the card id and a source. Wrong commands are a safety problem here; see [SECURITY.md](SECURITY.md).

## Names

"Magic" refers to the general idea of cards, decks and rulings, borrowed from collectible card games. This project uses no game names, artwork, card text or logos, and is not affiliated with any game publisher.

## License

Text is [CC-BY-4.0](LICENSES/CC-BY-4.0.txt); code is [Apache-2.0](LICENSES/Apache-2.0.txt). See [LICENSE](LICENSE). Vendor names and error-code meanings belong to their owners; the cards paraphrase and link, they do not reproduce vendor catalogs.

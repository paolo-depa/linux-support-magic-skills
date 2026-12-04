---
status: accepted
amends: 0004
amended_by: 0006
---
# Vocabulary from a card-collection analogy: deck, card, record, symptom, type

Human decision (G2, 2026-11-30): the project name stays `linux4AI`; the Magic: The Gathering structure is borrowed, with plain-English words instead of game jargon; `skill` keeps its agentskills.io meaning; `deck` stands in for the collection.

## Why borrow that structure

A Magic card has a name, a type line, rules text, keywords, a set symbol, and **oracle text**: the current wording, while old printings keep theirs. Cards are searched in a database, carry per-card rulings, receive errata, and are assembled into **decks** for a purpose. Each of those has a counterpart here, and the comparison exposes two things the old vocabulary hid: that the wording of a card changes when the kernel changes, and that a skill is a *selection* of cards, not a sibling of them.

The game's own terms are not self-explaining to someone who has never played, so only the shape is borrowed. Every name below is a plain word.

## Decisions

1. **Deck** (folder `deck/`) replaces *corpus*: the whole collection, `deck/cards/<topic>/<id>.md` plus the generated index and the eval set. A deck is a set of cards; the folder name says it.
2. **Card** is unchanged: one self-contained topic, 120 to 700 tokens, the unit of retrieval and review.
3. **Type** (front-matter key `type`, one of `concept`, `howto`, `reference`, `pitfall`, `decode`) replaces `kind`. It is the card's type line, and it says what the card is.
4. **Symptom** (front-matter key `symptoms`, 2 to 6 phrases) replaces `signals`. A user pastes a symptom; "signal" was engineer jargon that hid why the field exists.
5. **Record** replaces *chunk*: one card's exported form. Since one card is never split, a separate word for a piece of a card invited splitting. `deck/index.jsonl` holds one record per card, sorted by id.
6. **Skills deal cards.** A skill is not a deck; it is a hand-picked selection used for one kind of case, bundled as generated copies in `references/`. The docs may say "the cards this skill deals"; the folder stays `skills/<name>/` with `SKILL.md`, as agentskills.io requires.
7. **Errata and rulings** are informal aliases only: errata is `dev/AUDIT.md`, a ruling is a line in `Pitfalls`. No new fields, no new files.
8. **Topics are renamed** to say which data the card works on, one to one, so no card ID changes:
   `kernel-dump` to `vmcore`; `kernel-evidence` to `kernel-log`; `user-core` to `process-core`; `reverse-engineering` to `binary-analysis`; `debug-build` to `debug-artifacts`; `support-data` to `support-bundles`.
9. **Project name and paths that depend on it stay**: `linux4AI`, the remote, the license files and `skills/`. The README gains one line that says what the repository is. *(The name part was replaced by ADR 0006; the README line and `skills/` stand.)*

## Considered options

- **eFootball-style player cards** (attributes, Bronze/Gold/Icon rarity). Rejected: the attributes map to effort tiers, which describe models and not content, and renaming those tiers would churn the whole backlog for no gain in meaning.
- **Field-guide vocabulary** (plate, key, edition). Rejected as the main analogy: it explains the project well but gives no word for a skill's selection of cards.
- **`catalog/` for the collection.** Rejected by the human in favour of `deck/`; it also collided with the generated index.
- **Keep the old words.** Rejected: "corpus" and "chunk" are information-retrieval jargon; the readers are support engineers and small local models.
- **Rename the project.** Rejected by the human. The name is not self-explaining, so the README carries the explanation instead.

## Consequences

- Folders move once (`corpus/cards` to `deck/cards`, `corpus/export/chunks.jsonl` to `deck/index.jsonl`, `corpus/eval` to `deck/eval`), and two front-matter keys change. Card IDs are untouched, so nothing is deprecated.
- Tools T011, T012, T013, T016, T018 and T019 had already been written against the old names. They are updated in the same change and re-run with their own tests; a tool that still expects `corpus/` or `signals` is a bug.
- `dev/backlog/INDEX.md`, `dev/card-spec.md`, `dev/GLOSSARY.md` and `AGENTS.md` carry the new words. ADR 0004 stays as written and points here.
- New cards and the `tools/convert` mapping use the new topic names. A topic name change after the card tasks start is an authority item, so this set is fixed now, while only six cards exist.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md.

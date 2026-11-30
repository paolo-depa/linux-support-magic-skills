---
status: accepted
amends: 0005
---
# Project name: linux-support-magic-skills

Human decision (2026-11-30): the project is renamed from `linux4AI` to `linux-support-magic-skills`, locally and on GitHub. This replaces item 9 of ADR 0005, which kept the old name.

## What the name says

- **linux-support**: the user is a Linux L3 support engineer.
- **magic**: the card-collection analogy of ADR 0005, where cards are looked up and a skill deals a hand of them. It is also the plain word: well-chosen commands feel like magic to a person who has not seen them before.
- **skills**: what a user installs. The skills are the entry point; the deck of cards behind them is the content.

## Decisions

1. The repository, the README title, the glossary title and the generated archive use `linux-support-magic-skills`. The archive is `linux-support-magic-skills.tar.gz` with a top folder of the same name; `tools/install.sh` looks for that folder.
2. The GitHub repository `paolo-depa/linux4AI` is renamed to `paolo-depa/linux-support-magic-skills`. GitHub redirects the old URL, so existing links and clones keep working until the old name is reused by another repository. The local `origin` is updated to the new URL.
3. The license files keep their terms. The attribution string "linux4AI contributors" becomes "linux-support-magic-skills contributors": the same contributors under the new project name. This is a wording change, not a change of license or copyright policy.
4. Folder names inside the repository do not change: `skills/`, `deck/`, `tools/`, `dev/`.
5. The local working folder is not renamed; it is outside the repository.
6. `npx skills add` and the README quick start use the new `owner/name`.

## Considered options

- **Keep `linux4AI`.** Rejected by the human: the name did not say what the project is.
- **`linux-debug-deck`.** Rejected by the human in favour of a name that keeps the skills in front.

## Consequences

- "Magic" is also the name of a commercial card game. This project borrows only the general idea of cards, decks and rulings. It uses no game names, artwork, card text or logos, and says so in the README (T005). If the owner of that game objects to the word, the fallback is to rename again, which this ADR makes cheap: the name appears in about ten files.
- Anyone who bookmarked or scripted `linux4AI` keeps working through the redirect, but should switch.
- A reader who does not know the card game still gets a plain-English description: the README's first line says what the repository is.

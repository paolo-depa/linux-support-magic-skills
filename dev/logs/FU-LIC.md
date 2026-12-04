# FU-LIC: LICENSE stale paths

Task FU-LIC. Lane: FU-LIC. Role: editor. Tier: M.

## Folder check before editing

`ls` run on `docs`, `dev`, `deck`, `skills`, `tools`: all five exist. `deck/cards`
and `dev/adr` exist; `dev/adr/0001-licensing-and-original-wording.md` exists.

## Edits (LICENSE only)

1. Line 3: `Markdown under runbooks/, docs/, skills/*/SKILL.md` -> `Markdown under docs/, dev/, deck/cards/, skills/*/SKILL.md`.
   Check: `git diff LICENSE` shows that one line changed, nothing else on it.
2. Line 5: `Code (scripts/, command snippets and script files inside runbooks and` -> `Code (tools/, ... inside cards and`.
   Check: `git diff LICENSE` shows that one line changed; continuation line `skills): Apache-2.0, ...` unchanged.
3. Line 11: `Each runbook cites its primary sources in its front` -> `Each card cites its primary sources in its front`.
   Check: `git diff LICENSE` shows that one line changed; line 12 wording extended per the task to `matter where it has any; ...`.
4. Line 12: `docs/adr/0001-licensing-and-original-wording.md` -> `dev/adr/0001-licensing-and-original-wording.md`.
   Check: same diff hunk; the old path string is gone.

Unchanged: license names CC-BY-4.0 and Apache-2.0, both `LICENSES/` paths, the
Attribution line, every other word, line wrapping (two-line bullets, two-line
closing paragraph).

## Checks

- `grep -n -E 'runbook|scripts/|docs/adr' LICENSE` -> no match.
- Paths named in the edited text exist: `docs`, `dev`, `deck/cards`, `skills`,
  `tools`, `LICENSES/CC-BY-4.0.txt`, `LICENSES/Apache-2.0.txt`,
  `dev/adr/0001-licensing-and-original-wording.md`.
- `python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings`
  (warnings are pre-existing token-budget ones in deck/cards).

## Notes for the human

- Out of scope, left untouched: LICENSE still names `SOURCES.md`, which is not at
  the repo root (`dev/SOURCES.md` exists). Only the four approved wording changes
  were made.
- `scripts/` exists at the repo root but is empty; the new wording drops it.
- `git status --short`: mine are `LICENSE` and `dev/logs/FU-LIC.md`. Not mine
  (other lanes, appeared during this task): `dev/logs/FU-V.md` and modified
  `dev/adr/0005`, `0007`, `0009`, `0011`, `0012`, `0013`, `dev/taskcommit.md`.
- Validator `tools/__pycache__` was left in place per the editor template.

STATUS: DONE
cost: in=6200 out=900 (estimate)

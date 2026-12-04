# FU-D2 - decisions entry 35: record the follow-up answers

Lane FU-D2, role editor, tier M. Read: `dev/worker-brief.md`, `dev/backlog/templates/editor.md`, `dev/decisions.md` entry 35, fact sources `dev/logs/FU-LIC2.md`, `FU-S2.md`, `FU-C0.md` (read only).

## Files changed

- `dev/decisions.md` - entry 35 only.
- `dev/logs/FU-D2.md` - this log.

## Edits (every hunk at or after line 315, the line starting `35. `)

- (a) `still open: LICENSE line 12 says see SOURCES.md but the file is dev/SOURCES.md, not at the root;` -> `LICENSE line 12 now names dev/SOURCES.md;`
  - Fact: `dev/logs/FU-LIC2.md` lines 14-19 (line 12 now reads `see dev/SOURCES.md`, grep check passed).
- (b) final `;` of the bullet -> `, and the four entries of those skills were removed from skill-map sections 0, 1, 4 and 5 (one unclear mention is left in section 4, logged in dev/logs/FU-S2.md);`
  - Fact: `dev/logs/FU-S2.md` lines 13-34 (cuts in sections 0, 1, 4, 5) and lines 38-48 (section 4 row 7 left whole as the single remaining name hit).
- (g) kept as is, per the task.
- (h) replaced by the lane C1 / C2 / C3 bullet given in the task, ending `C1 and C2 are plans until their commits exist;`.
  - Facts: `dev/logs/FU-C0.md` point 1 (C1 contents, no-bytecode flag, refuse and keep tests), point 1d (digit rule `\d` -> `[0-9]` in `mkmanifest` and `taskcommit`, "accepted and logged"), point 2 (`Card.topic` removed), point 3 (one parametrised topic test, C2), point 4 ("net gain is near 35 lines", 14 test files, C3), point 6 (C3 dropped is consistent with the design page being a plan).
- new (j) after (i): `the tools/task token estimate (import _lib once a smoke test exists) and the naive fence toggles in _lib, skeleton, hedgelint and taskcommit stay open as later options.`
  - Facts: `dev/logs/FU-C0.md` point 1f (`tools/task` imports `_lib` "not in this round", needs a smoke test first) and point 1b (naive fence toggles at `_lib.py:138-139`, `skeleton`, `hedgelint`, `taskcommit`, rejected for this round).
- Status line: `D2 and the LICENSE line 12 stay open.` -> `D2 stays open; the harness (C3), the tools/task import and the naive fence toggles are later options.`

No fact mismatched the logs; nothing was written beyond them.

## Check

- `cp dev/decisions.md /tmp/opencode/FU-D2/before.md` before editing; `diff -u` after editing shows one hunk starting at line 316, all changed lines at or after line 315. No other line moved.
- `git status --short dev/decisions.md` -> ` M dev/decisions.md`; no file outside the two allowed paths is from this task.

## Validator

`python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings`, exit 0 (the warnings are the pre-existing size and heuristic ones).

Result: entry 35 carries the four answers (a), (b), (h) and the new (j), and the new Status line; nothing else in the entry changed.

STATUS: DONE
cost: in=31000 out=2600 (estimate)

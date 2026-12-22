# DH-4: doc folds (skill-map T106 lines, worker-brief -B line, entry 44 (b) note)

Date 2026-12-22. Doc-only lane (three `dev/` pages). No network, no git write. Three edits, all dated notes appended to historical text; no rewrite. Inputs read: `dev/logs/RB-4.md` items (e) and (j), `dev/skill-map.md` lines 10, 171, 193 with their sections, `dev/worker-brief.md` section 2, `dev/decisions.md` entry 44.

Pre-checks: `git log --oneline -1 1678a06` gives `1678a06 N14-K: check-kmsg B8 user-space tool label and COMMAND_STARTS names`, and `git show 1678a06 -- tools/check-kmsg` contains `+    "stress-ng", "valgrind",` inside `COMMAND_STARTS`. The claim in the new note is verified: the commit exists and names both tools.

Line detail worth recording: line 193 of `dev/skill-map.md` reads "decide again at T106" (not "when T106 lands"); same trigger and same intent as lines 10 and 171, so no drift and no BLOCKED.

## Changes

### dev/skill-map.md, line 10 (section 0, G5 decision 4 bullet)

Before:

    4. `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again when T106 lands.

After:

    4. `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again when T106 lands. Note 2026-12-22: the trigger has fired and is resolved - T106 landed (9 cards; skill built and reviewed in T111 and T076-e10), the union of the two hands is 16 cards (three shared), exactly at the 16-card ceiling, and the human kept the two skills separate (2026-12-03).

Rationale for this phrasing: a section-0 bullet carries the full note in running prose, original sentence kept verbatim in front.

### dev/skill-map.md, line 171 (section 4 table, row 2, Proposal cell)

Before (Proposal cell):

    Keep separate; decide again when T106 lands. If T106 adds 4 cards the union is about 16, then merge into `kernel-hang-analysis` is possible.

After (Proposal cell):

    Keep separate; decide again when T106 lands. If T106 adds 4 cards the union is about 16, then merge into `kernel-hang-analysis` is possible. Note 2026-12-22: resolved - T106 landed with 9 cards, the union is 16 cards (three shared), exactly at the ceiling, so no merge; the human kept them separate (2026-12-03).

Rationale for this phrasing: a table row gets the compact form, and the note answers the row's own condition ("if T106 adds 4 cards ... merge is possible") with "so no merge"; no pipe character added. The Reason cell of the same row ("G5: resolved, keep separate; decide again at T106.") is untouched; the row as a whole is marked resolved by the Proposal note.

### dev/skill-map.md, line 193 (section 5, "Decisions at G5" item 4)

Before:

    4. Resolved: `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again at T106.

After:

    4. Resolved: `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again at T106. Settled 2026-12-22: T106 landed (9 cards), the union of the two hands is 16 cards with three shared, and the human kept them separate (2026-12-03).

Rationale for this phrasing: the item already opens with "Resolved:", so the note uses "Settled" to avoid repeating the word and adds the same three facts.

Count: 3 lines edited in `dev/skill-map.md`.

### dev/worker-brief.md, section 2 (line added after the "Never delete a git-ignored folder" bullet)

Before (section 2, last two lines):

    - Delete only temporary files you created. List them in the reply. Never delete a file that existed before or is tracked.
    - Never delete a git-ignored folder such as `tools/__pycache__` or anything under `dev/cache` or `dev/research`; kill no process.

After:

    - Delete only temporary files you created. List them in the reply. Never delete a file that existed before or is tracked.
    - Never delete a git-ignored folder such as `tools/__pycache__` or anything under `dev/cache` or `dev/research`; kill no process.
    - Run every python command with `-B` (or `PYTHONDONTWRITEBYTECODE=1`) so no `__pycache__` appears; then there is nothing to clean.

Placement: directly after the never-delete bullet, so the `-B` rule reads as the prevention of the situation the previous two bullets handle; text is the line RB-4 item (j) records as the minimal fix.

### dev/decisions.md, entry 44 option (b) (line 336)

Before:

      - (b) deferred (N9-R side effect): is_message is shared by all topics, so a command holding a placeholder whose program name is not in COMMAND_STARTS now passes; exactly 4 of the 81 added records are such commands (3 stress-ng, 1 valgrind), all unmapped, so every check is not-checkable - noise only; the follow-up is to add stress-ng and valgrind to COMMAND_STARTS;

After:

      - (b) deferred (N9-R side effect): is_message is shared by all topics, so a command holding a placeholder whose program name is not in COMMAND_STARTS now passes; exactly 4 of the 81 added records are such commands (3 stress-ng, 1 valgrind), all unmapped, so every check is not-checkable - noise only; the follow-up is to add stress-ng and valgrind to COMMAND_STARTS (note 2026-12-22: done in N14, commit 1678a06 - COMMAND_STARTS names stress-ng and valgrind);

Only this line changed in `dev/decisions.md`; entry 44's Status line and the rest of the file are untouched.

## Checks

- `git diff --stat` (my three files): `dev/decisions.md | 2 +-`, `dev/skill-map.md | 6 +++---`, `dev/worker-brief.md | 1 +`, total `3 files changed, 5 insertions(+), 4 deletions(-)`.
- `git status --short`: the three files above plus the concurrent lanes' known paths only - MC1 (`deck/cards/support-bundles/sosreport-collect-low-impact-archive.md`, `deck/cards/support-bundles/supportconfig-collect-low-impact-archive.md`, `deck/index.jsonl`, `tools/man-check/packages.txt`, four `skills/*/references/*` files, untracked `dev/logs/MC-1.md`) and TC1 (`dev/taskcommit.md`, `tools/taskcommit`, `tools/test_taskcommit.py`, untracked `dev/logs/TC-1.md`). Nothing else.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1309 tests in 59.634s` / `OK`.
- No `__pycache__` or `.pyc` anywhere (`find . -name "__pycache__" -o -name "*.pyc"`: empty).
- Only file written besides the three edits: `dev/logs/DH-4.md`.

STATUS: DONE
cost: in=62000 out=5200 (estimate)
- Push done 2026-12-22 at the human's request: bbc6332..990bec4  main -> main.

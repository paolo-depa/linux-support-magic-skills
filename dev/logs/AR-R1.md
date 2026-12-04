# AR-R1: review of AR-B1 (runbook code removal) and AR-B2 (runbooks/ deletion)

Task AR-R1. Lane: AR-R1. Role: reviewer. Tier: H. Local only. No file outside this log was edited.

## AR-B1: approved

Method: `git diff tools/_lib.py tools/build.py tools/validate.py`, `git status --short`, greps over tools/. All runs used `PYTHONDONTWRITEBYTECODE=1`.

1. Code removal, no behaviour change for cards or skills.
   - `grep -rnE 'RUNBOOKS|Runbook|load_runbook|UNCONVERTED|\bAREAS\b|\bMODES\b|lib\.SECTIONS|_runbooks' tools` (excluding `__pycache__`) -> 0 hits, exit 1 (no match). `tools/hedgelint` has its own local `SECTIONS` tuple, not the library one; untouched.
   - `known` in validate.py: before `set(ids) | {runbook ids}`, now `set(ids)`. The 13 runbook ids (file stems of the deleted files) match no card file in `deck/cards/*/` (checked per stem), so the set of card ids is identical; only the dead runbook ids left it. Skills still validate: 0 errors.
   - `expected_skill_files()` lost its `_runbooks` parameter; its only callers are `build.py` itself (`plan` consumers) and `validate.check_skill_copies(rep)`, which now calls it with no argument. `grep -n 'expected_skill_files\|skill_refs\|check_skill_copies' tools` -> definitions plus validate.py:427, 441, 518; all consistent. No test passes the removed argument (no hit in `tools/test_*.py`).
   - `skill_refs` fallback to `references/*.md` is gone: `read_manifest(skill) or []`. All 19 skills have `references.txt` (loop over `skills/*/` found no missing manifest), so the fallback was unreachable.
   - `build.plan()` still skips a skill without a manifest silently; with no fallback and every skill converted this is the same outcome. Minor note: a new skill folder without `references.txt` is now skipped without the old warning; the skeleton check in validate is not changed by this diff. Not a defect for this task.
   - `Card.topic` (`tools/_lib.py:110`) stays. `dataclass` and `field` imports are still used by `Card`.
2. Live-path grep. `grep -rnIE 'runbooks/|tools/convert|runbooks\b'` over tools, .github, docs, README.md, CONTRIBUTING.md, skills, deck, dev (excluding logs, cache, research, adr, __pycache__) -> no live read. Hits are history or prose: `dev/backlog/PROTOCOL.md:88` (T082 note), `dev/backlog/INDEX.md` (task rows), `dev/AUDIT.md`, `dev/e5-fact-survey.md`, `dev/pilot-report.md`, `dev/skill-set.md`, `dev/skill-map.md`, `dev/decisions.md`, `dev/drafts/...`. Nothing in tools/, .github/, docs/, README.md, skills/ or deck/ matches. Outside the listed scope: `LICENSE` lines 3, 5, 11 still name `runbooks/` and "each runbook" (license text is human-only; already recorded in `dev/decisions.md:306`, item (a)).
3. Tests and tools (exit codes):
   - `python3 tools/test_*.py`, 18 files, each exit 0.
   - `python3 tools/validate.py -q` -> `196 cards, 19 skills: 0 errors, 171 warnings`, exit 0.
   - `python3 tools/export.py --check` -> `196 records OK: deck/index.jsonl`, exit 0.
   - `python3 tools/build.py --check` -> `19 skills, references up to date`, exit 0.
   - `python3 tools/eval.py` -> exit 0; prose 0.99 (282 questions), log 0.96 (67 questions), overall 0.98; 282+67 = 349 questions. Not below 0.98.
   - `ls deck/cards | wc -l` -> 13 topics; `deck/index.jsonl` -> 196 lines.

Defects by class: none found. Unchecked: pyflakes is not installed (no install allowed), so unused names were checked by reading the diff only.

## AR-B2: approved

- `ls runbooks` -> no such directory, exit 2 (expected).
- `git ls-files runbooks | wc -l` -> 13 (tracked in HEAD); `git diff --name-only --diff-filter=D` -> 14 deletions: the 13 `runbooks/` files plus `tools/convert`, nothing else (the one non-`runbooks/` path is `tools/convert`).
- Deleted set: collection (2), kernel (9), memory (2) = 13.
- Validator, build check and tests pass without the folder (see AR-B1 runs).

Defects: none. Unchecked: the deleted text was not re-read; its history stays in git (`9cc9291` and others, as cited in dev/e5-fact-survey.md).

Audit table: no claim changed, no row.

Result: both tasks approved; the orchestrator may commit them. Item for the human: `LICENSE` still names `runbooks/` (already logged in dev/decisions.md).

Temporary files removed: `/tmp/opencode/t.out`.

STATUS: DONE
cost: in=60000 out=5000 (estimate)

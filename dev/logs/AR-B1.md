# AR-B1: remove the retired runbook import path from code

Task AR-B1. Lane: AR-B1. Role: editor. Tier: M. Local only.

## Files changed

- `tools/convert` (deleted)
- `tools/_lib.py`
- `tools/validate.py`
- `tools/build.py`
- `dev/logs/AR-B1.md` (this log)

## Pre-edit grep for the removed names

Command: `grep -rnw -E 'RUNBOOKS|Runbook|load_runbook|UNCONVERTED|AREAS|MODES|SECTIONS|_runbooks' tools/ .github/ dev/` with `dev/logs`, `dev/cache`, `__pycache__` excluded.

Hits outside the four tool files:

| Name | Outside hits |
| --- | --- |
| `RUNBOOKS` | none |
| `load_runbook` | none |
| `UNCONVERTED` | none |
| `AREAS` | none |
| `MODES` | none |
| `_runbooks` | none |
| `Runbook` | `dev/GLOSSARY.md:13` (`_Avoid_: Runbook`, the deprecated term itself) and 26 headings in `dev/research/*.md` (that folder is git-ignored, `git ls-files dev/research` is empty) |
| `SECTIONS` | `tools/hedgelint:30` defines its own local `SECTIONS` tuple (used at line 232); the same word, not `lib.SECTIONS`, no import or use of the library constant |

None of these is a code dependency on the removed API: no file imports, calls or reads `RUNBOOKS`, `Runbook`, `load_runbook`, `load_runbooks`, `lib.AREAS`, `lib.MODES`, `lib.SECTIONS` or `_runbooks`. The prose mentions of the retired word in `dev/` (14 tracked files, four of them ADRs; for example `dev/GLOSSARY.md`, `dev/skill-set.md`, `dev/backlog/INDEX.md`, `dev/skill-map.md`) belong to the documents lanes; ADRs are excluded from this task by instruction. `.github` has no hit. `runbooks/` is untouched.

## Edits and checks

1. `tools/convert` deleted.
   - Check: `ls tools/convert` -> no such file; `git status --short` -> `D tools/convert`.
   - Check: no test, doc or tool calls it (`grep -rn "tools/convert" tests/ docs/ README.md CONTRIBUTING.md .github/ tools/` -> no code hit; prose hits remain only in ADRs and dev docs).
2. `tools/_lib.py`: deleted `RUNBOOKS`, `AREAS`, `MODES`, `SECTIONS`, `class Runbook`, `load_runbook`, `load_runbooks`; kept `CARD_SECTIONS`, `Card` and `Card.topic`.
   - Check: word grep for the eight names in `tools/` -> 0 text hits.
3. `tools/validate.py`: docstring line 12 no longer mentions runbooks; `main()` drops `lib.load_runbooks()` and the known union, `known = set(ids)`; `check_skill_copies(rep)` has no runbooks parameter; its body calls `build.expected_skill_files()`.
   - Check: `grep -n "runbook\|check_skill_copies\|known =" tools/validate.py` -> only `known = set(ids)` and `def check_skill_copies(rep)`.
4. `tools/build.py`: deleted `UNCONVERTED` and its three uses, the `conversion task pending` warning block, the `references/*.md` fallback in `skill_refs` (now `read_manifest(skill) or []`) and the `_runbooks` parameter of `expected_skill_files()`; its callers updated (validate only).
   - Check: `grep -n "UNCONVERTED\|_runbooks\|conversion task pending\|legacy runbook" tools/build.py` -> no match.
5. Module import check: `python3 -c "import _lib, build, validate"` -> imports ok.

## Verification

- `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (pre-existing card-size warnings).
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --check` -> `196 records OK: deck/index.jsonl`.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py --check` -> `19 skills, references up to date`.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py` -> prose 0.99 (282), log 0.96 (67), overall 0.98.
- All 18 `tools/test_*.py` pass (each exit 0).
- Acceptance grep over `tools/`: `RUNBOOKS`, `Runbook`, `load_runbook`, `UNCONVERTED`, `AREAS`, `MODES`, `lib.SECTIONS`, `_runbooks` -> 0 text hits. The only binary matches are stale `.pyc` files in the git-ignored `tools/__pycache__` (created before this task; the worker brief forbids deleting that folder, and new runs used `PYTHONDONTWRITEBYTECODE=1`).

## Not mine

`git status --short` also shows `.gitattributes`, `.github/ISSUE_TEMPLATE/card-request.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/validate.yml`, `CONTRIBUTING.md`, `dev/AUDIT.md`, `dev/SOURCES.md`, `dev/skill-map.md`, `dev/backlog/templates/commit.md`, `dev/taskcommit.md`, `docs/INSTALL.md`, and untracked `dev/logs/AR-A3.md`, `AR-A4.md`, `AR-A5.md`, `AR-V.md`; those belong to other lanes.

Result: the retired runbook import path is gone from code; all checks pass; prose mentions in docs and ADRs are left to their own lanes.

STATUS: DONE
cost: in=31000 out=2400 (estimate)

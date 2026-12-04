# AR-B3: README tools row, PROTOCOL Deletions and Commits

Task AR-B3. Lane: AR-B3. Role: editor. Tier: M. Local only.

## Files changed

- `README.md`
- `dev/backlog/PROTOCOL.md`
- `dev/logs/AR-B3.md` (this log)

## Edits and checks

1. `README.md` line 41, the tools row: dropped `convert` and listed every executable tool found with `ls tools`, by name and with no description. Names: `build.py`, `check-kmsg`, `check-man`, `claimcheck`, `eval.py`, `export.py`, `fetch-sources`, `fixtures/build.py`, `hedgelint`, `install.sh`, `kgrep`, `lane-brief`, `lanecheck`, `ledger`, `mkmanifest`, `mkprompt`, `skeleton`, `snapshot`, `task`, `taskcommit`, `validate.py`. `fixtures/build.py` is the one tool inside a subfolder; `kmsg-check` and `man-check` hold only data files, and `__pycache__`, `_lib.py` and the `test_*` files are excluded as the task says.
   - Check: `test -e tools/<name>` for all 21 names -> every one `ok`.
   - Check: `grep -n convert README.md` -> no match.
2. `PROTOCOL.md` Deletions: changed `scripts/install.sh` to `tools/install.sh`; appended the approved line `2026-12-04: T082 approved by the human: runbooks/ and tools/convert were removed.`. Left `scripts/github-setup.sh` in place because the text states it as a file T002 deletes, not as one that still exists.
   - Check: `grep -n scripts/install.sh` -> no match; the new line is `PROTOCOL.md:88`.
3. `PROTOCOL.md` Commits: replaced the "move to `tools/taskcommit` once T192 is done. Until then ..." wording with "are done by `tools/taskcommit`, with `dev/backlog/templates/commit.md` as the worker template".
   - Check: `grep -n T192` -> no match.

## Note on the acceptance grep

The acceptance asks for no `convert` in the two files, but edit 2 requires the approved line that itself contains `tools/convert`. So `grep -n convert README.md dev/backlog/PROTOCOL.md` matches only `PROTOCOL.md:88`, the mandated removal record; the README tool entry is gone and no other `convert` remains.

## Verification

- `PYTHONDONTWRITEBYTECODE=1 python3 tools/test_taskcommit.py` -> Ran 19 tests, OK.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (pre-existing card-size warnings).

## Not mine

`git status --short` also shows modified `.gitattributes`, `.github/ISSUE_TEMPLATE/card-request.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/validate.yml`, `CONTRIBUTING.md`, `dev/AUDIT.md`, `dev/SOURCES.md`, `dev/skill-map.md`, `dev/backlog/templates/commit.md`, `dev/taskcommit.md`, `docs/INSTALL.md`, `tools/_lib.py`, `tools/build.py`, `tools/validate.py`, the deleted `tools/convert`, and untracked `dev/logs/AR-A1.md`, `AR-A2.md`, `AR-A3.md`, `AR-A4.md`, `AR-A5.md`, `AR-B1.md`, `AR-V.md`; those belong to other lanes.

Result: the three edits are in place and both required checks pass.

STATUS: DONE
cost: in=24000 out=1700 (estimate)

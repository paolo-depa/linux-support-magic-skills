# AR-A4 - five stale statements in non-card files

Task AR-A4. Lane: AR-A4. Role: editor. Tier: M.

## Files changed

- `.github/workflows/validate.yml`
- `.github/ISSUE_TEMPLATE/card-request.yml`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `CONTRIBUTING.md`
- `.gitattributes`
- `dev/logs/AR-A4.md` (this log)

## Edits and checks

1. `validate.yml` last comment block (was lines 51 to 54), comments only.
   - Old: reports "committed under dev/logs/", `build.py` "rewritten in T095", "until then ...".
   - New: reports are not committed; `build.py` generates and checks `skills/*/references` as the step at line 28 does.
   - Check: `grep -rn T095 .github CONTRIBUTING.md .gitattributes` -> no match.
   - Check: `python3 -c` `yaml.safe_load` on the file -> parsed, no error.
2. `card-request.yml` topic dropdown: old options were the removed `AREAS` list (10 names), now `lib.TOPICS` (13 names), same order.
   - Comparison run in the repo with `yaml.safe_load` against `tools/_lib.TOPICS`: `dropdown == TOPICS: True 13 13`.
   - Options: vmcore, kernel-log, system-log, process-core, binary-analysis, debug-artifacts, support-bundles, performance, live-system, packages, time-dns-tls, ha-cluster, hardware.
   - It is a flow sequence split over three lines, still valid YAML (the same `yaml.safe_load` call above loaded it).
3. `CONTRIBUTING.md` lines 28 to 31 and `.github/PULL_REQUEST_TEMPLATE.md` line 15: the four test-file lines (PR: two) became `all tools/test_*.py (CI runs each)`; in the bash block it is a `#` comment so the block stays valid.
   - Check: `grep -rn "test_validate\.py\|test_kmsg\.py\|test_man\.py\|test_skeleton\.py" CONTRIBUTING.md .github/PULL_REQUEST_TEMPLATE.md` -> no match.
4. `.gitattributes` lines 1 to 3 removed (`INDEX.md`, `index.json`, `llms.txt`); `skills/*/references/**` and `* text=auto eol=lf` kept.
   - Check: `grep -n "INDEX.md\|index\.json\|llms\.txt" .gitattributes` -> no match; `ls` of the repo root shows none of the three files exist.

## Validator

`python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings` (warnings are pre-existing card size warnings, none from these files).

## Not mine

`git status --short` also shows `dev/AUDIT.md`, `dev/SOURCES.md`, `dev/backlog/templates/commit.md`, `dev/taskcommit.md`, `docs/INSTALL.md` modified and `dev/logs/AR-V.md` untracked; those belong to other lanes.

Result: five edits made, YAML parses, dropdown equals TOPICS, validator clean.
STATUS: DONE
cost: in=6200 out=1450 (estimate)

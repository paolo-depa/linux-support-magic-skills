# N6-W1-pk: retag topic `packages` from the check-man apply (2026-12-14)

Task N6-W1-pk. Lane: N6-W1-pk. Goal: run the check-man apply for the `packages` topic and
prove the diff is exactly the expected tag flips.
May change only: `deck/cards/packages`, `dev/logs/N6-W1-pk.md`.

## Files changed
- `deck/cards/packages/package-manager-lock-holder-before-any-delete.md` (1 line)
- `deck/cards/packages/rpm-database-check-on-a-copy-before-rebuild.md` (5 lines)
- `dev/logs/N6-W1-pk.md` (this log)

No other file was written by this task. `tools/check-man`, `tools/test_check_man_out.py` were
already modified before the task started (N6-D state), and the other `deck/cards/<topic>` files
were changed by the parallel lanes; both are named in the git status check below.

## Command (command, exit code, result)
| # | Command | Exit | Result |
| - | - | - | - |
| 1 | `PYTHONDONTWRITEBYTECODE=1 python3 tools/check-man --offline --topic packages --out /tmp/opencode/N6-W1-pk-dry` | 0 | dry run, cards unchanged; proposals inspected before any write |
| 2 | `git checkout -- deck/cards/packages` | 0 | discarded step 1's report-only state; no card had been written yet |
| 3 | `PYTHONDONTWRITEBYTECODE=1 python3 tools/check-man --apply --topic packages --out /tmp/opencode/N6-W1-pk-apply` | 0 | "applied 6 card change(s)", 6 lines listed; no pull, no `podman run`, no install (all three images `present`, all needed tools cached) |

Step 1 ran `--offline` first to guarantee no container or pull while reading the proposals; step 3
is the fact-source command verbatim (no `--offline`), as N6-R did, and its output showed no
container, pull or install. The probes in step 1 and step 3 propose the same six flips.

## Edits and their check
| Card | Row | Before | After | Same as fixture (command, row) |
| - | - | - | - | - |
| package-manager-lock-holder-before-any-delete | 2 | `unverified` | `man` | yes, `ls -l <LOCKFILE>` |
| rpm-database-check-on-a-copy-before-rebuild | 3 | `unverified` | `man` | yes, `cp -a <DBDIR> <COPY>` (rhel) |
| rpm-database-check-on-a-copy-before-rebuild | 4 | `unverified` | `man` | yes, `cp -a <DBDIR> <COPY>` (sles) |
| rpm-database-check-on-a-copy-before-rebuild | 5 | `unverified` | `man` | yes, `rpmdb --verifydb --dbpath <COPY>` (rhel) |
| rpm-database-check-on-a-copy-before-rebuild | 10 | `unverified` | `man` | yes, `rpmdb --rebuilddb` (rhel) |
| rpm-database-check-on-a-copy-before-rebuild | 11 | `unverified` | `man` | yes, `rpmdb --rebuilddb` (sles) |

Checks run (all PASS):
- `git diff --numstat deck/cards/packages` -> `1 1` and `5 5`, so exactly 6 changed lines in 2 files.
- `git diff -U0 deck/cards/packages` -> 6 added and 6 removed lines, every one a Commands-table
  tag cell `unverified` -> `man`; the (card, command) set equals the 6 `topic: packages` entries of
  `/tmp/opencode/N6/flips-59.json` (script comparison printed `match: True`, all new tags `man`).
- `git diff deck/cards/packages` has no `verified:` line, so neither card-level `verified` field
  moved; both stay `unverified`, which is still the lowest row tag in each card (row 1 of the
  lock-holder card and row 6 of the rpm-database card stay `unverified`).
- Row 6 (`sles`, `rpmdb --verifydb --dbpath <COPY>`) is deliberately not flipped: the cached SLES
  help reports the flag missing, so its proposal stays `unverified`. The fixture agrees.
- No file outside `deck/cards/packages` is mine: `git status --short` shows only my two cards plus
  other lanes' cards (binary-analysis, kernel-log, process-core, support-bundles, system-log,
  vmcore), N6-D's `tools/check-man` and `tools/test_check_man_out.py`, and untracked
  `dev/logs/N6-*.md` files of other lanes.

## Validator
- `python3 tools/validate.py --cards-dir deck/cards` -> `212 cards, 0 skills: 0 errors, 2 warnings`,
  exit 0. Both warnings are pre-existing and in cards this lane did not touch
  (`debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers`,
  `live-system/stuck-process-first-split-by-state-letter-and-syscall`).
- `python3 tools/validate.py` (whole deck) -> `22 errors, 2 warnings`, exit 1. Every error is
  `references/<id>.md differs from its source card` (20 of them) or `deck/index.jsonl: out of date`;
  two of the 20 are my cards under `skills/package-and-livepatch-forensics/references/`, the rest
  are the other lanes' cards. These are generated files that `tools/build.py` and `tools/export.py`
  own, and by `dev/backlog/EXECUTION.md` (lane rule 2) the run's closing step rebuilds them; a lane
  writes neither, and this lane's write set excludes them. `tools/build.py --check` lists exactly
  those 20 references as out of date and nothing else, so the card tree itself validates clean.

## Notes for the reviewer
- Two flipped cells name a path placeholder (`ls -l <LOCKFILE>`, `cp -a <DBDIR> <COPY>`).
  `dev/worker-brief.md` section 4 keeps path rows `unverified`; the N6-D `names_path_or_script`
  guard only catches tokens that start with `/`, so a `<PLACEHOLDER>` path still becomes `man`.
  The fixture and the whole-deck dry run both expect these flips, so this lane applied them; the
  guard's scope for placeholder paths is worth a decision, not a lane edit.

## Result
The `packages` topic apply changed exactly the 6 expected Commands-table tag cells in 2 cards,
`unverified` -> `man`, matching the `topic: packages` entries of the flips-59 fixture; no
`verified:` line moved, no file outside `deck/cards/packages` was written, and the card tree
validates with 0 errors and the 2 pre-existing warnings.
STATUS: DONE
cost: in=31000 out=2200 (estimate)

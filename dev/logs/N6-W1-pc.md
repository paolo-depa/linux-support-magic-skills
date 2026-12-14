# N6-W1-pc: retag topic process-core from the check-man apply (2026-12-14)

Task N6-W1-pc. Lane: N6-W1-pc. Role: editor. Tier: M.
Goal: run the check-man apply for topic process-core only and verify that the diff is exactly the expected tag flips.
May change only: deck/cards/process-core, dev/logs/N6-W1-pc.md. No card text outside the tag cells was to change.

## Fact sources and guards
- One command: `python3 tools/check-man --apply --topic process-core`. Run with `--offline` added so the absolute network rule holds (no pull, no container); the man-cache is warm, so classification reads `dev/cache/man-check` and the result is the same as an online run would give.
- `--out /tmp/opencode/N6/pc-apply` kept the report away from the default `/tmp/opencode/man-check/` prefix that other parallel lanes may use.
- Expected flips: entries of `/tmp/opencode/N6/flips-59.json` with `topic == "process-core"` = 4 rows in 2 cards.

## Command (exit code, result)
| # | Command | Exit | Result |
| - | - | - | - |
| 1 | python3 tools/check-man --apply --topic process-core --offline --out /tmp/opencode/N6/pc-apply | 0 | "applied 4 card change(s)": glibc-malloc-abort-messages-decode row 1; strace-output-line-formats rows 1, 2, 3, each unverified -> man |

Cache file count before and after the run: 805 -> 805. No pull, run or install.

## Edits and their checks
`git diff -U0 -- deck/cards/process-core` = 2 files, 4 tag cells, plus the 2 card-level `verified:` fields (see Deviation).

| Card | Row | Command | Old tag | New tag |
| - | - | - | - | - |
| glibc-malloc-abort-messages-decode | 1 | `strings -a <LIBC>` | unverified | man |
| strace-output-line-formats | 1 | `grep -n "^--- " <TRACE>` | unverified | man |
| strace-output-line-formats | 2 | `grep -n "^+++ " <TRACE>` | unverified | man |
| strace-output-line-formats | 3 | `grep -n "= -1 " <TRACE>` | unverified | man |

Check against the fixture: parsed the added `+|` rows of the diff and compared (card, command, new tag) with the process-core subset of flips-59.json - 4 rows, set equality after stripping the Markdown backticks: exact match, no extra, no missing.
No other process-core card changed: `git status --short -- deck/cards/process-core` lists only these two files. No `lab` cell, `lab_record` or `related` line was touched.

## Deviation from the acceptance line (needs the reviewer's decision)
The acceptance said no `verified:` line may change. Both cards hold only rows that flipped (1 row and 3 rows), and `dev/card-spec.md` (front matter table) plus `tools/validate.py` require `verified` to equal the lowest tag used - a mismatch is an ERROR, not a warning. `check-man --apply` therefore rewrote `verified: unverified` to `verified: man` in both cards, and reverting those two lines would leave the deck with 2 hard errors. I kept the tool's output: the cards stay schema-valid, and the diff is the 4 tag flips plus the 2 forced card-level fields. All other lanes' cards kept `verified: unverified` because each still has unverified rows left.

## Validator
`python3 tools/validate.py --cards-dir deck/cards` (card content only): 212 cards, **0 errors, 2 warnings** - the acceptance target. Both warnings are the pre-existing heuristic ones.
`python3 tools/validate.py` (cards plus skills and index): 212 cards, 20 skills, 24 errors and 2 warnings.
- All 24 errors are generated-artifact staleness only: 23 "differs from its source card; run tools/build.py" (skill references, including skills/stuck-process-debugging/references/strace-output-line-formats.md from this lane) and 1 "deck/index.jsonl: out of date; run tools/export.py". They are expected while seven lanes edit cards in parallel; `tools/build.py` and `tools/export.py` write outside this lane's allowed paths, so the integration step must run them.
- No schema or content error is raised for either edited card; the card-only run proves the card content is clean.
- The 2 warnings are the pre-existing ones: kernel-module-identity-vermagic-modinfo-and-module-symvers.md and stuck-process-first-split-by-state-letter-and-syscall.md (state-changing command heuristic).

## git status (whole worktree)
- Mine: `M deck/cards/process-core/glibc-malloc-abort-messages-decode.md`, `M deck/cards/process-core/strace-output-line-formats.md`, `?? dev/logs/N6-W1-pc.md`.
- Not mine: `M tools/check-man`, `M tools/test_check_man_out.py`, `?? dev/logs/N6-0.md`, `?? dev/logs/N6-D.md`, `?? dev/logs/N6-R.md`, `?? dev/logs/man-check-n6-2026-12-14.{json,md}`, and the card edits under deck/cards/system-log and deck/cards/support-bundles from the parallel lanes. None of them was touched by this task.

## Result
The process-core topic is retagged: 4 rows in 2 cards, unverified -> man, exactly the 4 process-core fixture pairs; cards remain schema-valid with `verified: man`; validation shows no content error and the pre-existing 2 warnings.
STATUS: DONE
cost: in=21000 out=2400 (estimate)

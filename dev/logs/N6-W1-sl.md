# N6-W1-sl: retag topic system-log (check-man --apply)

Task N6-W1-sl. Lane: N6-W1-sl. Role: editor. Tier: M.
May change only: `deck/cards/system-log`, `dev/logs/N6-W1-sl.md`.
Fact source: one command, `python3 tools/check-man --apply --topic system-log` (warm man-cache,
no container, no network). Expected flips: the 9 `system-log` rows of `/tmp/opencode/N6/flips-59.json`.

## Command run

| # | Command | Exit | Result |
| - | - | - | - |
| 1 | `python3 tools/check-man --apply --topic system-log` | 0 | "applied 9 card change(s)", 9 listed rows, all `unverified -> man` |

The 9 applied rows equal the 9 fixture rows, in fixture order (card, row, command):

| Card | Row | Command | Fixture row | Result |
| - | - | - | - | - |
| log-counting-and-deduplicating-messages | 2 | `uniq -c` | 2 | match |
| log-dmesg-ctime-drift | 1 | `dmesg -T` | 1 | match |
| log-dmesg-ctime-drift | 2 | `dmesg -e` | 2 | match |
| log-gaps-from-rate-limits-and-ring-wrap | 1 | `dmesg -d` | 1 | match |
| log-rotated-and-compressed-text-logs | 2 | `zgrep <PATTERN> <FILE_1> <FILE_2>` | 2 | match |
| log-rotated-and-compressed-text-logs | 3 | `zcat <FILE>.gz` | 3 | match |
| log-rotated-and-compressed-text-logs | 4 | `xzcat <FILE>.xz` | 4 | match |
| log-text-file-filtering-grep-awk | 4 | `awk '/<PATTERN>/ { print NR ": " $0 }' <TEXT_LOG>` | 4 | match |
| slow-user-lookup-nss-order-getent-and-pam-leg | 3 | `getent -s <SERVICE> passwd <NAME>` | 3 | match |

## Diff checks (`git diff -- deck/cards/system-log`)

| Check | Expected | Got |
| - | - | - |
| files touched | 6 | 6 (one per card named above) |
| changed lines (`-U0`, both sides) | 18 (9 pairs) | 18 |
| insertions / deletions | 9 / 9 | 9 / 9 |
| each changed line | one Commands-table tag cell `unverified -> man` | yes, all 18 lines are the 9 old/new table rows |
| `verified:` line touched | none | none (`git diff \| grep verified:` empty) |
| other text changed | none | none; every hunk is `@@ ... @@` with the 9 single-line table rows |
| row numbers still align with fixture | 9/9 | 9/9 (re-read each card's `## Commands` body, header and `\| - \| - \| - \|` separator skipped) |

## Files outside my scope

`git status --short` also shows changed cards under `binary-analysis`, `kernel-log`, `packages`,
`process-core`, `support-bundles`, `vmcore`, `tools/check-man`, `tools/test_check_man_out.py` and
untracked `dev/logs/N6-*.md` / `dev/logs/man-check-n6-2026-12-14.*`. All pre-existing or other
N6 lanes; not mine, not touched (my N6-D state check: `M tools/check-man`,
`M tools/test_check_man_out.py` were already modified before I started).

## Validator

`python3 tools/validate.py` in the repo now reports 15 errors / 2 warnings, all of them
generated-artifact staleness (`skills/*/references/*.md differs from its source card`,
`deck/index.jsonl out of date`) caused by every N6 lane's card edits, including the six of mine.
Generated artifacts are N6-Z's scope (`dev/logs/N6-0.md` plan: N6-Z owns generated artifacts), so
I did not run `tools/build.py` / `tools/export.py` in the repo: that would write files outside my
lane and absorb other lanes' in-flight work.

To prove my edit is clean anyway, I copied the working tree (minus `.git` and `dev/cache`) to a
scratch directory, ran `tools/build.py`, `tools/export.py` and `tools/validate.py` there:
`212 cards, 20 skills: 0 errors, 2 warnings` - the two pre-existing CONFIRM WITH HUMAN
heuristics (debug-artifacts kernel-module-identity..., live-system stuck-process-first-...).
So with regenerated artifacts the deck validates with 0 errors, and no error is attributable to
the 9 tag flips.

## Leftovers

- Removed: `/tmp/opencode/N6-sl-check/` (my scratch copy of the tree used for the validator proof).
- Left in place, not deliverables: `/tmp/opencode/man-check/man-check-2026-12-14.json` and `.md`,
  the tool's own default report path, shared and overwritten by the other N6 lanes' runs.
- Not touched: git-ignored `tools/__pycache__` (worker brief section 2: never delete it).

STATUS: DONE
cost: in=62000 out=5200 (estimate)

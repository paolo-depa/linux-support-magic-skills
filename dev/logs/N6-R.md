# N6-R: whole-deck check-man dry run with the N6-D demote fix (2026-12-14)

Task N6-R. Lane: N6-R. Check goal: run the whole-deck check-man dry run with the N6-D
demote fix, write the report, and verify it against the N5-F baseline and the N6 fixtures.
May write only: dev/logs/N6-R.md, dev/logs/man-check-n6-2026-12-14.json, dev/logs/man-check-n6-2026-12-14.md.
No tracked file was edited; the two report files are the tool's own output.

## Preconditions (no container, pull or install can occur)
- podman 6.2.0. `podman image exists` (local check, no network): almalinux:10, registry.suse.com/bci/bci-base:15.6, debian:13 -> all PRESENT, so ensure_image returns "present" and never pulls.
- dev/cache/man-check/_candidates.json: both SLES candidates status=pulled, so probe_candidates skips re-probe (no pull).
- Cache warm from N5-F: every needed tool .man/.help/.missing already cached, so collect_image returns before any `podman run`.
- Run used the exact fact-source command (no --apply, no --offline); output showed no pull/run/install.

## Commands (command, exit code, one result line)
| # | Command | Exit | Result |
| - | - | - | - |
| 1 | PYTHONDONTWRITEBYTECODE=1 python3 tools/check-man --out dev/logs/man-check-n6-2026-12-14 | 0 | wrote dev/logs/man-check-n6-2026-12-14.json and .md; "dry run: cards unchanged". Wall ~1s. |
| 2 | find dev/cache/man-check -type f \| wc -l  (before run) | 0 | 805 |
| 3 | find dev/cache/man-check -type f \| wc -l  (after run) | 0 | 805 |

Cache file count unchanged: 805 -> 805. Wall time ~1s (well under the 5-minute limit).

## Verification (new report vs N5-F baseline + N6 fixtures)
Comparison used check-man's own parse_cards for exact (card,row) and deck-tag alignment.
All checks PASS:

| Check | Expect | Got |
| - | - | - |
| (card,row) key set | same 721 as baseline | 721 == 721, 0 only-base / 0 only-new |
| per (card,row) result vs N5-F | identical, all 721 | 0 diffs |
| record body except proposed_tag | identical | 0 diffs |
| new proposed man / lab | 111 / 25 | 111 / 25 (unverified 585) |
| baseline proposed man / lab | 151 / 25 (sanity) | 151 / 25 |
| demote-40 pairs proposed unverified | 40/40 | 40/40 |
| flips-59 pairs proposed man | 59/59 | 59/59 |
| proposed_tag changed set | == the 40 demote rows | changed 40 == demote 40 |
| direction of the 40 changes | man -> unverified | 40 x man -> unverified |
| deck tags of the 40 demote rows | already unverified | 40 x unverified |
| 0 downgrades (deck man/lab never proposed unverified) | 0 | 0 |
| result counts vs N5-F | 160/19/167/375 | confirmed 160, flag-missing 19, not-checkable 167, tool-missing 375 (sum 721) |

## git status difference
- Before this task: `M tools/check-man`; ` M tools/test_check_man_out.py`; `?? dev/logs/N6-D.md` (all pre-existing N6-D state).
- Added by this task: `?? dev/logs/man-check-n6-2026-12-14.json`; `?? dev/logs/man-check-n6-2026-12-14.md`.
- `?? dev/logs/N6-0.md` appeared from a parallel lane, not this task. No tracked file modified by this task.

## Snapshot / lanecheck
Not applicable: FACT_SOURCES names no files to snapshot and no lanecheck targets; verification was done directly against the named baseline and fixtures.

## Result
All acceptance criteria met. The N6-D demote fix changed only proposed_tag, exactly on the 40
demote rows (man -> unverified); every result value and every non-proposed_tag field matches the
N5-F baseline for all 721 rows; proposed man 111 and lab 25; 0 downgrades; no container, pull or
install occurred and the cache file count stayed at 805.
STATUS: DONE
cost: in=23000 out=1800 (estimate)

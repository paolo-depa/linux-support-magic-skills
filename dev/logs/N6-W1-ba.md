# N6-W1-ba: retag topic binary-analysis from the check-man apply (2026-12-14)

Task N6-W1-ba. Lane: N6-W1-ba. Role: editor. Tier: M.
Goal: run the check-man apply for topic binary-analysis only and verify that the diff is exactly the expected tag flips.
May change only: deck/cards/binary-analysis, dev/logs/N6-W1-ba.md.

## Fact source and guards
- One command: `python3 tools/check-man --apply --topic binary-analysis`. Run with `--offline` added so the absolute rule "no container or network" holds: `collect_image` returns early on a warm cache and `ensure_image` never pulls. After the run `find dev/cache/man-check -newermt '-30 minutes'` printed nothing, so no cache file was written and no container ran.
- `--out /tmp/opencode/N6-ba-apply` kept the report away from the default `/tmp/opencode/man-check/` prefix that the parallel lanes share.
- Expected flips: entries of `/tmp/opencode/N6/flips-59.json` with `topic == "binary-analysis"` = 16 rows in 7 cards.
- Dry run first (`--offline --topic binary-analysis --out /tmp/opencode/N6-ba-dry`, exit 0): parsed the 40 checked rows of the report, read each row's current tag from the card, and got exactly 16 changes, all `unverified -> man`, with the same card, row number and command as the fixture — set equality, no extra and no missing.

## Command (exit code, result)
| # | Command | Exit | Result |
| - | - | - | - |
| 1 | python3 tools/check-man --offline --apply --topic binary-analysis --out /tmp/opencode/N6-ba-apply | 0 | "applied 16 card change(s)" plus 3 card-level `verified:` updates (see Deviation) |

## Edits and their checks
`git diff -U0 -- deck/cards/binary-analysis` = 7 files, 16 tag cells unverified -> man, plus 3 card-level `verified:` lines.

| Card | Row | Command | Old | New |
| - | - | - | - | - |
| disassemble-around-the-crash-pc | 3 | `objdump -d --start-address=<START> --stop-address=<STOP> <BIN>` | unverified | man |
| dwarf-sections-and-split-debug-files | 4 | `objcopy --only-keep-debug <BIN> <DEBUGFILE>` | unverified | man |
| dwarf-sections-and-split-debug-files | 5 | `objcopy --add-gnu-debuglink=<DEBUGFILE> <BIN>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 1 | `file <FILE>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 2 | `nm <FILE>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 3 | `nm -D <FILE>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 4 | `nm -C -n --defined-only <FILE>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 5 | `addr2line -f -e <FILE> <ADDR>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 6 | `cp <FILE> <COPY>` | unverified | man |
| elf-symbol-tables-and-stripped-binaries | 7 | `strip <COPY>` | unverified | man |
| pie-address-to-file-offset-in-a-core | 3 | `eu-unstrip -n --core <CORE>` | unverified | man |
| pie-address-to-file-offset-in-a-core | 5 | `addr2line -f -e <BIN> <FADDR>` | unverified | man |
| shared-library-needs-without-running-the-binary | 2 | `objdump -p <FILE>` | unverified | man |
| shared-library-needs-without-running-the-binary | 3 | `ldd <FILE>` | unverified | man |
| stripped-binary-crash-without-symbols | 3 | `addr2line -f -e <FULL> <FADDR>` | unverified | man |
| x86-64-registers-and-calling-convention | 2 | `objdump -d <BIN>` | unverified | man |

Checks:
- `git diff -- deck/cards/binary-analysis | grep -c '^+.*| man |'` = 16; every added row line is a Commands cell that was `unverified` before.
- Each of the 16 (card, row, command) triples equals a fixture triple; no command text, no other table cell and no prose line moved.
- `git status --short -- deck/cards/binary-analysis` lists exactly those 7 files; no `lab` cell, `lab_record` or `related` line was touched.

## Deviation from the acceptance line (needs the reviewer's decision)
The acceptance says no `verified:` line may change, but `check-man --apply` also rewrites the card-level field, and `tools/validate.py` requires `verified` to equal the lowest tag used (an ERROR, not a warning). Three cards lost their last `unverified` Commands row and therefore moved:
- `dwarf-sections-and-split-debug-files`: `verified: unverified -> man`
- `elf-symbol-tables-and-stripped-binaries`: `verified: unverified -> man`
- `shared-library-needs-without-running-the-binary`: `verified: unverified -> man`

Checked on a throwaway worktree of HEAD in /tmp with my 7 cards copied in and those three lines reverted: `tools/validate.py` then reports `verified: unverified must equal the lowest tag used (man)` as 3 hard errors. The fixture only ever compared Commands tag cells, so it cannot express this field. I kept the tool's output; the diff is 16 tag flips plus the 3 forced card-level lines, and the 4 other cards keep `verified: unverified` because each still has an unverified row.

## Validator
- `python3 tools/validate.py --cards-dir deck/cards`: 212 cards, **0 errors, 2 warnings** — the acceptance target for card content. Both warnings are the pre-existing heuristic ones (`kernel-module-identity-vermagic-modinfo-and-module-symvers.md`, `stuck-process-first-split-by-state-letter-and-syscall.md`).
- `python3 tools/validate.py` (cards plus skills and index): 212 cards, 20 skills, 24 errors, 2 warnings. All 24 are generated-artifact staleness from the parallel lanes: 23 "differs from its source card; run tools/build.py" and 1 "deck/index.jsonl: out of date; run tools/export.py". No binary-analysis card is dealt into any skill (`skills/*/references/` holds none of the 10 binary-analysis card ids), so none of these errors names my topic. `tools/build.py` and `tools/export.py` write outside this lane's allowed paths, so the integration step must run them.

## Not mine
`M tools/check-man`, `M tools/test_check_man_out.py`, the card edits under deck/cards/kernel-log, packages, process-core, support-bundles, system-log, vmcore, and `?? dev/logs/` entries of the other lanes and of N6-0/N6-D/N6-R. None of them was touched by this task.

## Files changed
- deck/cards/binary-analysis/disassemble-around-the-crash-pc.md
- deck/cards/binary-analysis/dwarf-sections-and-split-debug-files.md
- deck/cards/binary-analysis/elf-symbol-tables-and-stripped-binaries.md
- deck/cards/binary-analysis/pie-address-to-file-offset-in-a-core.md
- deck/cards/binary-analysis/shared-library-needs-without-running-the-binary.md
- deck/cards/binary-analysis/stripped-binary-crash-without-symbols.md
- deck/cards/binary-analysis/x86-64-registers-and-calling-convention.md
- dev/logs/N6-W1-ba.md

## Result
The binary-analysis topic is retagged: 16 rows in 7 cards, unverified -> man, exactly the 16 fixture pairs; 3 card-level `verified:` lines follow the deck rule and keep the cards schema-valid; card-tree validation reports 0 errors and the 2 pre-existing warnings. The fixture should be amended to carry the card-level field for the three cards whose last unverified row flipped.
STATUS: DONE
cost: in=32000 out=3600 (estimate)

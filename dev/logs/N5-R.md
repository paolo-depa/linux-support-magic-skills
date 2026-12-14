# N5-R: H review of batch N5 (E4 retag)

Files changed: none (this log: dev/logs/N5-R.md).

Scope read: `git diff` of deck/cards/debug-artifacts/, deck/index.jsonl, skills/, tools/check-man, tools/test_check_man_out.py, tools/man-check/packages.txt; tools/test_check_man_parse.py; dev/logs/man-check-2026-12-14-e4.{json,md}, man-check-2026-12-14.{json,md}; the nine lane logs; dev/man-check.md, dev/worker-brief.md section 4, dev/decisions-archive.md entry 15, dev/AUDIT.md line 72, dev/backlog/PROTOCOL.md. No card or tool edited; no container run.

## Verdicts

1. Retag correctness: approved. The diff touches 11 cards, 37 lines out, 37 in. Every changed line is a Commands tag cell or a `verified:` line (6 cards flipped `unverified` to `man`; the other 5 are not all-man, so their `verified:` is untouched). 31 rows flipped `unverified` to `man`; no `man` row lost its tag; no `lab` tag appears in any diff line. All 31 flips match `confirmed` records in man-check-2026-12-14-e4.json (each `all` row confirmed on almalinux:10, bci-base:15.6 and debian:13; each family row on its family image; `missing: []` everywhere). The 3 pre-existing `man` rows (debuginfo-package-per-family rows 1 and 4, symbols-must-match-the-dump row 1) are unchanged. Card-level `verified` equals the lowest row tag in all 18 cards. Whether the flips are the right judgement is item 2 (8 rows are not).
2. The 8 new validator warnings: fixed. The 8 rows are path rows or `-ex`/`-iex` rows; human decision 15 (answered 2026-12-02, dev/decisions-archive.md) says the brief wins, and dev/worker-brief.md section 4 says "`unverified`: every path row, subcommand row, `-ex` or `-iex` text". dev/AUDIT.md line 72 already re-tagged the three `ls -l` rows of symbols-must-match-the-dump to `unverified` ("the tag would only say that `ls` exists"); the retag undid that logged fix. The check-man script classifies these rows as `man` because it checks only tool and flags (that is its documented scope, dev/man-check.md "Reviewers still judge meaning"); the reviewer's judgement here is that the row's subject is a path or gdb command text that the script never looked at. Per-row table below.
3. Tool changes: approved for code, fixed for one comment. `env` fix: `-u/--unset`, `-C/--chdir`, `-S/--split-string` consume one argument, `-i`, `-0`, `-v` do not; bounds-checked; `-uNAME` and `--unset=NAME` stay one token and are correctly not skipped; the `-S` case can at worst give `not-checkable`, never a wrong `man`. Tests cover `-u`, `-i`, `NAME=` and a `sudo -u` guard. `--topic`: the filter runs after `load_cards` and before `build_report`, so the report, the install set and `write_cards` (--apply) all see the filtered list; empty topic prints a clean message and returns 2 before any report file is written; three tests cover it. packages.txt: 12 rows, format matches the file (`<tool> <scope>:<pkg>`, a comment line each, each `none` has a reason). Package guesses: elfutils (all families) - stays as documented, installed cleanly everywhere. libdebuginfod1 / libdebuginfod1t64 - must be corrected: the comment says "confirmed by the N5-F dry-run install", but N5-F shows these are library packages that do not provide `debuginfod-find` on sles and debian (`.missing`), and `libdebuginfod1` is not in the AlmaLinux 10 repos (the binary comes from the base image); the comment should record that real outcome and that the sles/debian provider is still unknown (a human or a package-index lookup decides; no name recalled here). No tag changes today (every debuginfod-find row has a subcommand, so it stays `unverified`). subscription-manager - stays as documented: it is the RHEL package name; AlmaLinux 9 cannot confirm it, so the rhel9 row correctly ends `tool-missing`/`unverified`.
4. Generated artifacts: approved. deck/index.jsonl: 11 records changed, exactly the 11 retagged cards, only `hash`, `text`, `meta.verified` and `tokens` (the `text` diff is just the tag cells). skills/kernel-crash-analysis/references/symbols-must-match-the-dump.md: the same 4 tag cells as the card. dist/ unchanged. Note: after the item 2 fix these files must be regenerated again (see Fix list).
5. Whole-deck report health: approved. Counts reproduce from the JSON: 721 rows, confirmed 160, flag-missing 19, not-checkable 167, tool-missing 375; proposed `man` 151. Install outcomes match N5-F (almalinux:10 libdebuginfod1 absent but binary present; coreutils vs coreutils-single, tools present; bci-base:15.6 perf absent, rpm vs rpm-ndb, tool present; almalinux:9 subscription-manager `.missing`; debian:13 clean). No cache inconsistency: no tool has both a `.missing` and a `.present`/`.help`/`.man` file in one image dir; 805 files = the 804 in N5-F plus top-level `_candidates.json`; cache is git-ignored. Cosmetic only: the Images table lists bci-base:15.6 twice (family sles and release sles15sp6 map to the same image); `rhel` family rows are checked on almalinux:10 only (almalinux:9 serves only `rhel9` rows) - both are existing design, not breakage. Follow-up (not for this batch): 40 of the 151 whole-deck proposed-`man` rows are path or `-ex` rows that the validator will warn on; check-man should demote those itself before any further `--apply`.
6. Lane logs: fixed. N5-0, N5-D4, N5-P, N5-F0, N5-F1, N5-F, N3-1b all end `STATUS: DONE` and agree with the tree (HEAD 3fffdcd; 57 E4 rows; 21 tests; 31 flips; 11 cards; index and skill reference regenerated). N3-1 ends `STATUS: BLOCKED` and has no pointer to N3-1b; the sequence is only readable from N3-1b's side. Minor wording: N5-F labels the subcommand rows of debuginfo-package-per-family "kernel path"; the report says "no cached help for <subcommand>". Not blocking.

### Item 2: per-row table

Every row below is tagged `man` now. Row numbers are Commands-table rows as in the E4 report.

| Card | Row | Row text | Verdict | Reason |
| - | - | - | - | - |
| build-id-links-binary-core-and-debug-file | 4 | `gdb -nx -batch -ex "show debug-file-directory"` | fix: `unverified` | `-ex` text is a gdb command the script does not check (brief: "-ex or -iex text" is `unverified`); the subject is gdb's configured debug path, a runtime value |
| debuginfod-urls-make-analysis-tools-contact-servers | 2 | `gdb -nx -batch -iex "set debuginfod enabled off" -ex "info sharedlibrary" <BIN> <CORE>` | fix: `unverified` | `-iex`/`-ex` text; the safety claim (switches debuginfod off) rests on `set debuginfod enabled off`, which the script never looked at |
| kernel-module-identity-vermagic-modinfo-and-module-symvers | 4 | `less /lib/modules/<KVER>/build/Module.symvers` | fix: `unverified` | the row's content is the Module.symvers path per family; `less` documented says nothing about it (the card's own Pitfalls: sles and debian paths not checked) |
| kernel-module-identity-vermagic-modinfo-and-module-symvers | 5 | `zcat /boot/symvers-<KVER>.gz` | fix: `unverified` | same: path fact, `zcat` existing proves nothing |
| kernel-module-identity-vermagic-modinfo-and-module-symvers | 6 | `less /usr/src/linux-headers-<KVER>/Module.symvers` | fix: `unverified` | same: path fact |
| symbols-must-match-the-dump | 4 | `ls -l /usr/lib/debug/lib/modules/<KVER>/vmlinux` | fix: `unverified` | path fact; AUDIT.md line 72 already set this to `unverified` ("the tag would only say that `ls` exists") |
| symbols-must-match-the-dump | 5 | `ls -l /usr/lib/debug/boot/vmlinux-<KVER>.debug` | fix: `unverified` | same |
| symbols-must-match-the-dump | 6 | `ls -l /usr/lib/debug/boot/vmlinux-<KVER>` | fix: `unverified` | same |

Approved (not warned, no change): the other 23 new `man` rows, all plain tool-and-flags rows. Advisory, not blocking: rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module row 6 `make -C <KDIR> M=<SRC> modules` is tagged `man` on the strength of `make -C`; `M=<SRC>` and the `modules` target come from kbuild, not make's manual, and the row sits under a CONFIRM WITH HUMAN line. Approved as is; a human may prefer `unverified`.

## Fix list

1. Re-tag 8 rows `man` to `unverified` (card, row, old to new):
   - deck/cards/debug-artifacts/build-id-links-binary-core-and-debug-file.md, row 4 (gdb ... -ex "show debug-file-directory"): man to unverified.
   - deck/cards/debug-artifacts/debuginfod-urls-make-analysis-tools-contact-servers.md, row 2 (gdb ... -iex ... -ex ...): man to unverified.
   - deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md, rows 4, 5, 6 (less, zcat, less on Module.symvers paths): man to unverified.
   - deck/cards/debug-artifacts/symbols-must-match-the-dump.md, rows 4, 5, 6 (the three `ls -l` rows): man to unverified.
   Card-level `verified:` then becomes `unverified` in build-id-links-binary-core-and-debug-file, debuginfod-urls-make-analysis-tools-contact-servers and kernel-module-identity-vermagic-modinfo-and-module-symvers (symbols-must-match-the-dump stays `unverified`, row 2 is unverified). Then run `tools/build.py`, `tools/export.py`, `tools/validate.py`; expected 0 errors, 2 warnings (the pre-existing CONFIRM WITH HUMAN heuristics). This is a tag-cell change only; it needs the strongest tier to log `approved` or `fixed` before closing, as with the first retag. No new AUDIT.md entry: it restores the state AUDIT line 72 already logged.
2. tools/man-check/packages.txt, `debuginfod-find` comment (line "confirmed by the N5-F dry-run install (debian t64 transition)"): rewrite to the real outcome (libdebuginfod1 not in AlmaLinux 10 repos and the binary comes from the base image; libdebuginfod1 on bci-base:15.6 and libdebuginfod1t64 on debian:13 install but do not ship `debuginfod-find`; the sles and debian provider package is not yet known). The mapping itself: leave, or replace with a human-confirmed package name. No tag effect.
3. dev/logs/N3-1.md: append a closing note that the blocker (generated artifacts out of sync) was cleared by N3-1b and that the lane is complete as `STATUS: DONE` (N3-1 currently ends `STATUS: BLOCKED`).

## Test run

```
Ran 21 tests in 0.306s

OK
```

(`python3 -B -m unittest tools.test_check_man_parse tools.test_check_man_out tools.test_man 2>&1 | tail -3`; validate.py on the current tree: 212 cards, 20 skills: 0 errors, 10 warnings.)

Result: fixed with 3 items.
STATUS: DONE
cost: in=140000 out=9000 (estimate)

## Re-review (after N5-FX)
- Fix 1 (8 rows): verified. All 8 rows (build-id-links row 4; debuginfod-urls row 2; kernel-module-identity rows 4, 5, 6; symbols-must-match-the-dump rows 4, 5, 6) read `unverified`. The card diff is now 11 files, 26 lines out and 26 in, and holds only the other 23 retag cells I approved plus 3 `verified:` flips. Card-level: build-id-links, debuginfod-urls and kernel-module-identity are `unverified`, which is the HEAD value, so they show no `verified:` diff. symbols-must-match-the-dump was already `unverified` and stays so: it has `man` rows 1 and 3 but also `unverified` row 2 (`crash --build-id`), and the card-level value is the lowest row tag, so the worker was right to leave it. Only debug-kernel-flavor, debuild-dh-strip and kernel-flavor-suffix keep `verified: man` (all rows `man`).
- Fix 2 (packages.txt): verified. The `debuginfod-find` mapping line is unchanged; its comment now records the real N5-F outcomes (rhel binary from the AlmaLinux 10 base image, libdebuginfod1 not in its repos; sles and debian packages do not ship the binary). The other appended rows are unchanged. packages.txt is +38 lines against HEAD; no tag effect.
- Fix 3 (N3-1 log): verified with a nit. The `## Completion` note is present and the old `STATUS: BLOCKED` line now reads `STATUS: DONE`, but the `## Completion` paragraph comes after the STATUS and cost lines, so `STATUS: DONE` is not the literal last line. Coherent, not blocking.
- Regeneration: verified. deck/index.jsonl differs from HEAD in 11 records (the 11 retagged cards); `meta.verified` changes only for the 3 all-man cards; the skill reference diff is down to the single `readelf -n <VMLINUX>` row (1 line out, 1 in). validate confirms index and reference are in sync. I ran `tools/export.py --help` once by mistake while checking; it regenerates the index, which stayed identical (same diffstat, validate 0 errors).
- validate: `212 cards, 20 skills: 0 errors, 2 warnings` (the two pre-existing CONFIRM WITH HUMAN heuristics; the 8 path/-ex warnings are gone); man rows in deck/cards/debug-artifacts: 26.
Re-review result: approved (fix list verified)

## Per-card verdicts (close-out, from item 1 and the re-review)
build-id-links-binary-core-and-debug-file: approved
debug-kernel-flavor-is-not-the-debuginfo-package: approved
debuginfod-urls-make-analysis-tools-contact-servers: approved
debuild-dh-strip-dbgsym-packages-and-deb-build-options: approved
kernel-debuginfo-package-contents-vmlinux-and-module-files: approved
kernel-flavor-suffix-and-debuginfo-package-names-per-family: approved
kernel-module-identity-vermagic-modinfo-and-module-symvers: approved
rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module: approved
rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: approved
symbols-must-match-the-dump: approved
userland-compiler-flags-for-debug-info-optimization-and-frame-pointers: approved

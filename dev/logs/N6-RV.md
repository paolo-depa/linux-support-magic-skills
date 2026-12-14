# N6-RV: H review of batch N6 (whole-deck retag, 7 topic lanes)

Files changed: none outside this log (dev/logs/N6-RV.md). No card, tool or generated file was edited by this review.

Scope read: `git diff` of deck/cards/ against HEAD (29 cards, 7 topics); dev/logs/man-check-n6-2026-12-14.json; /tmp/opencode/N6/flips-59.json, verified-flips.json, demote-40.json; the seven lane logs; dev/worker-brief.md section 4; tools/check-man (N6-D guard `names_path_or_script`, read from `git diff tools/`); dev/logs/N5-R.md as format precedent.

## Method

A script (scratch, removed) compared the HEAD and working text of every changed card, row by row, over the `## Commands` table (data rows, header and separator skipped; this numbering equals the `row` field of the N6-R records, n/a rows count). It checked:
1. Diff shape: 29 files, 68 lines out, 68 in, same line count per file. Every changed table line differs only in its last cell, and only as `unverified` -> `man` (59 rows). No `man` or `lab` row changed; no `lab_record` or `lab` text appears in the diff.
2. The set of 59 flipped (card, row) pairs equals flips-59.json exactly: 0 missing, 0 extra. Per topic: binary-analysis 16, support-bundles 16, system-log 9, kernel-log 6, packages 6, process-core 4, vmcore 2.
3. Each of the 59 rows is a record in the N6-R report with result `confirmed`, `missing: []`, `proposed_tag: man`, and every per-image check `confirmed` with `missing: []` (an `all` row: 3 images almalinux:10, bci-base:15.6, debian:13; a family row: its one family image). The command text in the record equals the fixture command.
4. The only non-tag-cell changes are 9 `verified:` lines, `unverified` -> `man`; the 9 cards equal the 9 in verified-flips.json, and in all 9 the number of flipped rows equals the row count of the card. In all 29 changed cards `verified:` equals the lowest tag over the final Commands rows. Other `verified:` lines did not move (the packages cards stay `unverified`, rows 1 and 6 are `unverified`).
5. All 40 demote rows of demote-40.json still read `unverified`; none is in the flipped set.
6. Plain tool-and-flags check of the 59 commands: no `-ex`/`-iex` option; no token that starts with `/`; two commands contain a `/` inside a token (see below).
`tools/validate.py` on the current tree: 24 errors, 2 warnings. All 24 errors are generated-artifact staleness (23 skill references differ from their card, `deck/index.jsonl` out of date): expected until the closing `tools/build.py` and `tools/export.py` run. The 2 warnings are the pre-existing CONFIRM WITH HUMAN heuristics; the 8 path/-ex warnings of N5 did not return.

## Judgements

### Placeholder-path rows (decision 15)

Decision 15 and brief section 4: a path row is `unverified`. N5-R applied it to rows whose subject is a *literal* path (`/lib/modules/<KVER>/build/Module.symvers`, `/usr/lib/debug/...`): the row states a layout fact that the tool's help cannot confirm. The N6-D guard `names_path_or_script` demotes a token that starts with `/` and `-ex`/`-iex`; it does not look at `<PLACEHOLDER>` tokens. My judgement on the three placeholder-operand rows:

- `ls -l <LOCKFILE>` (package-manager-lock-holder-before-any-delete row 2): approved as `man`. `<LOCKFILE>` is a user-supplied operand the card defines as unchecked ("the path differs per tool and release and is not checked here"; zypp.pid stays unverified in the card). The row asserts no path fact, only `ls -l`; the tag says exactly that and no more. This is the opposite of the N5 `ls -l /usr/lib/debug/...` rows, where the path was the claim (AUDIT line 72).
- `cp -a <DBDIR> <COPY>` rhel and sles (rpm-database-check-on-a-copy-before-rebuild rows 3, 4): approved. Same reasoning: two placeholders, no literal path; `-a` confirmed on almalinux:10 and bci-base:15.6.
- Same logic covers the other 5 placeholder-operand rows I looked at for the same worry: `rpmdb --verifydb --dbpath <COPY>` (row 5, rhel only; the sles row 6 stays `unverified` because the flag is missing in the cached sles help), `sh <CHKTAINT>` (kernel-taint-flags-decode row 3), `cp <FILE> <COPY>`, `getent -s <SERVICE> passwd <NAME>`, `zcat <FILE>.gz`. Advisory (not blocking): `sh <CHKTAINT>` is `man` for `sh` only; the card itself says the script name and path are unverified, so the tag says nothing about `kernel-chktaint`.

### Rows with a slash inside a token

- `awk '/<PATTERN>/ { print NR ": " $0 }' <TEXT_LOG>` (log-text-file-filtering-grep-awk row 4): approved. The slashes are awk regex delimiters, not a path. Advisory: the row carries an awk program text; the tag covers `awk` only.
- `grep -n "X86_PF_" <KERNEL_SRC>/arch/x86/include/asm/trap_pf.h` (x86-page-fault-error-code-decode row 1): **rejected**. The operand is a literal repository path below a placeholder; the row's content is the claim that the bit names live in `arch/x86/include/asm/trap_pf.h`, which grep's help cannot confirm (same class as the N5-R Module.symvers rows: the path is the fact). The N6-D guard missed it because the token starts with `<`, not `/`. Fix: set the cell back to `unverified` and `verified:` back to `unverified` (this card has one Commands row, so both lines return to the HEAD text; a plain `git checkout HEAD -- deck/cards/kernel-log/x86-page-fault-error-code-decode.md` does it). The verified-flips fixture then holds 8 cards, not 9, and the flipped-row total is 58. Follow-up for tools: `names_path_or_script` should also demote a token that holds `/` outside `<...>` (then this row demotes itself); the awk row would need an explicit decision, since its `/` sits inside quotes.

## Lane verdicts

| Lane | Flips | Verdict | Note |
| - | - | - | - |
| N6-W1-ba | 16 | approved | 16 rows, 7 cards, 3 verified flips |
| N6-W1-sb | 16 | approved | 16 rows, no verified flip |
| N6-W1-sl | 9 | approved | 9 rows, no verified flip; awk row advisory |
| N6-W1-kl | 6 | fixed | 6 rows; x86-page-fault row 1 is a literal path row: re-tag it and its verified: line |
| N6-W1-pk | 6 | approved | 6 rows, placeholder-path flips judged against decision 15: approved |
| N6-W1-pc | 4 | approved | 4 rows, 2 verified flips |
| N6-W1-vm | 2 | approved | 2 rows, 1 verified flip |

Lane logs: all seven start with an H1, end with one `STATUS: DONE` and one cost line, and agree with the tree (flip counts and files match the diff). Each reports the 24 generated-artifact errors, or the card-only validator run, as expected. Lanes ba, kl, pc, vm record the `verified:` line deviation correctly (the card-spec lowest-tag rule forces it). kl's own log lists the x86-page-fault row without questioning the path; that is the one defect found.

## Per-card verdicts

## disassemble-around-the-crash-pc: approved
- Lane ba; topic binary-analysis; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## dwarf-sections-and-split-debug-files: approved
- Lane ba; topic binary-analysis; flipped rows 4, 5; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (2 of 5 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## elf-symbol-tables-and-stripped-binaries: approved
- Lane ba; topic binary-analysis; flipped rows 1, 2, 3, 4, 5, 6, 7; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (7 of 7 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## evidence-archive-check-size-and-checksum-before-upload: approved
- Lane sb; topic support-bundles; flipped rows 2, 3, 4, 5, 6, 7; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## glibc-malloc-abort-messages-decode: approved
- Lane pc; topic process-core; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (1 of 1 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## kernel-taint-flags-decode: approved
- Lane kl; topic kernel-log; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## log-counting-and-deduplicating-messages: approved
- Lane sl; topic system-log; flipped rows 2; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## log-dmesg-ctime-drift: approved
- Lane sl; topic system-log; flipped rows 1, 2; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## log-gaps-from-rate-limits-and-ring-wrap: approved
- Lane sl; topic system-log; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## log-rotated-and-compressed-text-logs: approved
- Lane sl; topic system-log; flipped rows 2, 3, 4; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## log-text-file-filtering-grep-awk: approved
- Lane sl; topic system-log; flipped rows 4; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## nfsv4-grace-period-stale-clientid-and-state-recovery: approved
- Lane kl; topic kernel-log; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (1 of 1 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## nvidia-xid-lines-paraphrased-per-code: approved
- Lane kl; topic kernel-log; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (1 of 1 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## package-manager-lock-holder-before-any-delete: approved
- Lane pk; topic packages; flipped rows 2; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## pie-address-to-file-offset-in-a-core: approved
- Lane ba; topic binary-analysis; flipped rows 3, 5; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## read-kernel-release-from-vmcore: approved
- Lane vm; topic vmcore; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## rpm-database-check-on-a-copy-before-rebuild: approved
- Lane pk; topic packages; flipped rows 3, 4, 5, 10, 11; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## segfault-ip-to-library-offset: approved
- Lane kl; topic kernel-log; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## shared-library-needs-without-running-the-binary: approved
- Lane ba; topic binary-analysis; flipped rows 2, 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (2 of 3 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## slow-user-lookup-nss-order-getent-and-pam-leg: approved
- Lane sl; topic system-log; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## sosreport-collect-low-impact-archive: approved
- Lane sb; topic support-bundles; flipped rows 2, 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## strace-output-line-formats: approved
- Lane pc; topic process-core; flipped rows 1, 2, 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (3 of 3 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## stripped-binary-crash-without-symbols: approved
- Lane ba; topic binary-analysis; flipped rows 3; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## support-state-facts-to-record-before-escalation: approved
- Lane sb; topic support-bundles; flipped rows 2, 5, 6, 10, 11, 13, 14; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## supportconfig-collect-low-impact-archive: approved
- Lane sb; topic support-bundles; flipped rows 2; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## sysrq-dump-blocked-tasks-and-cpu-backtraces: approved
- Lane kl; topic kernel-log; flipped rows 5; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## vmcoreinfo-note-contents: approved
- Lane vm; topic vmcore; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (1 of 2 rows flipped, now lowest tag man).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## x86-64-registers-and-calling-convention: approved
- Lane ba; topic binary-analysis; flipped rows 2; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`.
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## x86-page-fault-error-code-decode: fixed
- Lane kl; topic kernel-log; flipped rows 1; each a confirmed N6-R record, `missing: []`, plain command, no `-ex`/`-iex`. Card-level `verified:` unverified -> man (1 of 1 rows flipped, now lowest tag man). **Revert with the row.** Row 1 names the literal path `<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h`; the path is the claim, so it must stay `unverified` (decision 15, brief section 4; N5-R Module.symvers precedent). The guard missed it (token starts with `<`).
- Checked: tag cell only changed, no man/lab row touched, no other text changed. Not checked: the tool-flag meaning beyond the report (the report is the evidence). Claims table: none (retag, no new card text).

## Fix list

1. deck/cards/kernel-log/x86-page-fault-error-code-decode.md: row 1 `unverified`, `verified: unverified` (revert both lines to HEAD). Then run `tools/build.py`, `tools/export.py`, `tools/validate.py`; expected 0 errors, 2 warnings. This also clears the 23 skill-reference errors and the index error caused by all lanes.
2. Follow-up (not for this batch): `tools/check-man` `names_path_or_script` misses `<PLACEHOLDER>/literal/path` operands; extend it, with a test, before the next whole-deck `--apply`.

Audit table: no claim changed in card text (tag cells only), so no AUDIT.md row; the reject restores HEAD for the one card.

## Re-review (after N6-FX)
- Fix 1 (revert): verified. `git diff HEAD` for deck/cards/kernel-log/x86-page-fault-error-code-decode.md is empty (the card is byte-identical to HEAD); row 1 reads `unverified` and `verified: unverified`. The per-card verdict for that card is now `fixed` (it was `rejected` in the first pass; the fix is the revert, applied by N6-FX, not by me).
- Whole-deck diff vs HEAD: 28 files, 66 lines out and 66 in. Exactly 58 tag cells `unverified` -> `man` (binary-analysis 16, support-bundles 16, system-log 9, kernel-log 5, packages 6, process-core 4, vmcore 2) and 8 `verified:` lines `unverified` -> `man` (binary-analysis 3, kernel-log 2, process-core 2, vmcore 1). Nothing else changed: no `man` -> `unverified` line, no `lab` text. The 8 cards equal verified-flips.json minus x86-page-fault. The 40 demote rows still read `unverified` (re-checked row by row).
- Fix 3 (kl closing note): coherent. It sits above the lane's `STATUS: DONE` and cost lines, names the reject and its reason (literal path below a placeholder, decision 15), says the card was restored with `git checkout HEAD -- <card>`, and corrects the lane figures (verified lines 3 -> 2; flips 6 -> 5; whole-deck totals 58 and 8) consistently with my numbers. It answers the open question left in the lane's earlier note (demote, not keep).
- validate: `tools/validate.py` on the tree: 23 errors, 2 warnings (was 24 errors). The errors are generated-artifact staleness only (skill references and `deck/index.jsonl`; the x86 reference no longer differs); `tools/build.py`, `tools/export.py` at close-out clear them. The 2 warnings are the pre-existing CONFIRM WITH HUMAN heuristics.
- Still open (not for this batch): the `names_path_or_script` follow-up in tools/check-man (`<PLACEHOLDER>/literal/path` operands).
Re-review result: approved (fix verified)

Result: lane N6-W1-kl fixed (x86-page-fault row reverted by N6-FX); the other six lanes approved. 58 of 59 flips and 8 of 9 verified-line flips stand.
STATUS: DONE
cost: in=120000 out=9000 (estimate)

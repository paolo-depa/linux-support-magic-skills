# N3-LS lab sheet for the human

Files changed: `dev/lab-sheet.md` (new). This log.

## Selection rule (revised in the follow-up)
- Candidates: cards under `deck/cards/vmcore`, `deck/cards/kernel-log` and `deck/cards/process-core` with `risk: read-only` in the front matter.
- Process-core quota: at least 3 cards from `deck/cards/process-core`. They are the first 3 cards in id order (byte order, `LC_ALL=C sort`) that are `risk: read-only`, have no `CONFIRM WITH HUMAN` line and give a command for every family or for `all`. The quota exists because no process-core card is listed in any skill, so the skills count alone never picks one.
- Other cards: score = the number of git-tracked `skills/*/references.txt` files that list the card id on a line of its own (`grep -lx`). Order by score descending, ties by card id ascending. Lowest-ranked cards are removed to make room, keeping at least 3 vmcore and 3 kernel-log cards, so the total stays at 12 to 15 cards.
- Size: the sheet is at most about 150 lines. When the rows do not fit, the card that adds the most rows is dropped first.
- `skills/log-triage/` is untracked work of another lane and was not counted. Counting it would change no pick: the ids it would raise (kernel-bug-at-line-and-report-fields, kernel-taint-flags-decode, oops-address-to-source-line, segfault-line-fields-and-visibility, x86-page-fault-error-code-decode) would reach score 1 and sort after the last pick with score 1.
- Two intrusive cards with score 2 are not candidates: hung-task-knobs-and-live-d-state-evidence (1 `CONFIRM WITH HUMAN` line) and nfs-client-evidence-nfsstat-ss-and-rpcdebug (2 lines).

## Process-core cards skipped in id order
- asan-report-decode: `risk: intrusive`, has a `CONFIRM WITH HUMAN` line.
- coredumpctl-find-and-extract-a-core: `risk: intrusive`, has a `CONFIRM WITH HUMAN` line. In byte order it comes after core-file-not-written-checklist.

## Chosen cards (13: 4 vmcore, 6 kernel-log, 3 process-core)
1. nfs-hang-d-state-and-killable-waits (kernel-log, score 3, 3 rows)
2. hung-task-blocked-report-lines-decode (kernel-log, 2, 1 row)
3. iommu-fault-lines-intel-dmar-and-amd-vi (kernel-log, 2, 3 rows)
4. kdump-capture-chain (vmcore, 2, 3 rows per family)
5. kdump-failure-modes (vmcore, 2, 3 rows per family)
6. nvme-timeout-and-reset-lines (kernel-log, 2, 2 rows)
7. pcie-aer-error-report-lines (kernel-log, 2, 2 rows)
8. block-io-error-line-fields (kernel-log, 1, 2 rows)
9. crash-blocked-task-forensics (vmcore, 1, 5 rows)
10. crash-bootstrap-and-symbol-check (vmcore, 1, 4 rows)
11. core-dump-gates-rlimit-and-core-pattern (process-core quota, 4 rows)
12. core-file-not-written-checklist (process-core quota, 4 rows)
13. gdb-core-missing-libraries-and-sysroot (process-core quota, 4 rows)

## Cards dropped
- crash-files-and-network (vmcore, score 1): it was the lowest-ranked pick of the first version and adds the most rows (10 per family). Removed to make room for the process-core quota.
- crash-disassemble-and-symbols (vmcore, score 1): with crash-files-and-network gone, the sheet still had 46 rows per family, about 156 lines. This card was the lowest-ranked remaining pick and also added the most rows (6), so it was dropped. Result: 40 rows per family, 138 lines.
- No card was dropped for missing family coverage. Every chosen card has `families: [all]`, `releases: [all]` and no `CONFIRM WITH HUMAN` line.

## Rows placed per family
- `all` rows go in all three tables.
- kdump-capture-chain: `grep -v "^#" /etc/kdump.conf` is in rhel only, `grep KDUMP_SAVEDIR /etc/sysconfig/kdump` in sles only, `grep KDUMP_COREDIR /etc/default/kdump-tools` in debian only.
- kdump-failure-modes: `kdumpctl status` is in rhel only, `systemctl status kdump` in sles only, `kdump-config show` in debian only.
- The chosen cards have no `n/a:` cells. No row is tagged `lab`. Rows tagged `man`: `crash <VMLINUX> <VMCORE>`, `df -h <CORE_DIR>` and `df -i <CORE_DIR>`; all other rows are `unverified`.
- Left-out rows: none from the chosen cards, apart from the family-specific rows kept out of the other families' tables.
- The release column says `all`, copied from each card's `releases` field. The result and notes columns are empty.

## Checks (re-run after the follow-up)
- Byte-for-byte check: a shell loop took each sheet row and ran `grep -F "| <command> |"` on the named card. Result: 0 differences.
- Column check: every table line has 6 cells. Result: 0 bad lines. No command contains a pipe.
- Row counts: rhel 40, sles 40, debian 40. `wc -l dev/lab-sheet.md` = 138.
- `python3 tools/validate.py`: 211 cards, 20 skills: 0 errors, 185 warnings (all from earlier work).
- `git status --short`: this lane added only `dev/lab-sheet.md` and `dev/logs/N3-LS.md`. Other changes in the tree belong to other lanes and are not mine: `dev/e4a-fact-survey.md` (modified), `deck/cards/debug-artifacts/kernel-lockdep-and-kmemleak-report-strings-and-table-limits.md`, `dev/logs/N3-S.md`, `N3-SR.md`, `N3-SW.md`, `N3-V.md`, `N3-W2.md`, `N3-X2.md`, `skills/log-triage/`.
- Temporary files: none created.

Result: lab sheet with 13 cards (4 vmcore, 6 kernel-log, 3 process-core), 40 read-only rows for each of rhel, sles and debian, copied byte for byte from the cards; validator reports 0 errors.
STATUS: DONE
cost: in=45000 out=8000 (estimate)

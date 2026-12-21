# FU-Z: FU batch close (T068 fixes)

Files changed: 8 cards (7 fixed, the ipmi card split into in-band plus the new ipmi-sel card), 7 performance cards of the artifacts batch, deck/eval/questions.jsonl (3 questions added, 2 repointed), deck/index.jsonl, 15 skill reference copies plus skills/hardware-memory-evidence/SKILL.md and references.txt, dev/AUDIT.md, lane logs FU-1 to FU-6 and FU-8.

## Batch

- FU-1: sysrq card fixed; the ipmi card deferred to a split (FU-8, human decision).
- FU-2: nfs-mountstats and sosreport cards fixed; the sosreport sles row deleted (it was n/a: not checked).
- FU-3: nvme, debuginfo and sar cards fixed; the artifacts batch set artifacts: [live] on 8 performance cards.
- FU-8: the ipmi card split into the in-band card (id kept) and the new card ipmi-sel-read-triage-clock-and-clear; 3 eval questions added; skill references updated, skeleton regenerated.
- FU-4: pass-2 review of the 8 cards; verdicts 5 approved, 3 fixed (2 of them with open items); eval lines 335-336 repointed; SKILL.md trimmed to 994 tokens.
- FU-6: review of the artifacts batch; 7 cards approved.
- FU-5: regeneration and verification; validate 213 cards 0 errors 2 known warnings; eval 402 questions, recall@1 0.85, recall@3 0.95.

## Open items

- SEL card: the TIME format of sel time set stays unchecked; a human may prefer risk disruptive over intrusive (sel clear destroys evidence irreversibly).
- sar-read-a-saved-sysstat-data-file: live is the nearest artifacts enum value, a known compromise (it reads a saved binary file).
- nvme: the first release with log smart is unchecked (no nvme-cli here); debuginfo: the zypper install name-version form is unverified here.

## Verdict format

The verdict gate in `tools/taskcommit` matches `<card-id>: approved` or `<card-id>: fixed` exactly. The FU-4 headings carried path prefixes and a `(new)` suffix, so they were normalized (heading text only, no verdict changed). Before -> after:

- `### kernel-log/sysrq-letters-that-crash-sync-remount-or-reboot: approved` -> `### sysrq-letters-that-crash-sync-remount-or-reboot: approved`
- `### performance/nfs-mountstats-rtt-versus-execution-time-per-operation: approved` -> `### nfs-mountstats-rtt-versus-execution-time-per-operation: approved`
- `### support-bundles/sosreport-collect-low-impact-archive: approved` -> `### sosreport-collect-low-impact-archive: approved`
- `### hardware/nvme-smart-log-critical-warning-bit-and-field-texts: fixed` -> `### nvme-smart-log-critical-warning-bit-and-field-texts: fixed`
- `### debug-artifacts/debuginfo-package-per-family: fixed` -> `### debuginfo-package-per-family: fixed`
- `### performance/sar-block-device-paging-and-network-reports: fixed` -> `### sar-block-device-paging-and-network-reports: fixed`
- `### hardware/ipmi-bmc-in-band-access-and-sel-read-first-pass: approved` -> `### ipmi-bmc-in-band-access-and-sel-read-first-pass: approved`
- `### hardware/ipmi-sel-read-triage-clock-and-clear (new): approved` -> `### ipmi-sel-read-triage-clock-and-clear: approved`

FU-6 needed no change: its bullets already read `<card-id>: approved` (the sar-read-a-saved-sysstat-data-file bullet keeps its parenthesised note after the word). No `with open` wording is in any verdict heading.

STATUS: DONE
cost: in=90000 out=12000 (estimate)
- Push (T080) done 2026-12-21 at the human's request: 9300984..65c98de  main -> main

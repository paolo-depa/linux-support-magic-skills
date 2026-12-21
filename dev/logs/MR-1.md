# MR-1: skill-map residue refresh + gotcha line return

## Part 1: skill-map.md

Source of the residue: `dev/logs/SK-2.md` (Observations). Checked against `skills/<name>/references.txt` (every id has a card in `deck/cards/*/`) and against the T-task log that named each missing card. Review evidence: `dev/logs/T076-e10.md` (stuck-process-debugging `fixed`), `dev/logs/T076-e11.md` (systemd-investigation, access-control-forensics, time-dns-tls, vendor-escalation-package, all `fixed`). Task logs T106, T120, T121, T123, T124, T125, T126, T128, T129 and T111 all end `STATUS: DONE`.

### 1. stuck-process-debugging (T111)
- references.txt (9 ids): stuck-process-first-split-by-state-letter-and-syscall, hung-task-knobs-and-live-d-state-evidence, hung-task-blocked-report-lines-decode, d-state-storage-wait-causes-and-first-evidence, lsof-and-fuser-find-holders-of-a-file-or-mount, strace-attach-to-a-live-process-limits-and-cost, strace-last-syscalls-before-a-crash, strace-output-line-formats, nfs-hang-d-state-and-killable-waits.
- Before: `- Cards still missing (task): T106 stack, wchan, strace -p, lsof, fuser, NFS and storage wait causes`
- After: `- Cards still missing (task): none; T106 cards dealt (9 cards; the state split, D-state storage waits, lsof and fuser, strace attach).`
- Before: `- Verdict: **partly**. T111 waits for T106. 3 of the 5 existing cards are shared with ` `kernel-hang-analysis` and `nfs-analysis`.`
- After: `- Verdict: **built and reviewed** (T111, T076-e10). 3 of the 9 cards are shared with `kernel-hang-analysis`.`
- The "Hand now" line (9 cards, 5675 tokens) is unchanged; it matches the index sum recorded by SK-2.

### 2. systemd-investigation (T125)
- references.txt (12 ids): log-emergency-and-rescue-entry, log-initramfs-and-early-boot, systemd-boot-targets-and-required-versus-wanted-units, fstab-nofail-and-device-timeout-against-emergency-mode, systemd-analyze-blame-critical-chain-time-and-verify, failed-unit-triage-is-system-running-and-systemctl-failed, log-unit-result-strings, log-start-limit-and-watchdog, log-journalctl-previous-boot-and-saved-journal, log-journal-persistence-check, journald-corrupt-journal-files-verify-and-read, journald-rate-limit-and-size-limit-settings.
- Before: `- Cards still missing (task): T120 boot chain, emergency mode and fstab, unit failures, analyze`
- After: `- Cards still missing (task): none; T120 cards dealt (boot chain, emergency mode and fstab, unit failures, analyze).`
- Before: `- Verdict: **partly**. T125 waits for T120 (also T052 T159, done).`
- After: `- Verdict: **built and reviewed** (T125, T076-e11). Needs T120 T052 T159 are done.`

### 3. access-control-forensics (T126)
- references.txt (8 ids): log-audit-record-fields, selinux-avc-search-and-dontaudit-visibility, apparmor-denied-and-allowed-lines-and-complain-mode, kauditd-backlog-full-stall-and-failure-mode, log-auth-lines-are-data, log-pam-sudo-and-faillock-lines, log-sshd-connection-and-auth-lines, slow-user-lookup-nss-order-getent-and-pam-leg.
- Before: `- Cards still missing (task): T121 SELinux AVC and dontaudit, AppArmor, kauditd backlog, SSSD and PAM latency`
- After: `- Cards still missing (task): none for SELinux AVC, AppArmor and kauditd (T121 cards dealt); SSSD database and cache content postponed by the gate (T121 C10, not checked). The lookup card covers NSS, getent and PAM only.`
  - Kept as a real gap: T121 `dev/logs/T121.md` says "SSSD content is postponed per the gate decision" and C10 (SSSD database, cache, timeouts) is `not checked` (no sssd binary, no `/etc/sssd`).
- Before: `- Verdict: **partly**. T126 waits for T121. The 4 cards are log-line decodes (audit, auth, PAM, sshd).`
- After: `- Verdict: **built and reviewed** (T126, T076-e11). T121 is done. The 8 cards are audit, auth, PAM and sshd decodes plus SELinux, AppArmor, kauditd and the NSS lookup.`

### 4. time-dns-tls (T128)
- references.txt (6 ids): log-clock-jumps-and-time-source, log-dmesg-ctime-drift, chrony-sources-symbols-makestep-and-rtc-before-stepping, dns-lookup-path-nsswitch-hosts-getent-versus-dig, glibc-dns-timeouts-resolv-conf-options-and-res-options, crypto-policy-show-check-and-openssl-handshake-probe.
- Before: `- Cards still missing (task): T123 chrony drift, glibc DNS, resolved, crypto policies`
- After: `- Cards still missing (task): none for chrony, glibc DNS and crypto policies (T123 cards dealt); systemd-resolved stub postponed: no local page or binary, not checked (T123 C3.11).`
  - Kept as a real gap: `dev/logs/T123.md` leaves systemd-resolved `not checked` (no page, no binary). No card names resolved.
- Before: `- Verdict: **partly**. T128 waits for T123. 2 time cards exist; none for DNS or TLS.`
- After: `- Verdict: **built and reviewed** (T128, T076-e11). T123 is done.`

### 5. vendor-escalation-package (T129)
- references.txt (4 ids): support-state-facts-to-record-before-escalation, sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive, evidence-archive-check-size-and-checksum-before-upload.
- Before: `- Cards still missing (task): T124 support state, evidence bundle, what each vendor needs (tier H)`
- After: `- Cards still missing (task): none for the two T124 cards (support state, evidence check); the case-summary card is postponed by the 2026-12-02 gate (T124).`
  - `dev/logs/T124.md`: "Cut by the gate of 2026-12-02: 2 cards, case-summary card postponed. No vendor term is stated as fact."
- Before: `- Verdict: **partly**. T129 waits for T124; T124 itself has its Needs done (T010 T025). G5: `kernel-taint-flags-decode` was dropped as a weak fit.`
- After: `- Verdict: **built and reviewed** (T129, T076-e11). T124 is done (Needs T010 T025 done). G5: `kernel-taint-flags-decode` was dropped as a weak fit.`

### Verdict count line
- Before: `Verdict count: can start now 7, partly 5, built and reviewed 7, not assessed 5, blocked 0 (total 24).`
- After: `Verdict count: can start now 7, partly 0, built and reviewed 12, not assessed 5, blocked 0 (total 24).` plus a short note that the five moved. Tallied from the entry verdict lines: can start now 7 (kernel-crash-analysis, kernel-hang-analysis, support-archive-reading, network-drop-analysis, storage-latency-analysis, nfs-analysis, ha-cluster-analysis); built and reviewed 12 (seven before plus the five); not assessed 5.

### Header (section 1 intro)
- Before: `The map covers the 105 cards in `deck/index.jsonl` (7 topic folders: vmcore 15, kernel-log 34, system-log 26, process-core 13, binary-analysis 10, debug-artifacts 5, support-bundles 2).`
- After: `The map covers the 213 cards in `deck/index.jsonl` (13 topic folders as of MR-1, 2026-12-21: kernel-log 37, performance 30, system-log 34, hardware 18, debug-artifacts 18, live-system 16, vmcore 15, process-core 14, binary-analysis 10, ha-cluster 7, packages 5, support-bundles 5, time-dns-tls 4).`
- Recount: `deck/cards/*/` folders and `*.md` files: binary-analysis 10, debug-artifacts 18, ha-cluster 7, hardware 18, kernel-log 37, live-system 16, packages 5, performance 30, process-core 14, support-bundles 5, system-log 34, time-dns-tls 4, vmcore 15; sum 213 = `deck/index.jsonl` record count (`tools/export.py`: 213 records). The header's dated status line (2026-12-02) is left as it was.
- Other stale text in the map (the "deck is incomplete: epics E4, E6 and E8 to E13" sentence, the section 4 and 5 tables) was not in scope and is left.

## Part 2: gotcha

- Applied. Line restored exactly as in the D1 diff (`git show 2e5b652`, the line removed by D1): `- Frames without libraries: gdb-core-missing-libraries-and-sysroot`, placed after `- No core file: core-file-not-written-checklist` (its original position in Gotchas).
- Body arithmetic (validator measure, `lib.split_front_matter` + `lib.tokens`):
  - before D1: 994 (per D-1); after D1: 988 (SK-2 measure).
  - with the restored line and without trims: 1007 (over 1000).
  - trims, wording only, no safety line touched:
    - intro "to crashing frame and symbols" -> "to core or segfault line" (intro now reads "Read-only path from core or segfault line to crashing frame and symbols."), i.e. "a core" -> "core".
    - step 4: "before gdb" dropped (the heading already says gdb; "First ... Then ..." keeps the order); "Done when crashing thread and frame are named." -> "Done when crashing thread and frame named."
    - step 5: "Done when each report line is decoded or absent." -> "Done when each line is decoded or absent."
    - step 7: "name cause only from the frame and cards" -> "name cause only from frame and cards"
    - step 2: "Done when core path or missing cause is named." -> "Done when core path or missing cause named."
    - step 3: "Done when signal and fault address are noted or unknown." -> "Done when signal and fault address noted or unknown."
  - after trims: 996 (under 1000, 4 to spare).
- Not touched: every CONFIRM line, the `unverified` lines (step 7 and Rules), every card id, the Rules block (generated standard text), the Gotchas for PIE and build-id.
- The gotcha card `gdb-core-missing-libraries-and-sysroot` is also still dealt in step 4 and in Cards dealt (unchanged).
- Regeneration: `tools/skeleton --check` reports `23 skills, up to date` before and after the edit (the generated parts, Cards dealt and Rules, did not change). `tools/build.py`: `24 skills, 245 references: 0 written, 0 removed`. `tools/export.py`: `wrote 213 records to deck/index.jsonl`; no diff in `deck/index.jsonl` or `dist/`. The reference copy `references/gdb-core-missing-libraries-and-sysroot.md` is unchanged (no card or reference diff).

## Checks

- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `python3 -B tools/skeleton --check 2>&1`: `23 skills, up to date`.
- `python3 -B tools/room skills/user-core-analysis/SKILL.md`: whole file 1120 (the whole-file figure, front matter included; was 1111 after D1). Body by the validator measure: 996 (under 1000).
- Scope: `git status --short` shows only `dev/skill-map.md` and `skills/user-core-analysis/SKILL.md` from this lane. `tools/check-kmsg`, `tools/levelc`, `tools/test_kmsg.py`, `tools/test_levelc.py` and the new logs LB-1 and P-1 belong to other lanes and were not touched.
- Cleanup: one `tools/__pycache__/` (only `_lib.cpython-313.pyc`) was created by an inline import of `_lib` without `-B` during the measurement; removed. No scratch files were left in `/tmp/opencode` (the backup and head copies were removed).

Tool-written files: `skills/user-core-analysis/SKILL.md` was edited by hand (gotcha and wording); no tool rewrote it. No generated reference changed.

STATUS: DONE
cost: in=110000 out=12000 (estimate)

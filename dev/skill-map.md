# Skill map (interim)

Date: 2026-12-02. Status: `interim, approved as working map 2026-12-02 (G5)`. Author: T078-i (tier H).

**This does not close T078.** T078 needs all card tasks and the human's approval of the final map. The deck is incomplete: epics E4, E6 and E8 to E13 have no cards yet (E6 is verification and E8 is close-out; E4 and E10 to E13 await their card tasks). The map covers the 105 cards in `deck/index.jsonl` (7 topic folders: vmcore 15, kernel-log 34, system-log 26, process-core 13, binary-analysis 10, debug-artifacts 5, support-bundles 2). It was a proposal: no skill, card, tool or ADR was changed by T078-i. Adding or merging skills changes the skill set, which needs a human decision (AGENTS.md, Authority).

## 0. G5 decisions (2026-12-02)

Note 2026-12-03: updated for entries 18 to 21 only; entries 8 to 17, the section-2 counts and the verdict totals still describe the deck of 2026-12-02 and are stale (E10 and E11 skills have been built since).

1. This interim map is the working map; skill tasks may run before T078 closes. T078 itself stays open. Start now: T094 and T097 only.
2. T091 `user-core-analysis` splits in two; the split and the names are the map's proposal (section 4, finding 1, option 2): `user-core-analysis` (20 cards, 12766 tokens) and `binary-reverse-engineering` (13 cards, 8284 tokens). T091 runs the split.
3. T168 `log-triage` deals the 17 generic cards plus routing to other skills (section 4, finding 6), not the 60+ cards of ADR 0007 read literally.
4. `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again when T106 lands.
5. T096 `hardware-memory-evidence` keeps its INDEX dependency on T142 and waits.
6. No task for the archive-layout cards now (blocked for lack of a source).
7. The five weak-fit assignments are dropped (section 2). `x86-user-trap-lines-ip-sp-error` and `log-auth-lines-are-data` keep both skills, because dropping would leave them in no skill; see `dev/logs/G5-R.md`.
8. T093 `kernel-oops-triage` is held until the separate read-only T156 check reports.

Terms: a skill **deals** cards; the cards it deals are its **hand**. Token counts are the `tokens` field of the index (sum of whole cards). The hand-size ceiling used below is 16 cards, the size of the one hand proven so far (`kernel-crash-analysis`, 16 cards, SKILL.md 931 tokens, `dev/logs/T090.md`). The repo holds no stated limit for a hand: any other limit is `not checked`.

Readiness verdicts: `can start now` = every task in the skill task's Needs is done (G5 and T078 aside); `partly` = Needs not all done, but cards from other epics already cover part of the scope; `blocked` = its own epic's cards are missing and no existing card covers the purpose.

## 1. Per skill (23 skills of `dev/skill-set.md`)

### 1. `kernel-crash-analysis` (T090 (done))
- Trigger: A host panicked, a dump exists, or crash cannot read a dump.
- Hand now: 17 cards, 9911 tokens. vmcore: kdump-capture-chain, kdump-failure-modes, makedumpfile-dump-levels, vmcoreinfo-note-contents, read-kernel-release-from-vmcore, crash-bootstrap-and-symbol-check, crash-triage-first-commands, crash-blocked-task-forensics, crash-inspect-memory-and-structs, crash-files-and-network, crash-disassemble-and-symbols, drgn-list-uninterruptible-tasks-in-vmcore, drgn-walk-lists-rbtrees-and-vmas, task-struct-state-field-rename, vmcore-read-kernel-log; debug-artifacts: symbols-must-match-the-dump, debuginfo-package-per-family
- Cards still missing (task): none; T090 done (16 cards)
- Verdict: **can start now**. Update only, no open task row: add `vmcore-read-kernel-log` (T162) and add `#!` manifest headers for `tools/skeleton`.

### 2. `kernel-hang-analysis` (T094)
- Trigger: A host is frozen or slow, or logs show blocked for more than, soft lockup, hard LOCKUP or rcu stall.
- Hand now: 10 cards, 6318 tokens. vmcore: kdump-capture-chain, kdump-failure-modes; kernel-log: hung-task-blocked-report-lines-decode, hung-task-knobs-and-live-d-state-evidence, soft-and-hard-lockup-report-lines-decode, rcu-stall-report-lines-decode, sysrq-dump-blocked-tasks-and-cpu-backtraces, sysrq-letters-that-crash-sync-remount-or-reboot, nfs-hang-d-state-and-killable-waits, nfs-client-evidence-nfsstat-ss-and-rpcdebug
- Cards still missing (task): T121 (kauditd backlog cards). No card names the kdump enable step or the panic sysctl step of the old runbooks (not checked whether folded into a card).
- Verdict: **can start now**, G5: starts first. T094; Needs T006 T050 T054 are done. This is the conversion of the runbook copies to cards.

### 3. `kernel-oops-triage` (T093)
- Trigger: An oops, BUG, general protection fault, page fault or taint line is in a log or dump and must be decoded.
- Hand now: 10 cards, 6228 tokens. vmcore: vmcore-read-kernel-log; kernel-log: kernel-bug-at-line-and-report-fields, kernel-taint-flags-decode, oops-address-to-source-line, oops-saved-log-decode-script, x86-general-protection-fault-line-fields, x86-page-fault-error-code-decode, x86-page-fault-oops-extra-lines, x86-user-trap-lines-ip-sp-error; debug-artifacts: symbols-must-match-the-dump
- Cards still missing (task): none
- Verdict: **can start now, held at G5**. T093; Needs T025 done. G5 point 8: held until the separate read-only T156 check reports. `dev/logs/T156.md` still ends `NEEDS_INPUT` while `T156b` is `DONE` and the GP fault and `kernel BUG at` cards are in the deck: confirm T156 is closed (not checked).

### 4. `user-core-analysis` (T091)
- Trigger: A user-space process crashed and a core file, a segfault line or a sanitizer or abort message exists.
- Hand now: 29 cards, 18488 tokens. kernel-log: segfault-line-fields-and-visibility, segfault-ip-to-library-offset, x86-user-trap-lines-ip-sp-error; process-core: core-dump-gates-rlimit-and-core-pattern, core-file-not-written-checklist, coredumpctl-find-and-extract-a-core, gdb-open-a-core-and-read-the-crash-frame, gdb-core-threads-and-frames, gdb-core-missing-libraries-and-sysroot, siginfo-si-code-names-and-values, x86-fault-to-signal-and-si-code, glibc-malloc-abort-messages-decode, asan-report-decode, valgrind-memcheck-report-decode, strace-last-syscalls-before-a-crash, strace-output-line-formats; binary-analysis: stripped-binary-crash-without-symbols, pie-address-to-file-offset-in-a-core, disassemble-around-the-crash-pc, dwarf-sections-and-split-debug-files, elf-headers-and-notes-with-readelf, elf-symbol-tables-and-stripped-binaries, faulting-instruction-to-fault-address, shared-library-needs-without-running-the-binary, x86-64-registers-and-calling-convention, x86-64-syscall-registers-at-a-crash; debug-artifacts: build-id-links-binary-core-and-debug-file, debuginfod-lookup-by-build-id, debuginfod-urls-make-analysis-tools-contact-servers
- Cards still missing (task): none; E3 cards T030-T037 are done
- Verdict: **can start now**. T091; G5 approved the split (point 2), names and sizes from finding 1 option 2: `user-core-analysis` = 20 cards, 12766 tokens (core generation, gdb, signals, segfault lines, runtime reports, stripped and PIE, build-id, debuginfod lookup) and a new skill `binary-reverse-engineering` = 13 cards, 8284 tokens (all 10 binary-analysis cards, build-id, both debuginfod cards). The 29-card hand above stands until T091 runs the split.

### 5. `debug-artifact-building` (T092)
- Trigger: Symbols, debuginfo or a build environment must be produced or matched so a dump or core can be read.
- Hand now: 6 cards, 3780 tokens. binary-analysis: dwarf-sections-and-split-debug-files, elf-symbol-tables-and-stripped-binaries; debug-artifacts: build-id-links-binary-core-and-debug-file, debuginfod-lookup-by-build-id, debuginfod-urls-make-analysis-tools-contact-servers, symbols-must-match-the-dump
- Cards still missing (task): T040 kernel debug config, T041 distro debug flavors, T042 userland debuginfo builds, T043 module symbols and build environment, T044 perf.data and trace-cmd
- Verdict: **blocked**. T092 waits for T040-T044. The 6 dealt cards are the read side (matching, build-id, debuginfod, DWARF, strip); no card on building exists. G5: `debuginfo-package-per-family` was dropped as a weak fit and stays only in `kernel-crash-analysis`.

### 6. `hardware-memory-evidence` (T096)
- Trigger: Logs show OOM kills, slab or kernel memory growth, MCE, EDAC, PCIe AER, DMAR or NVMe errors.
- Hand now: 8 cards, 5098 tokens. kernel-log: oom-kill-log-lines-global-versus-cgroup, oom-settings-and-cgroup-memory-counters, kernel-memory-growth-slab-pagetables-kernelstack, mce-and-apei-ghes-hardware-error-lines, edac-memory-ce-and-ue-lines-and-counters, pcie-aer-error-report-lines, iommu-fault-lines-intel-dmar-and-amd-vi, nvme-timeout-and-reset-lines
- Cards still missing (task): T142 BMC and SEL, SMART and NVMe telemetry, enclosure LEDs
- Verdict: **partly**. T096 waits for T142. 8 cards exist; start would need T096 to drop T142 from Needs. G5 point 5: the dependency stays, so T096 waits. `kernel-memory-growth-slab-pagetables-kernelstack` is now only here.

### 7. `support-archive-reading` (T097)
- Trigger: A sos or supportconfig archive, or a saved journal or log tree, arrives and must be read.
- Hand now: 9 cards, 5457 tokens. system-log: journald-corrupt-journal-files-verify-and-read, journald-rate-limit-and-size-limit-settings, log-journal-persistence-check, log-sources-journald-and-rsyslog, log-rotated-and-compressed-text-logs, log-journalctl-previous-boot-and-saved-journal, log-boot-ids-and-merging-timelines; support-bundles: sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive
- Cards still missing (task): none in Needs (T052 T053 T153 done). Gap: no card reads the archive layout; the two support-bundles cards are collect cards.
- Verdict: **can start now**, G5: starts with T094. T097. The workflow uses the journal and log cards; G5 point 6: no task for archive-layout cards now (blocked for lack of a source), so the skill starts as a journal and log workflow.

### 8. `performance-measurement` (T107)
- Trigger: Slowness without an error line: CPU, memory, I/O or run-queue pressure to measure.
- Hand now: 0 cards, 0 tokens. none
- Cards still missing (task): T101 method, vmstat, iostat, mpstat, pidstat, PSI, NUMA, perf c2c; T102 sysstat archives (T100 human fact sheets first)
- Verdict: **blocked**. T107 waits for T101 T102. G5: the only weak fit (`kernel-memory-growth-slab-pagetables-kernelstack`) was dropped, so the hand is empty.

### 9. `bpftrace-bcc-tracing` (T108)
- Trigger: A live kernel or process question needs bpftrace or BCC, with overhead and safety limits.
- Hand now: 0 cards, 0 tokens. none
- Cards still missing (task): T103
- Verdict: **blocked**. T108 waits for T103. No card.

### 10. `benchmarking` (T109)
- Trigger: A load or throughput number is needed (fio, iperf3, sysbench, stress-ng).
- Hand now: 0 cards, 0 tokens. none
- Cards still missing (task): T104 (T100 human fact sheets first)
- Verdict: **blocked**. T109 waits for T104. No card.

### 11. `procfs-sysfs-inspection` (T110)
- Trigger: A per-process or system value must be read from /proc or /sys.
- Hand now: 0 cards, 0 tokens. none
- Cards still missing (task): T105 (T100 human fact sheets first)
- Verdict: **blocked**. T110 waits for T105. No card.

### 12. `stuck-process-debugging` (T111)
- Trigger: A process sits in D state or is otherwise stuck on a live host.
- Hand now: 5 cards, 3161 tokens. kernel-log: hung-task-knobs-and-live-d-state-evidence, nfs-hang-d-state-and-killable-waits, hung-task-blocked-report-lines-decode; process-core: strace-last-syscalls-before-a-crash, strace-output-line-formats
- Cards still missing (task): T106 stack, wchan, strace -p, lsof, fuser, NFS and storage wait causes
- Verdict: **partly**. T111 waits for T106. 5 existing cards are shared with `kernel-hang-analysis`, `nfs-analysis` and `user-core-analysis`.

### 13. `systemd-investigation` (T125)
- Trigger: A boot is slow or fails, a unit fails or loops, or the system drops to emergency mode.
- Hand now: 8 cards, 4856 tokens. system-log: log-unit-result-strings, log-start-limit-and-watchdog, log-emergency-and-rescue-entry, log-initramfs-and-early-boot, journald-corrupt-journal-files-verify-and-read, journald-rate-limit-and-size-limit-settings, log-journal-persistence-check, log-journalctl-previous-boot-and-saved-journal
- Cards still missing (task): T120 boot chain, emergency mode and fstab, unit failures, analyze
- Verdict: **partly**. T125 waits for T120 (also T052 T159, done).

### 14. `access-control-forensics` (T126)
- Trigger: Denials or login trouble: SELinux, AppArmor, audit, SSSD, PAM.
- Hand now: 4 cards, 2456 tokens. system-log: log-audit-record-fields, log-auth-lines-are-data, log-pam-sudo-and-faillock-lines, log-sshd-connection-and-auth-lines
- Cards still missing (task): T121 SELinux AVC and dontaudit, AppArmor, kauditd backlog, SSSD and PAM latency
- Verdict: **partly**. T126 waits for T121. The 4 cards are log-line decodes (audit, auth, PAM, sshd).

### 15. `package-and-livepatch-forensics` (T127)
- Trigger: A package state, RPM database or livepatch state must be explained.
- Hand now: 0 cards, 0 tokens. none
- Cards still missing (task): T122 history, RPM database, solver conflicts, kpatch and livepatch state
- Verdict: **blocked**. T127 waits for T122. No card fits.

### 16. `time-dns-tls` (T128)
- Trigger: Time drift, name resolution or certificate errors.
- Hand now: 2 cards, 1283 tokens. system-log: log-clock-jumps-and-time-source, log-dmesg-ctime-drift
- Cards still missing (task): T123 chrony drift, glibc DNS, resolved, crypto policies
- Verdict: **partly**. T128 waits for T123. 2 time cards exist; none for DNS or TLS.

### 17. `vendor-escalation-package` (T129)
- Trigger: A case goes to a vendor or upstream and needs a support state and an evidence bundle.
- Hand now: 2 cards, 1176 tokens. support-bundles: sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive
- Cards still missing (task): T124 support state, evidence bundle, what each vendor needs (tier H)
- Verdict: **partly**. T129 waits for T124; T124 itself has its Needs done (T010 T025). G5: `kernel-taint-flags-decode` was dropped as a weak fit and stays only in `kernel-oops-triage`.

### 18. `network-drop-analysis` (T134 (done))
- Trigger: Packets or connections drop: link flaps, TX timeouts, conntrack full, martian source.
- Hand now: 10 cards, 5559 tokens. kernel-log: link-state-lines-from-bonding-and-ipv6-core, netdev-watchdog-tx-queue-timeout, martian-source-and-reverse-path-drops, nf-conntrack-table-full-and-tcp-memory-lines; performance: nic-drops-ip-link-ethtool-statistics-and-ring-size, softnet-stat-per-cpu-drops-and-time-squeeze, conntrack-count-max-and-stat-counters-live-read, tcp-retransmit-counters-and-path-mtu-black-hole-checks, perf-kfree-skb-tracing-drop-reasons-and-dropwatch; live-system: rp-filter-values-and-reverse-path-counter-live-read
- Cards still missing (task): none
- Verdict: **can start now**. Built by T134 over 10 cards; reviewed in T074, T074b and T076-e12, T076-e12b.

### 19. `storage-latency-analysis` (T135 (done))
- Trigger: Storage latency or errors: block, SCSI, NVMe, ext4, XFS lines.
- Hand now: 11 cards, 6216 tokens. kernel-log: block-io-error-line-fields, scsi-command-failure-and-sense-lines, nvme-timeout-and-reset-lines, ext4-error-line-and-journal-abort, xfs-corruption-and-shutdown-lines; performance: blktrace-blkparse-btt-queue-versus-device-latency; live-system: multipath-state-marginal-path-settings-and-multipathd-show, nvme-of-subsystem-paths-ana-state-and-reconnect-options, btrfs-space-evidence-df-show-usage-and-snapper-list, btrfs-space-recovery-balance-usage-quota-disable-and-snapshot-delete; support-bundles: xfs-metadump-before-repair-flags-dirty-log-and-limits
- Cards still missing (task): none
- Verdict: **can start now**. Built by T135 over 11 cards; reviewed in T074, T074b and T076-e12, T076-e12b.

### 20. `nfs-analysis` (T136 (done))
- Trigger: NFS mounts hang or fail: SunRPC, ESTALE, grace period, mountstats.
- Hand now: 8 cards, 4228 tokens. kernel-log: nfs-hang-d-state-and-killable-waits, nfs-client-evidence-nfsstat-ss-and-rpcdebug, nfsv4-grace-period-stale-clientid-and-state-recovery; live-system: nfs-estale-stale-file-handle-cause-and-client-evidence, nfs-timeo-retrans-soft-and-softreval-behaviour, nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect; performance: nfs-mountstats-rtt-versus-execution-time-per-operation; system-log: nfs-mount-at-boot-bg-fg-netdev-and-remote-fs-ordering
- Cards still missing (task): none
- Verdict: **can start now**. Built by T136 over 8 cards (5 in T136, reworked in T136b); reviewed in T074, T074b and T076-e12, T076-e12b.

### 21. `ha-cluster-analysis` (T137 (done))
- Trigger: A Corosync or Pacemaker cluster loses quorum, fences or loops STONITH.
- Hand now: 7 cards, 3498 tokens. ha-cluster: corosync-token-loss-and-node-eviction-evidence, corosync-votequorum-two-node-wait-for-all-and-quorum-status, pacemaker-quorum-loss-and-split-brain-evidence, stonith-fencing-loop-evidence-and-delay-options, sbd-watchdog-and-storage-based-fencing-evidence, sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations, dlm-lock-stall-and-cluster-filesystem-recovery-evidence
- Cards still missing (task): none
- Verdict: **can start now**. Built by T137 over 7 cards (written in T133 after the second survey); reviewed in T074, T074b and T076-e12, T076-e12b.

### 22. `gpu-hpc-fabric` (T141)
- Trigger: GPU, InfiniBand, RoCE, IOMMU or CXL errors on an HPC node.
- Hand now: 2 cards, 1285 tokens. kernel-log: iommu-fault-lines-intel-dmar-and-amd-vi, pcie-aer-error-report-lines
- Cards still missing (task): T140 Xid (paraphrased), DCGM, InfiniBand, RoCE, IOMMU, CXL
- Verdict: **partly**. T141 waits for T140. 2 cards exist (IOMMU, PCIe AER).

### 23. `log-triage` (T168)
- Trigger: The user pastes log lines or a log file: normalise, route by symptom, build a timeline.
- Hand now: 17 cards, 10445 tokens. system-log: log-sources-journald-and-rsyslog, log-journalctl-filter-flags, log-journalctl-previous-boot-and-saved-journal, log-journal-persistence-check, log-rotated-and-compressed-text-logs, log-text-file-filtering-grep-awk, log-counting-and-deduplicating-messages, log-boot-ids-and-merging-timelines, log-clock-jumps-and-time-source, log-dmesg-ctime-drift, log-first-error-versus-cascade, log-gaps-from-rate-limits-and-ring-wrap, log-line-triage-by-context, log-lines-over-reading-pitfalls, log-alarming-wording-but-informational, log-routine-looking-lines-that-are-faults, log-auth-lines-are-data
- Cards still missing (task): none; E15 cards T153-T162 are done
- Verdict: **can start now**. T168; Needs T151 done and T078. G5 point 3: the hand is the 17 generic cards plus routing to other skills (finding 6), not the ADR 0007 wording read literally.

Verdict count: can start now 6 (one, `kernel-oops-triage`, held at G5 on the T156 check), partly 10, blocked 7 (total 23).

## 2. Unassigned cards and counts

`tools/skeleton --audit` prints `0 undealt cards (audit only)` today, but only because no manifest has a `#! topics` header yet (no skill is opted in). Coverage below was computed from `deck/index.jsonl` instead.

| Check | Count |
| - | - |
| Cards in the index | 105 |
| Cards assigned to at least one skill | 105 |
| Cards unassigned | 0 |
| Assigned plus unassigned | 105 |
| Cards in exactly 1 skill | 74 |
| Cards in more than one skill | 31 (27 in 2 skills, 4 in 3 skills) |
| Card slots over all hands (74 + 2x27 + 3x4) | 140 |

These figures are after the G5 removal of four weak-fit assignments (point 7). Before: 71, 34 (29 in 2, 5 in 3), 144 slots. `dev/logs/G5-R.md` shows both computations.

Table of unassigned cards: **empty**. Every card has a home.

Weak fits (G5 resolved 2026-12-02; the weak assignment is dropped unless the drop would orphan the card):

| Card | Weak skill(s) | Why weak | G5 result |
| - | - | - | - |
| `kernel-memory-growth-slab-pagetables-kernelstack` | `performance-measurement` | Only card that uses vmstat; main home is `hardware-memory-evidence`. | Dropped from `performance-measurement`; stays in `hardware-memory-evidence`. |
| `kernel-taint-flags-decode` | `vendor-escalation-package` | Support-state use is my proposal, not in the card. Main home is `kernel-oops-triage`. | Dropped from `vendor-escalation-package`; stays in `kernel-oops-triage`. |
| `debuginfo-package-per-family` | `kernel-oops-triage`, `debug-artifact-building` | Package names per family; main home is `kernel-crash-analysis`. | Dropped from both; stays in `kernel-crash-analysis`. |
| `x86-user-trap-lines-ip-sp-error` | `kernel-oops-triage`, `user-core-analysis` | Kernel log line about a user-space trap; fits both. | Kept in both: dropping would leave it in no skill. |
| `log-auth-lines-are-data` | `log-triage`, `access-control-forensics` | Pitfall about data in log lines; fits both. | Kept in both: dropping would leave it in no skill. |

Cards in more than one skill:

| Card | Skills dealing it |
| - | - |
| `build-id-links-binary-core-and-debug-file` | `user-core-analysis`, `debug-artifact-building` |
| `debuginfod-lookup-by-build-id` | `user-core-analysis`, `debug-artifact-building` |
| `debuginfod-urls-make-analysis-tools-contact-servers` | `user-core-analysis`, `debug-artifact-building` |
| `dwarf-sections-and-split-debug-files` | `user-core-analysis`, `debug-artifact-building` |
| `elf-symbol-tables-and-stripped-binaries` | `user-core-analysis`, `debug-artifact-building` |
| `hung-task-blocked-report-lines-decode` | `kernel-hang-analysis`, `stuck-process-debugging` |
| `hung-task-knobs-and-live-d-state-evidence` | `kernel-hang-analysis`, `stuck-process-debugging` |
| `iommu-fault-lines-intel-dmar-and-amd-vi` | `hardware-memory-evidence`, `gpu-hpc-fabric` |
| `journald-corrupt-journal-files-verify-and-read` | `support-archive-reading`, `systemd-investigation` |
| `journald-rate-limit-and-size-limit-settings` | `support-archive-reading`, `systemd-investigation` |
| `kdump-capture-chain` | `kernel-crash-analysis`, `kernel-hang-analysis` |
| `kdump-failure-modes` | `kernel-crash-analysis`, `kernel-hang-analysis` |
| `log-auth-lines-are-data` | `access-control-forensics`, `log-triage` |
| `log-boot-ids-and-merging-timelines` | `support-archive-reading`, `log-triage` |
| `log-clock-jumps-and-time-source` | `time-dns-tls`, `log-triage` |
| `log-dmesg-ctime-drift` | `time-dns-tls`, `log-triage` |
| `log-journal-persistence-check` | `support-archive-reading`, `systemd-investigation`, `log-triage` |
| `log-journalctl-previous-boot-and-saved-journal` | `support-archive-reading`, `systemd-investigation`, `log-triage` |
| `log-rotated-and-compressed-text-logs` | `support-archive-reading`, `log-triage` |
| `log-sources-journald-and-rsyslog` | `support-archive-reading`, `log-triage` |
| `nfs-client-evidence-nfsstat-ss-and-rpcdebug` | `kernel-hang-analysis`, `nfs-analysis` |
| `nfs-hang-d-state-and-killable-waits` | `kernel-hang-analysis`, `stuck-process-debugging`, `nfs-analysis` |
| `nvme-timeout-and-reset-lines` | `hardware-memory-evidence`, `storage-latency-analysis` |
| `pcie-aer-error-report-lines` | `hardware-memory-evidence`, `gpu-hpc-fabric` |
| `sosreport-collect-low-impact-archive` | `support-archive-reading`, `vendor-escalation-package` |
| `strace-last-syscalls-before-a-crash` | `user-core-analysis`, `stuck-process-debugging` |
| `strace-output-line-formats` | `user-core-analysis`, `stuck-process-debugging` |
| `supportconfig-collect-low-impact-archive` | `support-archive-reading`, `vendor-escalation-package` |
| `symbols-must-match-the-dump` | `kernel-crash-analysis`, `kernel-oops-triage`, `debug-artifact-building` |
| `vmcore-read-kernel-log` | `kernel-crash-analysis`, `kernel-oops-triage` |
| `x86-user-trap-lines-ip-sp-error` | `kernel-oops-triage`, `user-core-analysis` |

## 3. Hand sizes, from the index

| Skill | Cards | Tokens |
| - | - | - |
| `kernel-crash-analysis` | 17 | 9911 |
| `kernel-hang-analysis` | 10 | 6318 |
| `kernel-oops-triage` | 10 | 6228 |
| `user-core-analysis` | 29 | 18488 |
| `debug-artifact-building` | 6 | 3780 |
| `hardware-memory-evidence` | 8 | 5098 |
| `support-archive-reading` | 9 | 5457 |
| `performance-measurement` | 0 | 0 |
| `bpftrace-bcc-tracing` | 0 | 0 |
| `benchmarking` | 0 | 0 |
| `procfs-sysfs-inspection` | 0 | 0 |
| `stuck-process-debugging` | 5 | 3161 |
| `systemd-investigation` | 8 | 4856 |
| `access-control-forensics` | 4 | 2456 |
| `package-and-livepatch-forensics` | 0 | 0 |
| `time-dns-tls` | 2 | 1283 |
| `vendor-escalation-package` | 2 | 1176 |
| `network-drop-analysis` | 10 | 5559 |
| `storage-latency-analysis` | 11 | 6216 |
| `nfs-analysis` | 8 | 4228 |
| `ha-cluster-analysis` | 7 | 3498 |
| `gpu-hpc-fabric` | 2 | 1285 |
| `log-triage` | 17 | 10445 |

Rows recomputed from the `tokens` field of `deck/index.jsonl` on 2026-12-02: the G5 removal changed four hands, and three hands carry small drift from cards edited after this map was written (`kernel-crash-analysis` +6, `kernel-hang-analysis` +4, `kernel-oops-triage` +2). `dev/logs/G5-R.md` gives both figures.

A SKILL.md lists each card id at about 10 tokens (`dev/skeleton.md`), so a 29-card hand costs about 290 tokens of the 1,000-token body before the standard rules and the workflow. Skeleton limits: warn at 1,000, error at 1,500 body tokens. Cards are read one at a time through `references/<id>.md`, so the hand is not loaded at once; the ceiling above limits the routing inside one SKILL.md.

## 4. Overlap and size findings (proposals; G5 results noted)

| # | Finding | Proposal | Reason |
| - | - | - | - |
| 1 | `user-core-analysis` hand is too large: 29 cards, 18488 tokens, against a ceiling of 16 cards. | Split. Option 2 (recommended): `user-core-analysis` = 20 cards, 12766 tokens (core generation, gdb, signals, segfault lines, runtime reports, stripped and PIE, build-id, debuginfod lookup) and a new skill `binary-reverse-engineering` = 13 cards, 8284 tokens (all 10 binary-analysis cards, build-id, both debuginfod cards). Option 3: also cut the 5 runtime-report cards (glibc abort, ASan, Valgrind, strace x2) out as a third hand (5 cards, 3217 tokens), leaving `user-core-analysis` at 15 cards, 9549 tokens. Option 1: keep one skill. | Two triggers sit in one skill today: a core exists, or a binary must be read without a crash. Option 2 still exceeds 16 for the first skill; option 3 is the only one at or below 16 everywhere but adds a third skill name. A new skill name needs the human (skill set). G5: resolved, option 2 and these names (section 0, point 2). |
| 2 | `stuck-process-debugging` against `kernel-hang-analysis`: 3 shared cards (hung-task report decode, hung-task knobs and live D-state, NFS D-state). Union now 12 cards, 7597 tokens, below the ceiling. | Keep separate; decide again when T106 lands. If T106 adds 4 cards the union is about 16, then merge into `kernel-hang-analysis` is possible. | Triggers differ: logs and dumps of a host-wide stall against one live stuck process. Shared cards cost nothing (overlap rule). T106 content is `not checked`. G5: resolved, keep separate; decide again at T106. |
| 3 | `package-and-livepatch-forensics` against `support-archive-reading`: no existing card sits in the first, so overlap cannot be measured. | No change now. Re-check after T122. If T122 cards mostly read package data out of an sos or supportconfig archive, merge into `support-archive-reading`; if they run on a live host, keep separate. | Facts about T122 content are `not checked` (task row only). |
| 4 | `support-archive-reading` shares 4 cards with `systemd-investigation` (journald corruption, limits, persistence, previous boot) and 5 with `log-triage`; union with systemd 13 cards. | Keep all three. Journal reading is one set of cards used for three different questions. | Overlap rule; each skill has a different trigger. |
| 5 | `support-archive-reading` and `vendor-escalation-package` share the two collect cards. The first is meant to read an archive, the second to build one. | Keep both; the collect cards stay in both hands. `support-archive-reading` needs layout cards (no task row) before it is more than a journal skill. | Both support-bundles cards are collect cards. G5: no layout card task now; the skill starts as a journal and log workflow (point 6). |
| 6 | `log-triage`: ADR 0007 says it deals cards from `kernel-log`, `system-log` and the subsystem topics, that is at least the 60 cards of those two topics. | Recommend a hand of 17 generic system-log cards (sources, filtering, timelines, method, noise) and a routing table that names the subsystem skill, not its cards. | Literal reading with only the two log topics gives 60 cards and 37,537 tokens and duplicates every subsystem hand. This departs from the ADR wording; human decision. G5: resolved, the 17-card hand plus routing (point 3). |
| 7 | `kernel-crash-analysis`, `kernel-oops-triage`: 2 shared cards (symbols, dump log); `debuginfo-package-per-family` was dropped from `kernel-oops-triage` at G5. Union 25 cards. | Keep separate. | Triggers differ: a dump file exists, or only an oops text is at hand. |
| 8 | `hardware-memory-evidence` and `gpu-hpc-fabric` share IOMMU and AER cards; `storage-latency-analysis` shares the NVMe card; `nfs-analysis` shares 2 cards with `kernel-hang-analysis`. | Keep. | Small shared sets; `nfs-analysis` and `gpu-hpc-fabric` have 2 cards each until T132 and T140 land. |
| 9 | `performance-measurement`, `bpftrace-bcc-tracing`, `benchmarking`, `procfs-sysfs-inspection`, `ha-cluster-analysis`, `package-and-livepatch-forensics`: empty hands. | Decide at the final map, not now. | Cards of E10 to E13 do not exist. |

## 5. Skill tasks, order and decisions after G5

G5 (2026-12-02) approved the map and allowed skill tasks before T078 closes, but only T094 and T097 start now (section 0, point 1). The rest wait their turn or the named hold.

| Order | Task | Skill | Tier | Why this order | State |
| - | - | - | - | - | - |
| 1 | T094 | `kernel-hang-analysis` | M | Existing skill, 10 cards, removes the build warning, no open card task | Start now (G5). |
| 2 | T097 | `support-archive-reading` | M | 9 cards, Needs done; journal and log scope | Start now (G5). |
| 3 | T091 | `user-core-analysis` | M | 29 cards today; splits into 20 + 13 cards | Approved; after 1 and 2. |
| 4 | T168 | `log-triage` | M | Routes to the other skills, so it comes after them | Approved; after 1 to 3. |
| 5 | T093 | `kernel-oops-triage` | M | 10 cards, Needs done | Held: wait for the T156 check result. |
| - | (no row) | `kernel-crash-analysis` | M | One card added (`vmcore-read-kernel-log`), `#!` headers for the skeleton | Needs a task row if wanted; T090 is done |

Not ready: T092 (T040-T044), T096 (T142, kept at G5 point 5), T107-T111, T125-T129, T134-T137, T141 (their card tasks). T124 (H) is a card task with Needs done; it unblocks T129.

Decisions at G5 (2026-12-02), all resolved:

1. Resolved: the map is the working map; T094 and T097 start before T078 closes (T078 stays open).
2. Resolved: `user-core-analysis` splits per finding 1 option 2, names `user-core-analysis` and `binary-reverse-engineering`.
3. Resolved: `log-triage` deals 17 generic cards plus routing (finding 6).
4. Resolved: `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again at T106.
5. Resolved: `hardware-memory-evidence` keeps T142; T096 waits.
6. Resolved: the five weak fits are dropped, except the two that dropping would orphan (section 2).
7. Resolved: no task for archive-layout cards now.
8. Resolved: T093 is held until the T156 check reports.

## 6. Existing skills

| Skill | State | Relation to the map |
| - | - | - |
| `kernel-crash-analysis` | Rebuilt by T090 over 16 cards via `references.txt`; 16 files in `references/`; body 931 tokens (`dev/logs/T090.md`). `tools/build.py --check`: references up to date. No `#!` header, so `tools/skeleton` skips it. | Section 1, skill 1. Proposed 17th card: `vmcore-read-kernel-log`. T174 (stale `reviewed` rule and two Gotchas) is committed (`git log -- skills`); the SKILL.md body now shows no `reviewed` text. |
| `kernel-hang-analysis` | Still deals 5 runbook copies in `references/` (`hung-task-analysis`, `cpu-lockup-analysis`, `rcu-stall-analysis`, `sysrq-capture-state`, `kdump-enable-verify`); no `references.txt`. `tools/build.py --check` warns: `kernel-hang-analysis: no references.txt yet; still deals runbook copies (conversion task pending)`. | Section 1, skill 2. T094 converts it to the 10 cards proposed there. |

The other three old skills (`memory-oom-analysis`, `boot-failure-analysis`, `storage-io-analysis`) are deleted per `dev/skill-set.md`; `skills/` holds only the two above.

## 7. Not checked

- Content of cards for T040-T044, T101-T106, T120-T124, T130-T133, T140, T142 (not written).
- Verdicts inside the review logs T060, T061, T063, T169 (only the `STATUS: DONE` lines read).
- Whether kdump enable and panic sysctl steps are folded into `kdump-capture-chain` or `kdump-failure-modes`.
- Any hand-size limit other than the 16-card hand of T090.

# Skill map (interim)

Date: 2026-12-02. Status: `interim, approved as working map 2026-12-02 (G5)`. Author: T078-i (tier H).

**This does not close T078.** T078 needs all card tasks and the human's approval of the final map. The deck is incomplete: epics E4, E6 and E8 to E13 have no cards yet (E6 is verification and E8 is close-out; E4 and E10 to E13 await their card tasks). The map covers the 213 cards in `deck/index.jsonl` (13 topic folders as of MR-1, 2026-12-21: kernel-log 37, performance 30, system-log 34, hardware 18, debug-artifacts 18, live-system 16, vmcore 15, process-core 14, binary-analysis 10, ha-cluster 7, packages 5, support-bundles 5, time-dns-tls 4). It was a proposal: no skill, card, tool or ADR was changed by T078-i. Adding or merging skills changes the skill set, which needs a human decision (AGENTS.md, Authority).

## 0. G5 decisions (2026-12-02)

1. This interim map is the working map; skill tasks may run before T078 closes. T078 itself stays open. Start now: T094 and T097 only.
4. `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again when T106 lands. Note 2026-12-22: the trigger has fired and is resolved - T106 landed (9 cards; skill built and reviewed in T111 and T076-e10), the union of the two hands is 16 cards (three shared), exactly at the 16-card ceiling, and the human kept the two skills separate (2026-12-03).
5. T096 `hardware-memory-evidence` keeps its INDEX dependency on T142 and waits.
6. No task for the archive-layout cards now (blocked for lack of a source).
7. The five weak-fit assignments are dropped. `x86-user-trap-lines-ip-sp-error` and `log-auth-lines-are-data` keep both skills, because dropping would leave them in no skill; see `dev/logs/G5-R.md`.

Terms: a skill **deals** cards; the cards it deals are its **hand**. Token counts are the `tokens` field of the index (sum of whole cards). The hand-size ceiling used below is 16 cards, the size of the one hand proven so far (`kernel-crash-analysis`, 16 cards, SKILL.md 931 tokens, `dev/logs/T090.md`). The repo holds no stated limit for a hand: any other limit is `not checked`.

Readiness verdicts: `can start now` = every task in the skill task's Needs is done (G5 and T078 aside); `partly` = Needs not all done, but cards from other epics already cover part of the scope; `blocked` = its own epic's cards are missing and no existing card covers the purpose.

## 1. Per skill (skills of `dev/skill-set.md`)

### 1. `kernel-crash-analysis` (T090 (done))
- Trigger: A host panicked, a dump exists, or crash cannot read a dump.
- Hand now: 16 cards, 9350 tokens. vmcore: kdump-capture-chain, kdump-failure-modes, makedumpfile-dump-levels, vmcoreinfo-note-contents, read-kernel-release-from-vmcore, crash-bootstrap-and-symbol-check, crash-triage-first-commands, crash-blocked-task-forensics, crash-inspect-memory-and-structs, crash-files-and-network, crash-disassemble-and-symbols, drgn-list-uninterruptible-tasks-in-vmcore, drgn-walk-lists-rbtrees-and-vmas, task-struct-state-field-rename, vmcore-read-kernel-log; debug-artifacts: symbols-must-match-the-dump, debuginfo-package-per-family
- Cards still missing (task): none; T090 done (16 cards)
- Verdict: **can start now**. Update only, no open task row: add `vmcore-read-kernel-log` (T162) and add `#!` manifest headers for `tools/skeleton`.

### 2. `kernel-hang-analysis` (T094)
- Trigger: A host is frozen or slow, or logs show blocked for more than, soft lockup, hard LOCKUP or rcu stall.
- Hand now: 10 cards, 6317 tokens. vmcore: kdump-capture-chain, kdump-failure-modes; kernel-log: hung-task-blocked-report-lines-decode, hung-task-knobs-and-live-d-state-evidence, soft-and-hard-lockup-report-lines-decode, rcu-stall-report-lines-decode, sysrq-dump-blocked-tasks-and-cpu-backtraces, sysrq-letters-that-crash-sync-remount-or-reboot, nfs-hang-d-state-and-killable-waits, nfs-client-evidence-nfsstat-ss-and-rpcdebug
- Cards still missing (task): T121 (kauditd backlog cards). No card names the kdump enable step or the panic sysctl step of the old runbooks (not checked whether folded into a card).
- Verdict: **can start now**, G5: starts first. T094; Needs T006 T050 T054 are done. This is the conversion of the runbook copies to cards.

### 6. `hardware-memory-evidence` (T096)
- Trigger: Logs show OOM kills, slab or kernel memory growth, MCE, EDAC, PCIe AER, DMAR or NVMe errors.
- Hand now: 16 cards, 9460 tokens (built by T096; the ids are in `skills/hardware-memory-evidence/references.txt`).
- Cards still missing (task): none.
- Verdict: **built and reviewed** (T096, T076-e13). The LED card `sg-ses-ident-and-fault-led-requests-change-enclosure-state` is deliberately not dealt.

### 7. `support-archive-reading` (T097)
- Trigger: A sos or supportconfig archive, or a saved journal or log tree, arrives and must be read.
- Hand now: 9 cards, 5446 tokens. system-log: journald-corrupt-journal-files-verify-and-read, journald-rate-limit-and-size-limit-settings, log-journal-persistence-check, log-sources-journald-and-rsyslog, log-rotated-and-compressed-text-logs, log-journalctl-previous-boot-and-saved-journal, log-boot-ids-and-merging-timelines; support-bundles: sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive
- Cards still missing (task): none in Needs (T052 T053 T153 done). Gap: no card reads the archive layout; the two support-bundles cards are collect cards.
- Verdict: **can start now**, G5: starts with T094. T097. The workflow uses the journal and log cards; G5 point 6: no task for archive-layout cards now (blocked for lack of a source), so the skill starts as a journal and log workflow.

### 8. `performance-measurement` (T107)
- Trigger: Slowness without an error line: CPU, memory, I/O or run-queue pressure to measure.
- Hand now: 12 cards, 7283 tokens (figures refreshed by HY-1; card list not re-derived)
- Cards still missing (task): none; the T101 and T102 cards are dealt (12 cards).
- Verdict: **built and reviewed** (T107, T076-e10).

### 9. `bpftrace-bcc-tracing` (T108)
- Trigger: A live kernel or process question needs bpftrace or BCC, with overhead and safety limits.
- Hand now: 5 cards, 3161 tokens (figures refreshed by HY-1; card list not re-derived)
- Cards still missing (task): none; the T103 cards are dealt (5 cards).
- Verdict: **built and reviewed** (T108, T076-e10).

### 10. `benchmarking` (T109)
- Trigger: A load or throughput number is needed (fio, iperf3, sysbench, stress-ng).
- Hand now: 4 cards, 2475 tokens (figures refreshed by HY-1; card list not re-derived)
- Cards still missing (task): none; the T104 cards are dealt (4 cards; the fio card stays postponed with T100).
- Verdict: **built and reviewed** (T109, T076-e10).

### 11. `procfs-sysfs-inspection` (T110)
- Trigger: A per-process or system value must be read from /proc or /sys.
- Hand now: 4 cards, 2405 tokens (figures refreshed by HY-1; card list not re-derived)
- Cards still missing (task): none; the T105 cards are dealt (4 cards; the sysfs card stays postponed with T100).
- Verdict: **built and reviewed** (T110, T076-e10).

### 12. `stuck-process-debugging` (T111)
- Trigger: A process sits in D state or is otherwise stuck on a live host.
- Hand now: 9 cards, 5675 tokens. kernel-log: hung-task-knobs-and-live-d-state-evidence, nfs-hang-d-state-and-killable-waits, hung-task-blocked-report-lines-decode; process-core: strace-last-syscalls-before-a-crash, strace-output-line-formats
- Cards still missing (task): none; T106 cards dealt (9 cards; the state split, D-state storage waits, lsof and fuser, strace attach).
- Verdict: **built and reviewed** (T111, T076-e10). 3 of the 9 cards are shared with `kernel-hang-analysis`.

### 13. `systemd-investigation` (T125)
- Trigger: A boot is slow or fails, a unit fails or loops, or the system drops to emergency mode.
- Hand now: 12 cards, 7139 tokens. system-log: log-unit-result-strings, log-start-limit-and-watchdog, log-emergency-and-rescue-entry, log-initramfs-and-early-boot, journald-corrupt-journal-files-verify-and-read, journald-rate-limit-and-size-limit-settings, log-journal-persistence-check, log-journalctl-previous-boot-and-saved-journal
- Cards still missing (task): none; T120 cards dealt (boot chain, emergency mode and fstab, unit failures, analyze).
- Verdict: **built and reviewed** (T125, T076-e11). Needs T120 T052 T159 are done.

### 14. `access-control-forensics` (T126)
- Trigger: Denials or login trouble: SELinux, AppArmor, audit, SSSD, PAM.
- Hand now: 8 cards, 4759 tokens. system-log: log-audit-record-fields, log-auth-lines-are-data, log-pam-sudo-and-faillock-lines, log-sshd-connection-and-auth-lines
- Cards still missing (task): none for SELinux AVC, AppArmor and kauditd (T121 cards dealt); SSSD database and cache content postponed by the gate (T121 C10, not checked). The lookup card covers NSS, getent and PAM only.
- Verdict: **built and reviewed** (T126, T076-e11). T121 is done. The 8 cards are audit, auth, PAM and sshd decodes plus SELinux, AppArmor, kauditd and the NSS lookup.

### 15. `package-and-livepatch-forensics` (T127)
- Trigger: A package state, RPM database or livepatch state must be explained.
- Hand now: 5 cards, 2737 tokens (figures refreshed by HY-1; card list not re-derived)
- Cards still missing (task): none; the T122 cards are dealt (5 cards).
- Verdict: **built and reviewed** (T127, T076-e11).

### 16. `time-dns-tls` (T128)
- Trigger: Time drift, name resolution or certificate errors.
- Hand now: 6 cards, 3624 tokens. system-log: log-clock-jumps-and-time-source, log-dmesg-ctime-drift
- Cards still missing (task): none for chrony, glibc DNS and crypto policies (T123 cards dealt); systemd-resolved stub postponed: no local page or binary, not checked (T123 C3.11).
- Verdict: **built and reviewed** (T128, T076-e11). T123 is done.

### 17. `vendor-escalation-package` (T129)
- Trigger: A case goes to a vendor or upstream and needs a support state and an evidence bundle.
- Hand now: 4 cards, 2293 tokens. support-bundles: sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive
- Cards still missing (task): none for the two T124 cards (support state, evidence check); the case-summary card is postponed by the 2026-12-02 gate (T124).
- Verdict: **built and reviewed** (T129, T076-e11). T124 is done (Needs T010 T025 done). G5: `kernel-taint-flags-decode` was dropped as a weak fit.

### 18. `network-drop-analysis` (T134 (done))
- Trigger: Packets or connections drop: link flaps, TX timeouts, conntrack full, martian source.
- Hand now: 10 cards, 5796 tokens. kernel-log: link-state-lines-from-bonding-and-ipv6-core, netdev-watchdog-tx-queue-timeout, martian-source-and-reverse-path-drops, nf-conntrack-table-full-and-tcp-memory-lines; performance: nic-drops-ip-link-ethtool-statistics-and-ring-size, softnet-stat-per-cpu-drops-and-time-squeeze, conntrack-count-max-and-stat-counters-live-read, tcp-retransmit-counters-and-path-mtu-black-hole-checks, perf-kfree-skb-tracing-drop-reasons-and-dropwatch; live-system: rp-filter-values-and-reverse-path-counter-live-read
- Cards still missing (task): none
- Verdict: **can start now**. Built by T134 over 10 cards; reviewed in T074, T074b and T076-e12, T076-e12b.

### 19. `storage-latency-analysis` (T135 (done))
- Trigger: Storage latency or errors: block, SCSI, NVMe, ext4, XFS lines.
- Hand now: 11 cards, 6422 tokens. kernel-log: block-io-error-line-fields, scsi-command-failure-and-sense-lines, nvme-timeout-and-reset-lines, ext4-error-line-and-journal-abort, xfs-corruption-and-shutdown-lines; performance: blktrace-blkparse-btt-queue-versus-device-latency; live-system: multipath-state-marginal-path-settings-and-multipathd-show, nvme-of-subsystem-paths-ana-state-and-reconnect-options, btrfs-space-evidence-df-show-usage-and-snapper-list, btrfs-space-recovery-balance-usage-quota-disable-and-snapshot-delete; support-bundles: xfs-metadump-before-repair-flags-dirty-log-and-limits
- Cards still missing (task): none
- Verdict: **can start now**. Built by T135 over 11 cards; reviewed in T074, T074b and T076-e12, T076-e12b.

### 20. `nfs-analysis` (T136 (done))
- Trigger: NFS mounts hang or fail: SunRPC, ESTALE, grace period, mountstats.
- Hand now: 8 cards, 4547 tokens. kernel-log: nfs-hang-d-state-and-killable-waits, nfs-client-evidence-nfsstat-ss-and-rpcdebug, nfsv4-grace-period-stale-clientid-and-state-recovery; live-system: nfs-estale-stale-file-handle-cause-and-client-evidence, nfs-timeo-retrans-soft-and-softreval-behaviour, nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect; performance: nfs-mountstats-rtt-versus-execution-time-per-operation; system-log: nfs-mount-at-boot-bg-fg-netdev-and-remote-fs-ordering
- Cards still missing (task): none
- Verdict: **can start now**. Built by T136 over 8 cards (5 in T136, reworked in T136b); reviewed in T074, T074b and T076-e12, T076-e12b.

### 21. `ha-cluster-analysis` (T137 (done))
- Trigger: A Corosync or Pacemaker cluster loses quorum, fences or loops STONITH.
- Hand now: 7 cards, 3813 tokens. ha-cluster: corosync-token-loss-and-node-eviction-evidence, corosync-votequorum-two-node-wait-for-all-and-quorum-status, pacemaker-quorum-loss-and-split-brain-evidence, stonith-fencing-loop-evidence-and-delay-options, sbd-watchdog-and-storage-based-fencing-evidence, sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations, dlm-lock-stall-and-cluster-filesystem-recovery-evidence
- Cards still missing (task): none
- Verdict: **can start now**. Built by T137 over 7 cards (written in T133 after the second survey); reviewed in T074, T074b and T076-e12, T076-e12b.

### 22. `gpu-hpc-fabric` (T141)
- Trigger: GPU, InfiniBand, RoCE, IOMMU or CXL errors on an HPC node.
- Hand now: 10 cards, 5832 tokens (built by T141; the ids are in `skills/gpu-hpc-fabric/references.txt`).
- Cards still missing (task): none.
- Verdict: **built and reviewed** (T141, T076-e13).

### 25. `debug-artifact-building` (added by HY-1, not in the original map)
- Trigger: see the description in `skills/debug-artifact-building/SKILL.md`.
- Hand now: 15 cards, 9064 tokens.
- Cards still missing (task): not checked (entry added by HY-1; no task row).
- Verdict: not assessed in this map (skill built after the map was written).

### 26. `kernel-oops-triage` (added by HY-1, not in the original map)
- Trigger: see the description in `skills/kernel-oops-triage/SKILL.md`.
- Hand now: 12 cards, 7373 tokens.
- Cards still missing (task): not checked (entry added by HY-1; no task row).
- Verdict: not assessed in this map (skill built after the map was written).

### 27. `user-core-analysis` (added by HY-1, not in the original map)
- Trigger: see the description in `skills/user-core-analysis/SKILL.md`.
- Hand now: 21 cards, 12949 tokens.
- Cards still missing (task): not checked (entry added by HY-1; no task row).
- Verdict: not assessed in this map (skill built after the map was written).

### 28. `binary-reverse-engineering` (added by HY-1, not in the original map)
- Trigger: see the description in `skills/binary-reverse-engineering/SKILL.md`.
- Hand now: 13 cards, 7974 tokens.
- Cards still missing (task): not checked (entry added by HY-1; no task row).
- Verdict: not assessed in this map (skill built after the map was written).

### 29. `log-triage` (added by SK-2, not in the original map)
- Trigger: see the description in `skills/log-triage/SKILL.md`.
- Hand now: 18 cards, 11111 tokens.
- Cards still missing (task): not checked (entry added by SK-2; no task row).
- Verdict: not assessed in this map (skill built after the map was written).

Verdict count: can start now 7, partly 0, built and reviewed 12, not assessed 5, blocked 0 (total 24). (MR-1 recount: the five SK-2 skills moved from partly to built and reviewed.)

## 4. Overlap and size findings (proposals; G5 results noted)

| # | Finding | Proposal | Reason |
| - | - | - | - |
| 2 | `stuck-process-debugging` against `kernel-hang-analysis`: 3 shared cards (hung-task report decode, hung-task knobs and live D-state, NFS D-state). Union now 12 cards, 7597 tokens, below the ceiling. | Keep separate; decide again when T106 lands. If T106 adds 4 cards the union is about 16, then merge into `kernel-hang-analysis` is possible. Note 2026-12-22: resolved - T106 landed with 9 cards, the union is 16 cards (three shared), exactly at the ceiling, so no merge; the human kept them separate (2026-12-03). | Triggers differ: logs and dumps of a host-wide stall against one live stuck process. Shared cards cost nothing (overlap rule). T106 content is `not checked`. G5: resolved, keep separate; decide again at T106. |
| 3 | `package-and-livepatch-forensics` against `support-archive-reading`: no existing card sits in the first, so overlap cannot be measured. | No change now. Re-check after T122. If T122 cards mostly read package data out of an sos or supportconfig archive, merge into `support-archive-reading`; if they run on a live host, keep separate. | Facts about T122 content are `not checked` (task row only). |
| 4 | `support-archive-reading` shares 4 cards with `systemd-investigation` (journald corruption, limits, persistence, previous boot); union with systemd 13 cards. | Keep both. Journal reading is one set of cards used for two different questions. | Overlap rule; each skill has a different trigger. |
| 5 | `support-archive-reading` and `vendor-escalation-package` share the two collect cards. The first is meant to read an archive, the second to build one. | Keep both; the collect cards stay in both hands. `support-archive-reading` needs layout cards (no task row) before it is more than a journal skill. | Both support-bundles cards are collect cards. G5: no layout card task now; the skill starts as a journal and log workflow (point 6). |
| 8 | `hardware-memory-evidence` and `gpu-hpc-fabric` share IOMMU and AER cards; `storage-latency-analysis` shares the NVMe card; `nfs-analysis` shares 2 cards with `kernel-hang-analysis`. | Keep. | Small shared sets; `nfs-analysis` and `gpu-hpc-fabric` have 2 cards each until T132 and T140 land. |
| 9 | `performance-measurement`, `bpftrace-bcc-tracing`, `benchmarking`, `procfs-sysfs-inspection`, `ha-cluster-analysis`, `package-and-livepatch-forensics`: empty hands. | Decide at the final map, not now. | Cards of E10 to E13 do not exist. |

## 5. Skill tasks, order and decisions after G5

G5 (2026-12-02) approved the map and allowed skill tasks before T078 closes, but only T094 and T097 start now (section 0, point 1). The rest wait their turn or the named hold.

| Order | Task | Skill | Tier | Why this order | State |
| - | - | - | - | - | - |
| 1 | T094 | `kernel-hang-analysis` | M | Existing skill, 10 cards, removes the build warning, no open card task | Start now (G5). |
| 2 | T097 | `support-archive-reading` | M | 9 cards, Needs done; journal and log scope | Start now (G5). |
| - | (no row) | `kernel-crash-analysis` | M | One card added (`vmcore-read-kernel-log`), `#!` headers for the skeleton | Needs a task row if wanted; T090 is done |

Not ready: T096 (T142, kept at G5 point 5), T107-T111, T125-T129, T134-T137, T141 (their card tasks). T124 (H) is a card task with Needs done; it unblocks T129.

Decisions at G5 (2026-12-02), all resolved:

1. Resolved: the map is the working map; T094 and T097 start before T078 closes (T078 stays open).
4. Resolved: `stuck-process-debugging` stays separate from `kernel-hang-analysis`; decide again at T106. Settled 2026-12-22: T106 landed (9 cards), the union of the two hands is 16 cards with three shared, and the human kept them separate (2026-12-03).
5. Resolved: `hardware-memory-evidence` keeps T142; T096 waits.
6. Resolved: the five weak fits are dropped, except the two that dropping would orphan.
7. Resolved: no task for archive-layout cards now.

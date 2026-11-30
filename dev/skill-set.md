# Skill set decision (T006)

Goal fit: a skill is kept only if it helps an agent or L3 engineer inspect post-mortem data, reverse engineer, or build debug artifacts. Skills sit over the cards (ADR 0003, ADR 0004). Skills are named by outcome and stay under about 1,000 tokens.

## Existing skills

| Skill | Decision | Why |
| - | - | - |
| `kernel-crash-analysis` | Keep, rework over E2 cards (T090) | Core post-mortem fit |
| `kernel-hang-analysis` | Keep, rework over stall-evidence cards (T094) | Reads hung-task, lockup and RCU evidence in logs and dumps |
| `memory-oom-analysis` | Delete | Live memory diagnosis; its OOM and slab content moves to cards under `hardware-memory-evidence` |
| `boot-failure-analysis` | Delete | Live boot repair |
| `storage-io-analysis` | Delete | Live storage repair |

## New skills

| Skill | Cards it bundles | Task |
| - | - | - |
| `kernel-oops-triage` | oops and panic decoding, taint flags (T025) | T093 |
| `user-core-analysis` | core generation, gdb on cores, DWARF and build-id, ELF tools, ABI and disassembly, stripped binaries, heap clues (E3) | T091 |
| `debug-artifact-building` | kernel debug config, distro debug flavors, userland debuginfo builds, module symbols, build environment (E4) | T092 |
| `hardware-memory-evidence` | OOM and slab clues, MCE and EDAC, PCIe AER, DMAR (T050 T051) | T096 |
| `support-archive-reading` | sos and supportconfig layout, journald and boot-log forensics (T052 T053) | T097 |

### Added after the notebook import (no cap)

| Skill | Scope | Task |
| - | - | - |
| `performance-measurement` | method, vmstat, iostat, mpstat, pidstat, PSI, NUMA, perf c2c, sysstat archives | T107 |
| `bpftrace-bcc-tracing` | bpftrace and BCC handling, overhead, safety | T108 |
| `benchmarking` | fio, iperf3, sysbench, stress-ng | T109 |
| `procfs-sysfs-inspection` | per-process and system `/proc` and `/sys` files | T110 |
| `stuck-process-debugging` | D state and other stuck processes | T111 |
| `systemd-investigation` | boot chain, units, journald | T125 |
| `access-control-forensics` | SELinux, AppArmor, audit, SSSD and PAM | T126 |
| `package-and-livepatch-forensics` | package history, RPM database, livepatch | T127 |
| `time-dns-tls` | chrony, DNS, TLS | T128 |
| `vendor-escalation-package` | support state, evidence bundle | T129 |
| `network-drop-analysis` | NIC, softnet, conntrack, PMTU | T134 |
| `storage-latency-analysis` | blk-mq, multipath, NVMe-oF, XFS metadump | T135 |
| `nfs-analysis` | SunRPC, ESTALE, mountstats | T136 |
| `ha-cluster-analysis` | Corosync, Pacemaker, STONITH, SBD, DLM | T137 |
| `gpu-hpc-fabric` | NVIDIA, InfiniBand, RoCE, IOMMU, CXL | T141 |

| `log-triage` (proposed, ADR 0007) | entry skill that starts from pasted lines or a log file: normalise, route by symptoms, build a timeline | T168 |

Final set: 23 skills (22 approved at G1, `log-triage` pending ADR 0007).

## Overlap rule

A card may be bundled into several skills; skills carry generated copies, so overlap costs nothing at runtime. T078 assigns every card to its skills and may merge or split skills where overlap or size demands (for example `stuck-process-debugging` against `kernel-hang-analysis`, or `package-and-livepatch-forensics` against `support-archive-reading`). Skill tasks start after T078.

## Runbooks

Delete as not needed: `boot-log-analysis`, `boot-emergency-shell`, `initramfs-inspect-rebuild`, `bootloader-repair`, `block-io-latency`, `filesystem-errors-xfs-ext4`, `lvm-state-recovery`, `multipath-path-failure`, `memory-pressure-psi`, `numa-memory-imbalance`, `live-triage-snapshot`.

Keep until T082, as input for reshape tasks (13): `kdump-enable-verify`, `kdump-trigger-test`, `kdump-vmcore-locate`, `kernel-debuginfo-install`, `kernel-vmcore-open`, `support-data-read`, `support-data-collect`, `sysrq-capture-state`, `hung-task-analysis`, `cpu-lockup-analysis`, `rcu-stall-analysis`, `oom-kill-analysis`, `slab-kernel-memory-growth`.

## T002 deletion list

- The 11 runbooks above.
- `skills/memory-oom-analysis`, `skills/boot-failure-analysis`, `skills/storage-io-analysis`.
- `scripts/github-setup.sh`.
- Generated root files `INDEX.md`, `index.json`, `llms.txt`.

Skills, `scripts/install.sh` and `docs/INSTALL.md` stay.

### Correction after the log-inspection analysis

The deletion list above called `boot-log-analysis`, `boot-emergency-shell`, `initramfs-inspect-rebuild`, `filesystem-errors-xfs-ext4`, `multipath-path-failure` and `block-io-latency` "live repair". Their Check first and Interpret parts are log reading, which is the daily work (`dev/log-inspection.md`). T002 deleted the files as listed; their content is restored as plain inputs under `dev/research/recovered/` (git-ignored; history at commit `9cc9291`) for T153, T157 and T159. Only the read-only parts are reused; repair steps stay dropped.

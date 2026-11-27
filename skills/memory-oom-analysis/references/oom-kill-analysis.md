---
id: oom-kill-analysis
title: Analyze OOM kills and decide whether the host or a cgroup ran out of memory
area: memory
symptoms: [Out of memory Killed process, process killed by oom killer, container OOMKilled, unexplained process exit under memory load]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://www.freedesktop.org/software/systemd/man/latest/journalctl.html, https://docs.kernel.org/admin-guide/sysctl/vm.html, https://docs.kernel.org/admin-guide/cgroup-v2.html, https://man7.org/linux/man-pages/man5/proc_meminfo.5.html, https://man7.org/linux/man-pages/man5/proc_pid_oom_score_adj.5.html, https://www.freedesktop.org/software/systemd/man/latest/systemd-oomd.service.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html-single/managing_monitoring_and_updating_the_kernel/index, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-tuning-cgroups.html]
updated: 2026-11-27
---

# Analyze OOM kills and decide whether the host or a cgroup ran out of memory

## When to use
A process disappeared and the log shows `Out of memory` or `Killed process`, or a container reports OOM. Goal: tell a host-wide OOM from a cgroup-limit OOM and find the settings that shaped it. Kernel docs here are newer than the distro kernels; verify each file on the host.

## Check first

### S1 Find kill events and userspace killers
Sources [S1] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "Out of memory"` | man |
| all | `journalctl -k -g "Killed process"` | man |
| all | `journalctl -u systemd-oomd` | man |

### S2 Read the OOM-related sysctls
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl vm.panic_on_oom vm.oom_kill_allocating_task vm.oom_dump_tasks vm.overcommit_memory` | man |

### S3 Is cgroup v2 mounted?
Empty output means no v2 mount. Sources [S7] [S8].

| Family | Command | Verified |
| - | - | - |
| all | `findmnt -t cgroup2` | man |

### S4 Read a cgroup's memory counters
`<CGROUP>` is the service or container cgroup path under `/sys/fs/cgroup`. Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.events` | man |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.max` | man |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.current` | man |

### S5 Read commit accounting and one task's OOM score
Sources [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/meminfo` | man |
| all | `cat /proc/<PID>/oom_score_adj` | man |

## Act

### S6 Panic on the next OOM to capture a vmcore
CONFIRM WITH HUMAN: the host panics at any OOM including a cgroup OOM; kdump must be armed (`kdump-enable-verify`).
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl -w vm.panic_on_oom=2` | man |

## Interpret
- if `memory.events` shows `oom_kill` above 0 for a service cgroup -> its own `memory.max` limit killed the task; the host may have had free memory.
- if `memory.high` is exceeded without kills -> that limit only throttles and never kills.
- if `memory.oom.group` is 1 -> all tasks in that cgroup die together.
- if `vm.overcommit_memory` is 2 -> compare `CommitLimit` with `Committed_AS` in `/proc/meminfo`; allocations fail before RAM is gone.
- if `vm.oom_kill_allocating_task` is non-zero -> the victim is the task that triggered the OOM, not the largest.
- if the kernel log has no task table -> `vm.oom_dump_tasks` is 0.
- if `oom_score_adj` is `-1000` -> that task is never chosen; other tasks die instead.
- if `systemd-oomd` shows kills -> a userspace killer acted before the kernel; it is optional and its presence differs by family.
- if `memory.events` is missing -> the host mounts cgroup v1 (RHEL 8 default, v2 is opt-in with `systemd.unified_cgroup_hierarchy=1`); v1 file names are not covered here. RHEL 9 and SLES 15 default to v2; SLES 16 removed v1.

## Next
- memory-pressure-psi: memory stalls without kills
- slab-kernel-memory-growth: kernel memory grows
- kdump-enable-verify: arm capture before S6
- kernel-vmcore-open: analyze the dump

## Guardrails
- Keep `vm.panic_on_oom` at its default except for a human-approved capture window.
- Keep `oom_score_adj` unchanged; protecting one task moves the kill to another.

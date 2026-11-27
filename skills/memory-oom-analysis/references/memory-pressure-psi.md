---
id: memory-pressure-psi
title: Read memory pressure with PSI and reclaim counters
area: memory
symptoms: [host slow under memory load, thrashing, direct reclaim stalls, memory pressure without OOM]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: read-only
requires_root: false
vendor: none
verified: man
sources: [https://docs.kernel.org/accounting/psi.html, https://docs.kernel.org/admin-guide/kernel-parameters.html, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-tuning-memory.html, https://man7.org/linux/man-pages/man8/vmstat.8.html, https://docs.kernel.org/admin-guide/cgroup-v2.html]
updated: 2026-11-27
---

# Read memory pressure with PSI and reclaim counters

## When to use
The host or a service is slow under memory load and no OOM kill explains it. PSI (pressure stall information) reports how much time tasks spend stalled on memory.

## Check first

### S1 Read host-wide pressure
A missing file means PSI is disabled or unsupported. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/pressure/memory` | man |
| all | `cat /proc/pressure/cpu` | man |
| all | `cat /proc/pressure/io` | man |

### S2 Read one cgroup's pressure
`<CGROUP>` is a path under `/sys/fs/cgroup` (cgroup v2). Sources [S1] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.pressure` | man |

### S3 Read reclaim counters
Sources [S3] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/vmstat` | man |
| all | `vmstat 5 3` | man |

## Act
n/a

## Interpret
- if a `some` line is non-zero -> at least one task was stalled for that share of the window (`avg10`, `avg60`, `avg300` are percent over seconds).
- if the `full` line stays non-zero on memory -> all non-idle tasks stalled at once; this is thrashing.
- if `/proc/pressure/memory` is missing on sles -> PSI is built in but off by default; the boot parameter `psi=1` enables it and needs a reboot decided by a human.
- if it is missing on ubuntu or debian -> check the kernel is not booted with `psi=0`; PSI is on by default on the amd64 kernels checked.
- if it is missing on rhel -> default is unconfirmed; check `/proc/cmdline` for `psi=`.
- if `allocstall` or the `pgscan_direct` counters keep rising -> processes are stalling in direct reclaim, which is more serious than background reclaim (`kswapd` counters).
- if `pswpin` and `pswpout` climb together -> the host is swapping in both directions.
- if numbers look high but no threshold is documented -> report the values and trend; do not call them "bad" from a fixed number.

## Next
- oom-kill-analysis: kills or cgroup limits are involved
- slab-kernel-memory-growth: kernel memory is the consumer
- numa-memory-imbalance: one node is exhausted

## Guardrails
- Keep this runbook read-only; changing `vm.*` settings belongs to a human decision.
- Keep samples from at least two moments; one reading shows no trend.

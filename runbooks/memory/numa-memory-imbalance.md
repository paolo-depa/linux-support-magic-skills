---
id: numa-memory-imbalance
title: Find NUMA memory imbalance and remote-node allocation
area: memory
symptoms: [one NUMA node out of memory, high numa_miss, remote memory latency, uneven node memory usage]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: read-only
requires_root: false
vendor: none
verified: man
sources: [https://man7.org/linux/man-pages/man8/numactl.8.html, https://man7.org/linux/man-pages/man8/numastat.8.html, https://man7.org/linux/man-pages/man5/proc_pid_numa_maps.5.html, https://docs.kernel.org/admin-guide/sysctl/kernel.html, https://docs.kernel.org/admin-guide/sysctl/vm.html, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-tuning-numactl.html, https://packages.debian.org/bookworm/numactl]
updated: 2026-11-27
---

# Find NUMA memory imbalance and remote-node allocation

## When to use
A multi-socket host is slow, or one NUMA node has no free memory while another does. The tools come from the `numactl` package (name confirmed on Debian and Ubuntu; check the RHEL and SLES package name on the host).

## Check first

### S1 Show nodes, sizes and free memory
Sources [S1] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `numactl --hardware` | man |

### S2 Show per-node allocation counters
Counters include `numa_hit`, `numa_miss`, `numa_foreign`, `interleave_hit`, `local_node` and `other_node`. `<PID>` shows one process. Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `numastat` | man |
| all | `numastat -p <PID>` | man |

### S3 Show a process's per-mapping placement
Reading scans the whole address space and can be slow on a large process. Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/<PID>/numa_maps` | man |

### S4 Read the balancing and reclaim settings
Sources [S4] [S5] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl kernel.numa_balancing vm.zone_reclaim_mode` | man |
| all | `cat /sys/kernel/mm/transparent_hugepage/enabled` | man |

## Act
n/a

## Interpret
- if `numactl --hardware` shows one node nearly out of free memory while another has plenty -> the workload is bound or allocated unevenly; find which processes use that node with S2 and S3.
- if `numa_miss` and `other_node` rise on one node -> allocations spill to a remote node there.
- if a process has a `--membind` or cpuset policy -> its memory cannot move to the free node; the policy is the cause.
- if `kernel.numa_balancing` is 1 and static policies (numactl, taskset, cpusets) are already set -> SUSE recommends disabling balancing; that change is for a human.
- if `vm.zone_reclaim_mode` is non-zero -> a node may reclaim cache before using remote memory; the default 0 is right for file servers.
- if the active THP mode (bracketed in the file) is `always` -> huge-page compaction can add stalls; compare with the workload vendor's advice.

## Next
- memory-pressure-psi: stalls on memory
- oom-kill-analysis: a node-limited OOM

## Guardrails
- Keep sysctl changes out of this runbook; propose them to a human with the evidence.
- Keep readings from the same moment when comparing nodes.

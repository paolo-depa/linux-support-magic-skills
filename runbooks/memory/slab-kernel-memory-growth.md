---
id: slab-kernel-memory-growth
title: Investigate kernel memory growth in slab, page tables and stacks
area: memory
symptoms: [Slab growing, SUnreclaim high, kernel memory leak suspected, MemAvailable shrinking with no process using it]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: read-only
requires_root: true
vendor: none
verified: man
sources: [https://man7.org/linux/man-pages/man5/proc_meminfo.5.html, https://man7.org/linux/man-pages/man1/slabtop.1.html, https://man7.org/linux/man-pages/man5/slabinfo.5.html, https://man7.org/linux/man-pages/man8/vmstat.8.html, https://docs.kernel.org/admin-guide/cgroup-v2.html, https://docs.kernel.org/admin-guide/mm/slab.html, https://docs.kernel.org/mm/page_owner.html]
updated: 2026-11-27
---

# Investigate kernel memory growth in slab, page tables and stacks

## When to use
Free memory shrinks but no process accounts for it. Goal: find which kernel cache or structure grows. This runbook only observes; debug options need a reboot.

## Check first

### S1 Read the kernel memory fields
Compare `Slab`, `SReclaimable`, `SUnreclaim`, `KernelStack` and `PageTables`. `VmallocUsed` always reads 0 on modern kernels. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/meminfo` | man |
| all | `cat /proc/vmallocinfo` | man |

### S2 Find the biggest slab caches
Sources [S2] [S3] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `slabtop -o` | man |
| all | `cat /proc/slabinfo` | man |
| all | `vmstat -m` | man |

### S3 Read a cgroup's kernel memory
Keys: `slab_reclaimable`, `slab_unreclaimable`, `kernel_stack`, `pagetables`, `percpu`. `<CGROUP>` is a path under `/sys/fs/cgroup`. Sources [S5].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.stat` | man |

## Act
n/a

## Interpret
- if `SUnreclaim` grows and `SReclaimable` does not -> kernel allocations that cannot be reclaimed; take the top cache in `slabtop -o` and record it with two timestamps.
- if `dentry` and `*_inode_cache` dominate -> these are filesystem caches and are mostly reclaimable; check `SReclaimable` before calling it a leak.
- if `PageTables` grows -> many or very large address spaces; list the processes with the largest virtual memory.
- if `KernelStack` grows -> many threads; count threads per process.
- if the growth is in one cgroup's `slab_unreclaimable` -> look inside that service's workload.
- if you need to find who allocates -> debug options exist but each needs a reboot and slows the host: boot parameter `slub_debug` (user tracking, per slab name) on all targets, or `page_owner=on` where the kernel has it. Present these to a human; do not apply them.
- if you expect `kmemleak` -> the stock kernels checked for SLES 15 SP6, SP7, 16, Ubuntu 22.04, 24.04, Debian 12 and 13 do not build it; `/sys/kernel/debug/kmemleak` will be missing.
- if `/proc/slabinfo` is unreadable -> run as root.

## Next
- oom-kill-analysis: the growth ends in an OOM
- memory-pressure-psi: stalls accompany the growth
- kdump-enable-verify: a vmcore is needed to see the structure

## Guardrails
- Keep `vm.drop_caches` out of this runbook; it destroys the evidence and slows the host.
- Keep two timestamped readings of every counter you cite.

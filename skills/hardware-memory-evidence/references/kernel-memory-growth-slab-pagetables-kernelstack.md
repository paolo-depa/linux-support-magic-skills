---
id: kernel-memory-growth-slab-pagetables-kernelstack
title: Find which kernel memory account grows: slab, page tables or stacks
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [slabtop, vmstat]
artifacts: [kernel-log]
symptoms: [Slab growing, SUnreclaim high, kernel leak suspected, PageTables growing]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Find which kernel memory account grows: slab, page tables or stacks

## Summary
Kernel memory no user process owns often grows in slab, page tables or kernel stacks. `/proc/meminfo` splits it into named fields; two readings at different times show which account moves.

## Details
- `/proc/meminfo` reports `Slab`, `SReclaimable`, `SUnreclaim`, `KernelStack` and `PageTables` (host proc_meminfo(5)); the page says `VmallocUsed` is fixed at 0 since Linux 4.4, but the host kernel 7.3.5 shows a nonzero value; `/proc/vmallocinfo` lists the areas.
- `slabtop -o` prints the caches once, sorted by object count by default (host slabtop(1)); `/proc/slabinfo` is read as root and `vmstat -m` reads the same file (host slabinfo(5), vmstat(8)).
- A cgroup v2 `memory.stat` carries `slab_reclaimable`, `slab_unreclaimable`, `kernel_stack` and `pagetables`: in cached `mm/memcontrol.c` at v5.14 to v6.12, `pagetables` absent at v4.18, other bases not checked.
- if `SUnreclaim` rises between two timestamped readings while `SReclaimable` is flat -> caches the kernel does not reclaim; name the top cache in `slabtop -o`.
- if `PageTables` or `KernelStack` rises -> the growth sits in page tables or kernel stacks, not in slab (host proc_meminfo(5)); the owner is not shown here.

## Commands

`<CGROUP>` is a group path under the cgroup mount.

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/meminfo` | unverified |
| all | `cat /proc/vmallocinfo` | unverified |
| all | `slabtop -o` | unverified |
| all | `cat /proc/slabinfo` | unverified |
| all | `vmstat -m` | unverified |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.stat` | unverified |

## Pitfalls
- The slabtop `CACHE SIZE` column is an upper limit, not measured use (host slabtop(1)).
- Which cgroup hierarchy a release mounts by default is not checked.

## Related
- crash-inspect-memory-and-structs: read the same accounts in a dump
- kdump-capture-chain: capture a dump when the growth ends in a panic

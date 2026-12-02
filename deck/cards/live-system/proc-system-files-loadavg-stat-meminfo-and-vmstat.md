---
id: proc-system-files-loadavg-stat-meminfo-and-vmstat
title: Load, CPU time, memory and VM counters in the system /proc files
topic: live-system
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat, grep]
artifacts: [kernel-log]
symptoms: [fields of proc loadavg, meminfo available estimate, iowait not reliable]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Load, CPU time, memory and VM counters in the system /proc files

## Summary
`loadavg`, `stat`, `meminfo` and `vmstat` give load, CPU time, memory and VM counters; each has its own units.

## Details
- `/proc/loadavg` (host proc_loadavg(5)): 1, 5 and 15 minute averages of jobs in state R or D (run queue and disk I/O wait, so D counts); then runnable over existing entities; then the newest PID.
- `stat` (host proc_stat(5)): `cpu` and `cpuN` are time in USER_HZ; `iowait` (since Linux 2.5.41) is called not reliable: a task waits, not the CPU, and the value may decrease.
- `intr` counts interrupts since boot and `processes` forks since boot, so each is a total, not a rate; a rate needs two readings.
- `meminfo` (host proc_meminfo(5)): `Name: value unit` lines; `MemAvailable` (since Linux 3.14) estimates memory for new applications without swapping.
- `vmstat` (since Linux 2.6.0): lines such as `nr_dirty` and `pgmajfault`; some need a kernel option (host proc_vmstat(5)).
- `diskstats`: the page defers to a non-local kernel document; use `iostat -x` or `sar -d` columns (host proc_diskstats(5)).
- Evidence: one host (openSUSE Tumbleweed, man-pages 2026); families, releases and kernels not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/loadavg` | unverified |
| all | `grep MemAvailable /proc/meminfo` | unverified |
| all | `grep -e '^nr_dirty ' -e '^pgmajfault ' /proc/vmstat` | unverified |

## Pitfalls
- `MemAvailable` is an estimate, not a measured free amount (host proc_meminfo(5)).

## Related
- vmstat-columns-and-first-sample: the same counters from a tool
- mpstat-and-pidstat-per-cpu-and-per-task: per-CPU view
- kernel-memory-growth-slab-pagetables-kernelstack: slab fields
- sar-cpu-run-queue-memory-and-swap-reports: load and memory reports from a saved sar file
- proc-parsing-pitfalls-comm-counters-and-permissions: counters grow, read twice

---
id: vmstat-columns-and-first-sample
title: Read vmstat columns and skip the since-boot first sample
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [vmstat]
artifacts: [kernel-log]
symptoms: [what do r and b mean in vmstat, first vmstat line looks wrong, vmstat wa high]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read vmstat columns and skip the since-boot first sample

## Summary
vmstat prints six column groups in one header and one row per sample. In the first row the rate and CPU columns are averages since the last reboot unless it is suppressed.

## Details
- Groups are `procs`, `memory`, `swap`, `io`, `system`, `cpu` (host vmstat(8), procps 4.0.7).
- `r` runnable, running or waiting for run time; `b` blocked waiting for I/O to complete.
- `swpd` swap used, `free` idle memory, `buff` buffers, `cache` cache; these and `si` and `so` change unit with `-S <UNIT>`, where `<UNIT>` is `k`, `K`, `m` or `M`.
- `si` and `so` swap in and out per second; `bi` and `bo` KiB from and to a block device per second; `in` interrupts, `cs` context switches per second.
- `us`, `sy`, `id`, `wa`, `st` and `gu` are CPU percentages: `wa` waits for I/O, `st` is stolen by a VM, `gu` is guest time, present on procps 4.0.7 and not checked on older builds.
- if `wa` is high -> the kernel `iowait` behind it is called not reliable in proc_stat(5): a CPU does not wait for I/O, a task does.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `vmstat 1 5` | unverified |
| all | `vmstat -y 1 5` | unverified |
| all | `vmstat -w 1 5` | unverified |
| all | `vmstat -S m 1 5` | unverified |

## Pitfalls
- The first row averages since the last reboot for the swap, io, system and cpu groups, so a short spike is invisible there; `r`, `b` and the memory columns are instantaneous in every row; `-y` omits the first row (host vmstat(8)). `-S` does not change `bi` and `bo`, which stay KiB per second.
- Evidence: one host (openSUSE Tumbleweed, procps 4.0.7); other families and releases not checked.

## Related
- use-method-run-queue-and-saturation: when high load is I/O wait
- iostat-extended-columns-and-first-report: the device view behind `b`
- kernel-memory-growth-slab-pagetables-kernelstack: the `-m` slab mode

---
id: psi-some-and-full-pressure-files
title: Pressure stall files in /proc/pressure and in a control group
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat]
artifacts: [kernel-log]
symptoms: [some avg10 total=0, memory pressure, io.pressure]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Pressure stall files in /proc/pressure and in a control group

## Summary
Pressure stall information (PSI) is the kernel feature behind the files in `/proc/pressure` and the pressure files of a control group. Each file holds a `some` and a `full` line; the kernel's PSI document defines what they count.

## Details
- `/proc/pressure/cpu`, `/proc/pressure/memory`, `/proc/pressure/io` system-wide; `cpu.pressure`, `memory.pressure`, `io.pressure` in a control group (host sd_event_add_memory_pressure(3)). `<GROUP>` is such a group (path not checked).
- lines start with `some` or `full`, then `avg10= avg60= avg300= total=`. Checked on one host (openSUSE Tumbleweed, kernel 7.3.5): all three files had both.
- what `some` and `full` count, each `avg` span and the unit of `total`: meaning not checked; the kernel PSI document defines them.
- if cpu has no `full` line -> only `some` is reported for cpu there. The host systemd page says the system-level cpu file has only `some`, while the same kernel printed a cpu `full` line. Neither is universal.
- if `total` is unchanged between two reads -> the counter did not move in that window.
- if a file is missing -> the cause is not checked: the host has no `/proc/pressure/irq` while the other three exist; which release enables PSI is n/a: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/pressure/cpu` | unverified |
| all | `cat /proc/pressure/memory` | unverified |
| all | `cat /proc/pressure/io` | unverified |
| all | `cat /sys/fs/cgroup/<GROUP>/memory.pressure` | unverified |

## Pitfalls
- the control-group row assumes a cgroup v2 mount (the host `/sys/fs/cgroup` is `cgroup2fs`); a cgroup v1 layout is not checked.
- no threshold here, and no other family or release is checked; values vary with time, so quote the shape, not samples.

## Related
- numa-layout-numastat-and-numactl-views: which node memory came from
- oom-kill-log-lines-global-versus-cgroup: pressure that ends in a kill

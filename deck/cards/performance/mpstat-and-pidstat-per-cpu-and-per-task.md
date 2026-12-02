---
id: mpstat-and-pidstat-per-cpu-and-per-task
title: See per-CPU time and per-task wait and context switches
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [mpstat, pidstat]
artifacts: [kernel-log]
symptoms: [one CPU busy others idle, which process causes iowait, high context switch rate]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# See per-CPU time and per-task wait and context switches

## Summary
mpstat splits CPU time per processor; pidstat attributes CPU, waiting and switches to one task. Both default to since boot.

## Details
- mpstat without an interval reports since startup; an interval makes each report cover it (host mpstat(1), sysstat 12.8.1).
- Fields include `%usr`, `%nice`, `%sys`, `%iowait`, `%irq`, `%soft`, `%steal`, `%guest`, `%gnice` and `%idle` (host mpstat(1)).
- `%iowait` is idle time with a disk request outstanding; the kernel value behind it is called not reliable in proc_stat(5). `%steal` is involuntary wait while the hypervisor ran another vCPU.
- pidstat without an interval reports since startup too (pidstat(1)); `-p` picks one task, `-t` adds threads.
- In `-u`, `%wait` is CPU time spent waiting to run, not waiting for I/O.
- In `-w`, `cswch/s` counts voluntary switches made when a task blocks, `nvcswch/s` involuntary ones at time-slice end (pidstat(1)).
- `-d` adds per-task I/O: `kB_rd/s`, `kB_wr/s`, `kB_ccwr/s` and `iodelay`, block I/O delay in clock ticks including sync and swap-in waits; `-r` adds page faults and memory (host pidstat(1)).
- if `%wait` is high and `%usr` low -> runnable, not scheduled.

## Commands

`<PID>` is the process id.

| Family | Command | Verified |
| - | - | - |
| all | `mpstat 1 5` | unverified |
| all | `mpstat -P ALL 1 5` | unverified |
| all | `pidstat -u -p <PID> 1 5` | unverified |
| all | `pidstat -w -p <PID> 1 5` | unverified |
| all | `pidstat -d -p <PID> 1 5` | unverified |

## Pitfalls
- Evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); other families and releases not checked.

## Related
- use-method-run-queue-and-saturation: the run queue behind per-CPU wait
- iostat-extended-columns-and-first-report: device view when `%iowait` is high

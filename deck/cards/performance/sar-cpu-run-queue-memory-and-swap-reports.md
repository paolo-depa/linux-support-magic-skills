---
id: sar-cpu-run-queue-memory-and-swap-reports
title: sar CPU, run queue, memory and swap report columns
topic: performance
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [sar]
artifacts: [kernel-log]
symptoms: [run queue length in sar, sar memory columns, sar %commit above 100, which sar option shows swapping]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# sar CPU, run queue, memory and swap report columns

## Summary
`sar -u`, `-q LOAD`, `-r`, `-S`, `-W` and `-w` print one activity each from a data file; `-x` adds minimum and maximum values.

## Details
- `<FILE>` is a saved sysstat data file.
- `-u`: `%user %nice %system %iowait %steal %idle`; `-P ALL` adds a row per processor, offline ones are not displayed (host sar(1)).
- `-q LOAD`: `runq-sz` (tasks running or waiting for run time), `plist-sz`, `ldavg-1/5/15` and `blocked` (tasks waiting for I/O); the averages count R-state plus D-state tasks (host page).
- `-r`: `kbmemfree kbavail kbmemused %memused kbbuffers kbcached kbcommit %commit kbactive kbinact kbdirty kbshmem`; `kbmemused` is total minus `kbavail`, and `%commit` can pass 100 under overcommit (host page).
- `-S`: `kbswpfree kbswpused %swpused kbswpcad %swpcad`; `-W`: `pswpin/s pswpout/s`; `-w`: `proc/s cswch/s`.
- `-x` adds minimum and maximum values beside the average at the report end (sar(1); runs of `-u -x` and `-r -x` showed `Minimum:`, `Maximum:`, `Average:` rows; for `-u`, `Maximum:` equalled the largest interval row).
- if a maximum matters -> add `-x` and read `Maximum:`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sar -f <FILE> -u` | unverified |
| all | `sar -f <FILE> -P ALL -u` | unverified |
| all | `sar -f <FILE> -q LOAD` | unverified |
| all | `sar -f <FILE> -r` | unverified |
| all | `sar -f <FILE> -S` | unverified |
| all | `sar -f <FILE> -W` | unverified |
| all | `sar -f <FILE> -w` | unverified |
| all | `sar -f <FILE> -u -x` | unverified |

## Pitfalls
- Column names and evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); other versions, families and releases not checked.

## Related
- use-method-run-queue-and-saturation: run queue versus load
- iostat-extended-columns-and-first-report: device columns beside CPU rows
- mpstat-and-pidstat-per-cpu-and-per-task: live per-CPU rows
- vmstat-columns-and-first-sample: live `r`, `b`, `si`, `so`

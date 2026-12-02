---
id: perf-c2c-record-and-report-shared-cache-lines
title: Find shared cache-line contention with perf c2c
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [perf]
artifacts: [kernel-log]
symptoms: [perf c2c record, high HITM, RmtHitm, false sharing, perf c2c report]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Find shared cache-line contention with perf c2c

## Summary
`perf c2c` samples memory accesses and ranks cache lines by HITM count, its measure of cache-line contention. HITM is spelled "snoop hit modified" in the memory-sample flags of host perf_event_open(2).

## Details
- `record` samples into a data file and `report --stdio` reads it, sorting by total HITM accesses (host perf-c2c(1), perf 7.3.5); `LclHitm` and `RmtHitm` are separate local and remote counts (the page defines neither word), sorted with `-d lcl` or `-d rmt`.
- hardware: Intel, PowerPC, AMD via IBS (no Zen3), Arm64 SPE; support on this CPU or a VM is not checked.
- record options there: `-e -v -l -k -u`; after `--` come `perf record` options (the page's example is `-- -g -a`). `-a` and `-F` are `perf record` options (host perf-record(1): system-wide, sample frequency), not listed for c2c: unverified.
- `<COMMAND>` is the program to sample plus its arguments. `perf_event_paranoid` gates access and read 2 on one host (openSUSE Tumbleweed, perf 7.3.5); other families and releases are not checked.
- if every line shows HITM 0 -> no contended line was sampled, or the events did not record; read the record error text first (`-v` shows counter open errors).

## Commands
CONFIRM WITH HUMAN: `perf c2c record` samples memory events, adds sampling load (a too-high sample rate can hurt the machine, perf_event_open(2)) and writes a data file; bound the run.

| Family | Command | Verified |
| - | - | - |
| all | `perf c2c record -- <COMMAND>` | unverified |
| all | `perf c2c report --stdio` | unverified |

## Pitfalls
- report hides lines under its HITM percentage limit without `--show-all`; `-d peer` is peer snooping, separate from local and remote HITM; the default is `tot`, except Arm64 uses peer.

## Related
- numa-layout-numastat-and-numactl-views: per-node memory counters, a different question
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: probe latency, not sampling

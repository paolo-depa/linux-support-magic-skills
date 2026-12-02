---
id: bcc-tools-biolatency-runqlat-and-fs-slower-flags
title: BCC block, run-queue and filesystem latency tools
topic: performance
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [biolatency, runqlat, ext4slower, xfsslower]
artifacts: [kernel-log]
symptoms: [biolatency per disk, runqlat output, ext4slower 10, xfsslower]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# BCC block, run-queue and filesystem latency tools

## Summary
`biolatency` and `runqlat` print latency histograms; `ext4slower` and `xfsslower` print one line per slow file operation. All four trace kernel functions.

## Details
- `biolatency`: `-D` one histogram per disk, `-F` one per set of I/O flags, then `interval count`; the page says nothing of a read/write split for either.
- `runqlat`: `-P` per PID or `-p PID`, then `interval count`; it times a task's wait on a run queue.
- `ext4slower` (ext4) and `xfsslower` (XFS): `-p PID` and `min_ms`; one line per read, write, open or sync above it; default 10 ms, 0 prints all and is verbose.
- overhead, per page: `biolatency` should be negligible for most I/O rates (below 10k IOPS), test above; `runqlat` can matter when scheduler events are frequent; the slower tools can become costly on frequent cached reads and writes even when no slow line prints.
- `<PID>` is a process ID. Only root can run each; on one host (openSUSE Tumbleweed, bcc-tools 0.37.0) the tools sit in `/usr/share/bcc/tools/`, off PATH, with the python module in `python313-bcc`, and their pages sit in `/usr/share/bcc/man/man8`, unknown to `man`. Per-family names and paths: not checked.

## Commands
CONFIRM WITH HUMAN: each tool attaches eBPF probes and adds per-event cost; run a bounded interval and count.

| Family | Command | Verified |
| - | - | - |
| all | `biolatency -D 1 10` | unverified |
| all | `biolatency -F 1 10` | unverified |
| all | `runqlat 1 10` | unverified |
| all | `ext4slower 10` | unverified |
| all | `xfsslower -p <PID> 10` | unverified |

## Pitfalls
- `-D` is per disk, `-F` per set of flags: do not read `-D` as a read/write split. Each page says it needs updating if the traced kernel functions change.

## Related
- ebpf-tracing-overhead-and-measure-before-use: the cost of probes, before a run
- ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities: a tool refused to attach
- block-io-error-line-fields: slow I/O with an error line

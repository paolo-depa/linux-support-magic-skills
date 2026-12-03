---
id: perf-kfree-skb-tracing-drop-reasons-and-dropwatch
title: Trace packet drops with perf tracepoints and dropwatch
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [perf, dropwatch]
artifacts: [live]
symptoms: [kfree_skb, skb drop reason, dropwatch]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Trace packet drops with perf tracepoints and dropwatch

## Summary
When counters show drops but not where, perf can record a kernel tracepoint on all CPUs. The run adds load and writes a file, so a human decides.

## Details
- `perf list 'skb:*'` filters tracepoints by subsystem and event glob. On one host (openSUSE Tumbleweed, kernel 7.3.5) it printed nothing as uid 1000; tracepoints per family are not checked. `<TRACEPOINT>` is a name from that list.
- `perf record -a` records on all CPUs, `-e` picks the event; `perf script` reads `perf.data` by default.
- there `perf_event_paranoid` read 2 and `/sys/kernel/tracing/events/skb` gave `Permission denied` for uid 1000.
- `kfree_skb_reason` is in `net/core/dev.c` at v6.1, v6.4, v6.8 and v6.12, not at v4.18, v5.14 or v5.15; `SKB_DROP_REASON_CPU_BACKLOG` shows the same split. No boundary between tags is provable; vendor backports are not excluded. A reason field in the tracepoint is not checked.
- `dropwatch`: no page or binary here; its flag comes from a note. No symbol-to-cause table is given.

## Commands
`<COMMAND>` is the command `perf record` runs; pick a short one.
CONFIRM WITH HUMAN: `perf record` adds load on a busy host and writes `perf.data`.

| Family | Command | Verified |
| - | - | - |
| all | `perf list 'skb:*'` | unverified |
| all | `perf record -a -e <TRACEPOINT> <COMMAND>` | unverified |
| all | `perf script` | unverified |
| all | `dropwatch -l kas` | unverified |

## Related
- ebpf-tracing-overhead-and-measure-before-use: tracing cost
- ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities: privileges
- softnet-stat-per-cpu-drops-and-time-squeeze: per-CPU dropped counts to compare with the trace

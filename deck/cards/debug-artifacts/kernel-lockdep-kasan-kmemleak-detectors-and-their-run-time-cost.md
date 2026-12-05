---
id: kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost
title: Lockdep, KASAN and kmemleak detectors and their run-time cost
topic: debug-artifacts
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [lockdep, kasan, kmemleak]
artifacts: [kernel-log]
symptoms: [INFO: lockdep is turned off., BUG: KASAN, kmemleak scan stalls user tasks, how slow is KASAN]
verified: none
risk: read-only
updated: 2026-12-05
---

# Lockdep, KASAN and kmemleak detectors and their run-time cost

## Summary
PROVE_LOCKING (lockdep), generic KASAN and kmemleak need a kernel built with the option and a reboot into it. Costs are the kernel authors' words (Kconfig help, kernel documentation, 7.3.6-2 source tree on this host), not a measurement.

## Details
- lockdep: checking every lock event would make the system practically unusably slow, so each lock sequence is checked once. Percentage: not checked.
- if `INFO: lockdep is turned off.` -> lockdep turned itself off earlier: first reported locking bug (later ones are not reported) or a full table (`BUG: MAX_LOCKDEP_KEYS too low!`); other causes: not checked.
- generic KASAN: x86_64 supported; significant performance and memory overheads. Kconfig help: about 1/8th of memory at start, an overhead of about 50% for dynamic allocations, slowdown about x3.
- KASAN_INLINE is about x2 faster than KASAN_OUTLINE for some workloads; .text gets much bigger.
- kmemleak: a kernel thread scans every 10 minutes by default; leaks are listed in the debugfs file `/sys/kernel/debug/kmemleak`; adds overhead to memory allocations (no figure); a scan may be CPU intensive and stall user tasks at times.
- if a `BUG: KASAN:` report appears -> by default only the first bad access is reported.
- This host (kernel 7.3.6-2-default): `/proc/config.gz` has none of the three. Distro settings: n/a: not checked.

## Pitfalls
- Figures are for the 7.3.6-2 tree; other releases, backports: not checked.
- Writes to that kmemleak file change state: `off` is irreversible; `scan` starts a scan and `clear` clears the list.

## Related
- kernel-taint-flags-decode: taint letter
- ebpf-tracing-overhead-and-measure-before-use: eBPF cost
- kernel-config-debug-options-read-from-running-kernel-or-vmcore: the detector options
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality: lockdep and kmemleak select KALLSYMS

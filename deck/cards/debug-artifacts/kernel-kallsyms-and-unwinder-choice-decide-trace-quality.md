---
id: kernel-kallsyms-and-unwinder-choice-decide-trace-quality
title: Kallsyms and unwinder options decide kernel trace quality
topic: debug-artifacts
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [objtool]
artifacts: [live, kernel-log]
symptoms: [question mark before trace address, kallsyms all zero]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Kallsyms and unwinder options decide kernel trace quality

## Summary
KALLSYMS names symbols in traces; the x86 unwinder decides how a trace is built. Costs: Kconfig help, tree 7.3.6, not measured.

## Details
- KALLSYMS: symbolic oops and backtraces; bigger kernel; default y; prompt only with EXPERT.
- KALLSYMS_ALL: data symbols too (live patching, debuggers); help: maybe 300KiB, depends on config.
- LOCKDEP selects KALLSYMS and KALLSYMS_ALL; DEBUG_KMEMLEAK selects KALLSYMS.
- This host, uid 1000: `/proc/kallsyms` has 413306 symbols, all addresses zero; kptr_restrict is 1.
- Source, kallsyms_show_value() in tree 7.3.6 (other trees: not checked): an address shows with CAP_SYSLOG at kptr_restrict 0 or 1, at 0 also if perf_event_paranoid <= 1; at 2 never.
- The unwinder builds traces for panics, oopses, bugs, warnings, perf, `/proc/<pid>/stack`, livepatch, lockdep.
- ORC: x86_64 default (32-bit: frame pointer); reads objtool tables `.orc_unwind`, `.orc_unwind_ip`; reliable across interrupts; help: 5-10% faster than frame pointers, 2-4MB more memory.
- Frame pointer: help says text 3% larger, 5-10% slower; ORC document: 3.2%, 5-10% on some loads.
- Guess: needs EXPERT; prints every kernel text address it finds, some wrong; no runtime cost.
- if a trace line starts with `? ` -> unreliable address (x86 printer; all seven cached tags).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `head -2 /proc/kallsyms` | unverified |

## Pitfalls
- Unwinder and KALLSYMS_ALL of stock kernels: not checked.

## Related
- oops-address-to-source-line: address to line
- sysrq-dump-blocked-tasks-and-cpu-backtraces: traces
- kernel-config-debug-options-read-from-running-kernel-or-vmcore: the KALLSYMS options
- kernel-debug-info-dwarf-btf-options-and-what-btf-carries: ORC tables in a module
- kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: lockdep and kmemleak costs

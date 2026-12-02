---
id: rcu-stall-report-lines-decode
title: Decode RCU CPU stall warning report lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [rcu self-detected stall on CPU, detected stalls on CPUs/tasks, kthread starved for, ticks this GP]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Decode RCU CPU stall warning report lines

## Summary
An RCU stall warning is printed when a grace period is still running after the stall timeout (cached `check_cpu_stall`). It names the RCU instance, the CPUs involved and counters taken at the stall.

## Details
- headers: `INFO: <NAME> self-detected stall on CPU` and `INFO: <NAME> detected stalls on CPUs/tasks:`. `<NAME>` is a `%s` from `rcu_state.name` in the cached `kernel/rcu/tree_stall.h` at v5.14 to v6.12; no literal `rcu_sched` is in that file, and which header implies what is not checked.
- per-CPU line: `<CPU>-<FLAGS>: (<N> <TITLE>) idle=<IDLE> softirq=<A>/<B> fqs=<N>`; every `<..>` is a printed value, meaning not checked. The cached code sets `<TITLE>` to `ticks this GP` or to `GPs behind`. The self-detected block ends with `(t=<T> jiffies g=<G> q=<Q>)` at v5.14 (plus `ncpus=<K>` at v6.12); the other block has `(detected by <CPU>, t=...`.
- further lines in the same file: `kthread starved for <J> jiffies!`, `All QSes seen, last <NAME> kthread activity`, `Possible timer handling issue on cpu=<CPU>`, `INFO: Stall ended before state dump start`.
- meaning of every field: `not checked`. No stallwarn document is local, so a counter is data, not a cause.
- names: `rcu_cpu_stall_timeout`, `rcu_cpu_stall_suppress`, `panic_on_rcu_stall`; the cached v5.14 code clamps the timeout to 3 to 300 seconds.
- the `/sys/module/rcupdate/parameters` path is unverified.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "stall"` | unverified |

## Pitfalls
- v4.18 (RHEL 8 base) is not provable: its stall file is not cached.
- `Stall ended before state dump start` is not proof of harmlessness (meaning not checked).
- raising the timeout or suppressing the warning hides evidence; a panic-on-stall change needs kdump armed (see Related).

## Related
- soft-and-hard-lockup-report-lines-decode: lockups print alongside stalls
- kdump-capture-chain: arm capture before any panic-on-stall setting
- log-line-triage-by-context: stall lines next to other faults

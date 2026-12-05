---
id: kernel-lockdep-and-kmemleak-report-strings-and-table-limits
title: Lockdep and kmemleak report strings and lockdep table limits
topic: debug-artifacts
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [lockdep, kmemleak]
artifacts: [kernel-log]
symptoms: [BUG: MAX_LOCKDEP_KEYS too low!, possible circular locking dependency detected, new suspected memory leaks]
verified: unverified
risk: read-only
updated: 2026-12-05
---

# Lockdep and kmemleak report strings and lockdep table limits

## Summary
Lockdep reports the first locking bug it detects and then shuts up, so read the first lockdep report in the kernel log. Strings are from the 7.3.6-2 source tree on this host.

## Details
- lockdep: lib/debug_locks.c says the first detected bug is reported, later ones not. lockdep.c prints `INFO: lockdep is turned off.` when it dumps held locks while off.
- Headers: `WARNING: possible circular locking dependency detected`, `WARNING: possible recursive locking detected`, `WARNING: inconsistent lock state` then `inconsistent {%s} -> {%s} usage.` (`%s`: a state name filled in at run time).
- Table limits: `BUG: MAX_LOCKDEP_KEYS too low!`, plus ENTRIES and CHAINS forms (same file). The lockdep design document says `grep lock-classes /proc/lockdep_stats` shows classes in use and the maximum; `MAX_LOCKDEP_KEYS` is by default currently 8191.
- kmemleak: `<N> new suspected memory leaks (see /sys/kernel/debug/kmemleak)`; `<N>` is the new-suspect count.
- if the kmemleak file lists several objects -> its document says allocation order and the first may cause later ones reported as orphan; read the first entry first (inference).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep lock-classes /proc/lockdep_stats` | unverified |

## Pitfalls
- Older wording, the 8191 value, other kernels, options per family: not checked. `/proc/lockdep_stats` is absent on this host's 7.3.6-2-default.

## Related
- kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: options, cost
- kernel-taint-flags-decode: taint letters

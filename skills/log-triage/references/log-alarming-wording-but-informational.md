---
id: log-alarming-wording-but-informational
title: Alarming-sounding log lines that describe one process or the log itself
topic: system-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, dmesg]
artifacts: [kernel-log]
symptoms: [segfault at ip sp error, callbacks suppressed, is this log line harmless, kernel segfault but no oops, messages suppressed]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Alarming-sounding log lines that describe one process or the log itself

## Summary
Some lines use fault words but describe one process or the log's own bookkeeping, not a kernel failure. Sources: `arch/x86/mm/fault.c` (`fault.c`) and `lib/ratelimit.c` of the kernel at the seven cached tags v4.18 to v6.12; man pages of one host, not checked on every family. The segfault line has the same wording up to its error field on all seven tags; v6.1 and later append CPU text.

## Details
- `<COMM>[<PID>]: segfault at <ADDR> ip <IP> sp <SP> error <CODE>` is written when a user-mode fault ends in SIGSEGV for the process; fault.c says the kernel carries on.
- if the line stands alone, with no `BUG:` line and no `Call Trace` -> one application crashed; treat it first as a process-crash case.
- if `<PID>` is 1 -> fault.c prints it at emergency level, not info level; treat it as serious.
- if a `-p err` filter hides the line -> expected; any other pid is printed at info level.
- if a notice says a service's messages were dropped -> journald.conf(5): the limit is per service and the notice is about the log; the dropped lines are lost.
- `<FUNC>: <N> callbacks suppressed` is printed at warning level by lib/ratelimit.c when a rate-limit interval ends after calls were skipped; it reports skipped messages of that caller, not a fault. Audit and firmware notices: source not checked; classify with context.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "segfault at" --no-pager` | unverified |

## Pitfalls
- fault.c prints the line only if the signal is unhandled, the `show_unhandled_signals` switch is on (sysctl path not checked) and the rate limiter allows it; no line does not mean no crash.

## Related
- log-routine-looking-lines-that-are-faults: the reverse case
- log-line-triage-by-context: decide with repetition and neighbours
- log-gaps-from-rate-limits-and-ring-wrap: lines missing from the log

---
id: proc-pid-stat-and-status-fields-and-state
title: Field numbers in /proc/PID/stat and keys in /proc/PID/status
topic: live-system
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat]
artifacts: [kernel-log]
symptoms: [which field of proc stat is the state, where are the context switch counts, stat field numbers]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Field numbers in /proc/PID/stat and keys in /proc/PID/status

## Summary
`/proc/<PID>/stat` (`<PID>` is a process ID) is one line of fields; `/proc/<PID>/status` is labelled lines. Use `stat` for field numbers, `status` for named memory and switch counts.

## Details
- `<TID>` is a thread ID.
- `stat` (host proc_pid_stat(5)): `(1) pid`; `(2) comm` the executable name in parentheses, truncated at `TASK_COMM_LEN` (16); `(3) state`; `(22) starttime` the time after boot, in clock ticks since Linux 2.6 (divide by `sysconf(_SC_CLK_TCK)`).
- state letters: `R` running, `S` interruptible wait, `D` uninterruptible disk sleep, `Z` zombie, `T` stopped on a signal, `t` tracing stop from 2.6.33 onward, `I` idle from 4.14 onward (host proc_pid_stat(5)).
- `status` keys (host proc_pid_status(5)): `State` repeats the letter with a word, `Tgid`, `Pid` the thread ID, `Threads`, `VmRSS`, `voluntary_ctxt_switches`, `nonvoluntary_ctxt_switches`.
- `/proc/<PID>/task/<TID>/` holds the same files per thread (since Linux 2.6.0; host proc_pid_task(5)).
- Evidence: one host (openSUSE Tumbleweed, man-pages build of 2026); families, releases and kernels not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/self/stat` | unverified |
| all | `cat /proc/self/status` | unverified |

## Pitfalls
- `comm` can hold a space or `)`; splitting `stat` on spaces breaks (run here with comm `x y) z`; the page is silent).
- Field numbers count from 1; the page tags are the only version evidence.

## Related
- proc-pid-fd-limits-io-and-maps-files: per-process files
- proc-system-files-loadavg-stat-meminfo-and-vmstat: system files
- stuck-process-first-split-by-state-letter-and-syscall: the next step
- proc-parsing-pitfalls-comm-counters-and-permissions: parse `comm` safely

---
id: stuck-process-first-split-by-state-letter-and-syscall
title: Split a stuck process by its ps state letter and current syscall
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ps]
artifacts: [kernel-log]
symptoms: [process stuck in D state, ps state letters, which syscall is a process stuck in]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Split a stuck process by its ps state letter and current syscall

## Summary
Start with the `ps` state letter; it names the next card. Then `/proc/<PID>/syscall` names the call without a tracer.

## Details
- `<PID>` is a process ID; `<TID>` a thread ID.
- host ps(1): `D` uninterruptible sleep (usually I/O), `I` idle kernel thread, `R` running, `S` interruptible sleep, `T` job-control stop, `t` debugger stop, `Z` zombie.
- the `State:` line of `/proc/<PID>/status` repeats the letter with a word (`State: S (sleeping)`, host proc_pid_status(5)); `t` is a tracing stop from Linux 2.6.33, `I` idle from 4.14 (proc_pid_stat(5)).
- `/proc/<PID>/syscall` gives the number, arguments, stack pointer and program counter; `-1` means blocked outside a syscall, `running` means not blocked; it needs CONFIG_HAVE_ARCH_TRACEHOOK and a PTRACE_MODE_ATTACH_FSCREDS check (host proc_pid_syscall(5)).
- `ps -L` lists threads (LWP, NLWP), `ps -T` SPID; `/proc/<PID>/task/<TID>/` has per-thread files (host ps(1), proc_pid_task(5)).
- usual practice, not from a page: sample twice; a letter that persists suggests a real wait.
- `D` -> storage-wait card; `t` -> a tracer; `Z` -> an unreaped child; `R` -> CPU, not I/O.
- evidence: one host (openSUSE Tumbleweed, procps 4.0.7); families and releases not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `ps -eo pid,stat,comm` | unverified |
| all | `cat /proc/<PID>/status` | unverified |
| all | `cat /proc/<PID>/syscall` | unverified |
| all | `ps -L -p <PID>` | unverified |

## Pitfalls
- `W`/`X` are obsolete; kernels older than 4.14 have no `I` and are not checked.
- `stat` can append extra characters (`Ss`, `I<`); the first one is the state (host ps(1)).

## Related
- d-state-storage-wait-causes-and-first-evidence: when the letter is D
- strace-attach-to-a-live-process-limits-and-cost: calls over time
- hung-task-knobs-and-live-d-state-evidence: stack and wait-channel files
- use-method-run-queue-and-saturation: when the letter is R

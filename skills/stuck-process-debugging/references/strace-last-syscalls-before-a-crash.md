---
id: strace-last-syscalls-before-a-crash
title: Last syscalls before a crash in a saved strace trace
topic: process-core
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [strace]
artifacts: [log]
symptoms: [killed by SIGSEGV in strace, last syscall before the crash, strace of a segfaulting program]
verified: unverified
risk: intrusive
updated: 2026-12-01
lab_record: [20261210-4a82e1c3, 20261210-74c352ee, 20261210-ad160348]
---

# Last syscalls before a crash in a saved strace trace

## Summary
Read a saved trace from its end: the closing line gives the exit status or the signal, and the lines above it the program's last calls. A new capture writes files and slows the program.

## Details
- `<TRACE>` is the saved trace; `<PREFIX>` the capture file name; `<PID>` a process ID; `<SUMMARY_FILE>` the file `-o` writes to; `<PROG> <ARGS>` the program and arguments.
- a killed process ends with `+++ killed by SIGSEGV (core dumped) +++`; a fault in user code is no syscall: its signal line follows the last call.
- if the last calls include a failed `openat` -> a missing file may be the cause, but normal runs also show failures (one host: `/etc/ld.so.preload`).
- if the signal line carries `si_code=SEGV_MAPERR` -> no mapping at the fault address in `si_addr`.
- if a closing line is `+++ exited with 0 +++` -> that process ended normally; with `-ff` read every file.
- `-c` counts calls, time and errors per syscall (aggregate totals under `-f`) and cannot be combined with `-ff`.
- on capture `-ff` follows forks and writes one file per process (`<PREFIX>.<PID>`), `-tt` adds time stamps, `-y` descriptor paths.
- if the trace was taken with `-p <PID>` on a multi-threaded process -> other threads are missing unless `-f` was used.
- attaching to a live service is intrusive: ptrace(2) lists permission checks, strace(1): a traced process runs slower.

## Commands

CONFIRM WITH HUMAN: a capture starts `<PROG>` again, writes `<PREFIX>.<PID>` files and slows the traced program.

| Family | Command | Verified |
| - | - | - |
| all | `tail -n 30 <TRACE>` | lab |
| all | `strace -c -o <SUMMARY_FILE> <PROG> <ARGS>` | unverified |
| all | `strace -ff -o <PREFIX> -tt -y <PROG> <ARGS>` | unverified |

## Pitfalls
- Shapes are from strace 7.3 on one host; per-family version and build options not checked.

## Related
- strace-output-line-formats: line shapes
- segfault-line-fields-and-visibility: kernel line, same fault

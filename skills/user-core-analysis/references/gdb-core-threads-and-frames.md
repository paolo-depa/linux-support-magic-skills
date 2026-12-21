---
id: gdb-core-threads-and-frames
title: Walk threads and frames in a core with gdb
topic: process-core
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb]
artifacts: [core, binary]
symptoms: [info threads in a core, thread apply all bt, which thread crashed, No frame at level 1, bt full locals]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Walk threads and frames in a core with gdb

## Summary
A multithreaded core holds one register set per thread, and only one thread took the signal. gdb numbers the threads, prints a stack for each and selects a frame so its arguments and locals can be read.

## Details
- Quoted output: one host, gdb 17.2, a two-thread test; `<BIN>` is the executable and `<CORE>` the core file.
- `info threads` prints a row per thread with `Id` (gdb's number), `Target Id` (shows `LWP <TID>`, the kernel thread id) and the stopped frame; `*` marks the current thread.
- The `Id` is not the LWP: on the test the faulting thread was thread 2 while the program ran and Id 1 in the core.
- `<N>` is a thread ID in `thread <N>`, which selects that thread, and a frame level in `frame <N>` (`0` is innermost).
- `thread apply all bt` prints every thread under a `Thread <N> (...)` header that repeats its LWP.
- `info frame` prints the level, `rip`, saved `rip`, and where arguments and locals sit.
- `bt full` (or `bt -full`) adds each frame's locals.
- if `frame <N>` answers `No frame at level <N>.` -> the stack is shorter; `bt` shows its depth. gdb's help says the backtrace ends at `main` unless `set backtrace past-main on`; with that set the test showed `__libc_start_call_main` after `main`.
- if frames show `??` -> the library for those addresses is not loaded here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb> info threads` | unverified |
| all | `gdb> thread apply all bt` | unverified |
| all | `gdb> thread <N>` | unverified |
| all | `gdb> frame <N>` | unverified |
| all | `gdb> info frame` | unverified |
| all | `gdb -batch -ex 'thread apply all bt' <BIN> <CORE>` | unverified |

## Pitfalls
- With a library not found, gdb 17.2 showed `??` frames, ending in one test with `Backtrace stopped: frame did not save the PC` and in another with odd addresses and `0x0`.

## Related
- gdb-open-a-core-and-read-the-crash-frame: the opening lines and the innermost frame
- gdb-core-missing-libraries-and-sysroot: frames with no names

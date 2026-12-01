---
id: valgrind-memcheck-report-decode
title: Read a valgrind memcheck report - invalid access, bad free, leak
topic: process-core
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [valgrind]
artifacts: [log, binary]
symptoms: [Invalid read of size 8, Invalid free() / delete / delete[] / realloc(), definitely lost in loss record, Conditional jump or move depends on uninitialised value]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# Read a valgrind memcheck report - invalid access, bad free, leak

## Summary
Memcheck runs a program under its own allocator and reports each bad access, bad free and uninitialised use with a header, stack and block; it needs the engineer's own reproducer.

## Details
- Lines are from valgrind 3.27.1, one host, prefixed `==<PID>==`; family versions: not checked.
- A report opens with a header such as `Invalid read of size 1`, `Invalid free() / delete / delete[] / realloc()` or `Conditional jump or move depends on uninitialised value(s)`, then `at` frames.
- The block lines follow: `Address 0x4a9b088 is 8 bytes after a block of size 64 alloc'd` (read past the end; `inside` for a live block) gives the offset, `Block was alloc'd at` the allocation stack; for a released block the line ends `free'd`.
- `40 bytes in 1 blocks are definitely lost in loss record 1 of 1` is a leak, printed with `--leak-check=full`; `--show-leak-kinds` picks the kinds shown.
- `--track-origins=yes` adds `Uninitialised value was created by a heap allocation` and its stack.
- if the header names `Invalid free()` -> the free call is the defect (a second free, or a pointer not at a block start), not a freed read.
- `--error-exitcode=<N>` sets the exit status when errors were found (9 in the test, also for a leak alone with `--leak-check=full`).

## Commands

CONFIRM WITH HUMAN: this runs `<BIN>` with its own inputs and side effects; never a customer binary on a production host.

`<BIN>` is the executable built with debug info.

| Family | Command | Verified |
| - | - | - |
| all | `valgrind -q --leak-check=full --track-origins=yes --error-exitcode=9 ./<BIN>` | unverified |

## Pitfalls
- The layout is version specific; family versions, package names and presence: not checked.
- Memcheck slows the program; not measured.

## Related
- glibc-malloc-abort-messages-decode: the allocator aborts before any report
- asan-report-decode: the compiler-side alternative to memcheck

---
id: glibc-malloc-abort-messages-decode
title: Decode a glibc allocator abort message
topic: process-core
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, strings]
artifacts: [log, binary]
symptoms: [free(): double free detected in tcache 2, malloc(): corrupted top size, munmap_chunk(): invalid pointer, free(): invalid pointer]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Decode a glibc allocator abort message

## Summary
When glibc's allocator finds its bookkeeping inconsistent it prints one line and kills the process with `SIGABRT`, often shown as `Aborted (core dumped)`. The line names the call that noticed the damage, which can be later than the cause.

## Details
- Messages came from glibc 2.44, one host; other versions and families: not checked.
- `free(): double free detected in tcache 2` after a second `free()` of one pointer.
- `free(): invalid pointer` after `free()` of a pointer 8 bytes inside a block (16 bytes inside gave `free(): invalid size`).
- `free()` of a stack buffer gave different lines by build and contents: `munmap_chunk(): invalid pointer`, `double free or corruption (out)`, `free(): invalid size`. The line alone does not name the cause.
- `malloc(): corrupted top size` after a write past the last heap block.
- Under gdb the double free stopped on `SIGABRT` in `__pthread_kill_implementation`, then `raise`, `abort`, `__libc_message_impl.cold`, `malloc_printerr`, `tcache_double_free_verify`, `main`.
- if the message names `free` -> an earlier write, second free or bad pointer is the cause; this call reported it.
- if the message names `malloc` -> an earlier write ran past a block or over bookkeeping.
- `MALLOC_CHECK_=3` left the double-free text unchanged here (`M_CHECK_ACTION`, mallopt(3)).

## Commands

`<LIBC>` is the C library, `/lib64/libc.so.6` here; other layouts not checked. It holds 24 such messages here; filter for `free():`, `malloc():`, `munmap_chunk():` or `realloc():`. Listed does not mean printed.

| Family | Command | Verified |
| - | - | - |
| all | `strings -a <LIBC>` | unverified |

## Pitfalls
- The host's mallopt(3) shows a line beginning `*** glibc detected ***`; these runs printed no such prefix: do not search for it alone.

## Related
- valgrind-memcheck-report-decode: same defect, with a report
- asan-report-decode: same defect, after a rebuild
- gdb-open-a-core-and-read-the-crash-frame: read the core

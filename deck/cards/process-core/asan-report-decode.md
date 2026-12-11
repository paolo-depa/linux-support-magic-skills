---
id: asan-report-decode
title: Read an AddressSanitizer report - error kind, access and block stacks
topic: process-core
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [gcc]
artifacts: [log, binary, build]
symptoms: [ERROR: AddressSanitizer: heap-use-after-free, heap-buffer-overflow on address, attempting double-free on]
verified: unverified
risk: intrusive
updated: 2026-12-01
lab_record: [20261211-1f2b40b7, 20261211-24a7adb6, 20261211-5a752cd7]
---

# Read an AddressSanitizer report - error kind, access and block stacks

## Summary
AddressSanitizer is compiled in (a rebuild) and checks each memory access; a report names the error kind, access stack and the block's allocation and free stacks.

## Details
- Lines from gcc 16.2.1 and its libasan, one host; other runtimes, families: not checked.
- The header is `ERROR: AddressSanitizer: <KIND> on address <ADDR> at pc ...` for `heap-use-after-free` and `heap-buffer-overflow`, then an access line like `READ of size 1 at <ADDR> thread T0` or `WRITE`.
- A double free printed `attempting double-free on <ADDR> in thread T0:`, no access line.
- The block line was `is located 0 bytes inside of 64-byte region` (use after free, double free) or `is located 6 bytes after 64-byte region` (overflow). Stacks: `freed by thread T0 here:`, `previously allocated by thread T0 here:`; an overflow had only `allocated by thread T0 here:`.
- The last line is `SUMMARY: AddressSanitizer: heap-use-after-free /path/uaf.c:3 in main`; without `-g` it showed binary and hex offset.
- A failing run exited with status 1; `ASAN_OPTIONS=help=1` lists runtime flags like `halt_on_error`, `log_path`.
- if the kind is `heap-buffer-overflow` -> the access line gives READ or WRITE, the block line the distance past the end.

## Commands

`<SRC>` is the reproducer source, `<BIN>` the executable.

CONFIRM WITH HUMAN: this builds and runs `<SRC>` with its own side effects; never a customer binary on a production host.

| Family | Command | Verified |
| - | - | - |
| all | `gcc -g -O0 -fsanitize=address -o <BIN> <SRC>` | unverified |
| all | `./<BIN>` | lab |

## Pitfalls
- gcc(1): `-fsanitize=address` cannot be combined with `-fsanitize=thread`; use `-g`, and `-O0`, `-O1` or `-Og` for accurate stacks; ASLR can be disabled with `setarch` and `-R`.

## Related
- valgrind-memcheck-report-decode: same defect, no rebuild
- glibc-malloc-abort-messages-decode: the allocator's own report

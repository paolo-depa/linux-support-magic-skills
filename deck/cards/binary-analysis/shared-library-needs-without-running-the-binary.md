---
id: shared-library-needs-without-running-the-binary
title: List a binary's shared library needs without running it
topic: binary-analysis
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, objdump, ldd]
artifacts: [binary]
symptoms: [what libraries does this binary need, libfoo.so not found, is it safe to run ldd, readelf -d NEEDED]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# List a binary's shared library needs without running it

## Summary
A dynamically linked binary `<FILE>` records its library names in its dynamic section. readelf -d and objdump -p print them without running the file; ldd resolves them to paths and may execute the binary.

## Details
- `readelf -d <FILE>` lists the `NEEDED` entries as `Shared library: [<NAME>]`: names only, not the paths they resolve to.
- `objdump -p <FILE>` printed the same names as `readelf -d` on a host test PIE. ldd(1) calls the objdump form the safer alternative, but it lists direct dependencies only, while ldd shows the whole tree.
- `ldd <FILE>` asks the dynamic linker to resolve each name and prints a path and load address, or `not found`.
- if a library is absent on the analysis host -> readelf -d still lists its name and ldd prints `not found` (host run).
- if a `NEEDED` name contains a slash -> ld.so(8) takes it as a relative or absolute path.
- for a plain name ld.so(8) searches DT_RPATH (when there is no DT_RUNPATH), then LD_LIBRARY_PATH, DT_RUNPATH, `/etc/ld.so.cache`, the default directories; LD_LIBRARY_PATH is ignored in secure-execution mode.
- ldd(1) Security: if the program names another ELF interpreter, some ldd versions answer by running it.

## Commands
CONFIRM WITH HUMAN: ldd may execute the program it is given; use it only on binaries you trust.

| Family | Command | Verified |
| - | - | - |
| all | `readelf -d <FILE>` | man |
| all | `objdump -p <FILE>` | unverified |
| all | `ldd <FILE>` | unverified |

## Pitfalls
- Never run ldd on a customer or untrusted binary; readelf -d and objdump -p need no execution.
- A listed name does not prove that it resolves: a missing soname link or a different path shows only in the loader output.
- The paths ldd prints belong to the analysis host, not to the machine that produced the crash.

## Related
- elf-headers-and-notes-with-readelf: the INTERP segment
- segfault-ip-to-library-offset: which library a runtime address falls in

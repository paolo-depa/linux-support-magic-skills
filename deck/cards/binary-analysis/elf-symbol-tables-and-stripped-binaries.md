---
id: elf-symbol-tables-and-stripped-binaries
title: Symbol tables, nm and what a stripped binary still holds
topic: binary-analysis
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [nm, strip, addr2line, file, readelf]
artifacts: [binary]
symptoms: [nm says no symbols, binary is stripped, no function names in backtrace, which symbols survive strip]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# Symbol tables, nm and what a stripped binary still holds

## Summary
ELF files can hold `.symtab`, the full symbol table, and `.dynsym`, the minimal one the dynamic linker needs. `strip` removes the first, so `nm` finds nothing though the program still runs.

## Details
- `<FILE>` is the binary, `<ADDR>` an address inside it, `<COPY>` a copy for stripping. elf(5): `.symtab` is the complete table, `.dynsym` a minimal set for dynamic linking.
- `nm <FILE>` reads the normal table; on a stripped file, C or C++, it printed `nm: <FILE>: no symbols` (host, binutils 2.47).
- `nm -D` reads the dynamic symbols, so imported and exported names still appear after a strip; `-n` sorts by address, `--defined-only` drops undefined entries, `-C` demangles C++ names (host runs).
- `file <FILE>` says `stripped` or `not stripped`; `readelf -S -W` shows the sections themselves. `addr2line -f -e <FILE> <ADDR>` gives the function name and `file:line`; the line needs `-g` debug info (a build without it printed `main` and `??:?`), and a fully stripped copy printed `??` and `??:0`.

## Commands
CONFIRM WITH HUMAN: strip rewrites the file named in its arguments in place and the symbols cannot be recovered from it; work on a copy.

| Family | Command | Verified |
| - | - | - |
| all | `file <FILE>` | unverified |
| all | `nm <FILE>` | unverified |
| all | `nm -D <FILE>` | unverified |
| all | `nm -C -n --defined-only <FILE>` | unverified |
| all | `addr2line -f -e <FILE> <ADDR>` | unverified |
| all | `cp <FILE> <COPY>` | unverified |
| all | `strip <COPY>` | unverified |

## Pitfalls
- strip(1) modifies the files given on its command line and writes no copy, so a loop over originals destroys them.
- GNU nm `-D` means `--dynamic`, not `--defined-only`; on this host `nm` printed `no symbols` yet exited 0, so the status is no test.

## Related
- elf-headers-and-notes-with-readelf: the header, sections and notes
- segfault-ip-to-library-offset: address to function with symbols

---
id: elf-headers-and-notes-with-readelf
title: Reading ELF headers, segments, sections and notes with readelf
topic: binary-analysis
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf]
artifacts: [binary, core]
symptoms: [is this binary PIE, readelf program headers, core file notes, which sections does this binary have]
verified: man
risk: read-only
updated: 2026-12-01
---

# Reading ELF headers, segments, sections and notes with readelf

## Summary
readelf prints an ELF file's header, segments, sections and notes from the file alone. It runs nothing and needs none of its libraries.

## Details
- `<FILE>` is an ELF path; `<CORE>` a process core file.
- `-h` prints the header; `Type` is `EXEC`, `DYN` or `CORE`. `DYN` is a PIE or a shared library. A host run printed `DYN (Position-Independent Executable file)` (flag `FLAGS_1 Flags: PIE` in `-d`) and `DYN (Shared object file)`; an `INTERP` segment does not tell them apart (the host's `libc.so.6` has one, a static-pie has none).
- `-l -W` prints the program headers: `LOAD` with Offset, VirtAddr, FileSiz, MemSiz (a MemSiz above FileSiz is zero-filled, elf(5)), `INTERP` with the interpreter path, `NOTE`, `DYNAMIC`.
- `-S -W` prints the section headers (such as `.text`, `.bss`, `.symtab`, `.dynsym`); `-d` the dynamic section (`NEEDED` entries name libraries).
- `-n` prints notes: in a binary `.note.gnu.build-id` (`NT_GNU_BUILD_ID`) and `NT_GNU_ABI_TAG`; in a core `NT_PRSTATUS`, `NT_FPREGSET`, `NT_SIGINFO`, `NT_AUXV`, `NT_FILE` (from a gdb-made core on the host).
- if a core has `NT_FILE` -> it lists mapped paths with address ranges and page offsets.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -h <FILE>` | man |
| all | `readelf -l -W <FILE>` | man |
| all | `readelf -S -W <FILE>` | man |
| all | `readelf -n <CORE>` | man |
| all | `readelf -d <FILE>` | man |

## Pitfalls
- `DYN` alone does not separate a PIE from a library; read the printed label. Other readelf versions' labels: not checked.
- The `-n` help line says "core notes" in the cached almalinux_10 image and "contents of note sections" in debian_13 and SLE BCI 15.6; effect of the older wording: not checked.

## Related
- elf-symbol-tables-and-stripped-binaries: the symbol sections and stripping
- shared-library-needs-without-running-the-binary: the dynamic section
- vmcoreinfo-note-contents: a note inside a kernel dump

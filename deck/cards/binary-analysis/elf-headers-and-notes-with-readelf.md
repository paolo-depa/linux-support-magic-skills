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
updated: 2026-12-15
lab_record: [20261215-29906cec, 20261215-3dbb7cbd, 20261215-6f2d5f9f, 20261215-7a408b49, 20261215-928f829d, 20261215-96e631c9, 20261215-ba561692, 20261215-bd38a851, 20261215-cf0c7204]
---

# Reading ELF headers, segments, sections and notes with readelf

## Summary
readelf prints an ELF file's header, segments, sections and notes from the file alone. It runs nothing.

## Details
- `<FILE>` is an ELF path; `<CORE>` a process core file.
- `-h` prints the header; `Type` is `EXEC`, `DYN` or `CORE`. `DYN` is a PIE or a shared library. An `INTERP` segment does not tell them apart: the host's `libc.so.6` has one, a static-pie none.
- `-l -W` prints the program headers: `LOAD` with Offset, VirtAddr, FileSiz, MemSiz (a MemSiz above FileSiz is zero-filled, elf(5)), `INTERP` with the interpreter path, `NOTE`, `DYNAMIC`.
- `-S -W` prints the section headers; `-d` the dynamic section (`NEEDED` entries name libraries).
- `-n` prints notes: in a binary `.note.gnu.build-id` (`NT_GNU_BUILD_ID`) and `NT_GNU_ABI_TAG`; in a core `NT_PRSTATUS`, `NT_SIGINFO`, `NT_AUXV`, `NT_FILE`, plus `NT_FPREGSET` in a gdb-made core and `NT_PRPSINFO` in the first five of a kernel-written core (four lab guests).
- if a core has `NT_FILE` -> it lists mapped paths with address ranges and page offsets.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -h <FILE>` | lab |
| all | `readelf -l -W <FILE>` | lab |
| all | `readelf -S -W <FILE>` | man |
| all | `readelf -n <CORE>` | lab |
| all | `readelf -d <FILE>` | man |

## Pitfalls
- `DYN` alone does not separate a PIE from a library; read the label. A PIE printed `DYN (Position-Independent Executable file)` on a host (`-d` flag `FLAGS_1 Flags: PIE`), Debian 13, SLES 15 SP7 and SLES 16, but `DYN (Shared object file)`, a library's label, on AlmaLinux 9 (binutils 2.35.2).

## Related
- elf-symbol-tables-and-stripped-binaries: the symbol sections and stripping
- shared-library-needs-without-running-the-binary: the dynamic section

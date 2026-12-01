---
id: segfault-ip-to-library-offset
title: Map the ip of a kernel segfault line to a library offset and symbol
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, addr2line, gdb]
artifacts: [kernel-log, binary, core]
symptoms: [segfault at ip in libc.so.6, ip to library offset, which function crashed from segfault line]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Map the ip of a kernel segfault line to a library offset and symbol

## Summary
The `ip <IP>` of a segfault line is an absolute address; with address-space randomization on it differs between runs. To name the function, turn it into an address inside the library file `<LIB>`, the file named after ` in `.

## Details
- `<PID>` is the number in brackets in the line, `<IP>` the hex after `ip`. The numbers after ` in <LIB>` come from print_vma_addr, not cached, not checked.
- step 1 (unverified): in `/proc/<PID>/maps` of the crashing run, take the line whose range holds `<IP>`; `<FILEOFF>` = `<IP>` minus range start plus that line's offset column.
- step 2 (unverified): in the program headers of `<LIB>` find the LOAD row whose Offset to Offset plus FileSiz holds `<FILEOFF>`; `<LIBADDR>` = `<FILEOFF>` minus Offset plus VirtAddr. If they are equal, `<LIBADDR>` is `<FILEOFF>`.
- if only the log line exists -> the maps are gone; a core of that run holds the mappings (unchecked how to read them).
- if the range has inode 0 and no path -> no library file backs `<IP>` (maps documents inode 0 as no backing file).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/<PID>/maps` | unverified |
| all | `readelf -l -W <LIB>` | man |
| all | `addr2line -f -e <LIB> <LIBADDR>` | unverified |
| all | `gdb -batch -ex "info symbol <LIBADDR>" <LIB>` | unverified |

## Pitfalls
- Subtracting the start of the executable mapping alone is wrong when its offset column is not 0.
- `<LIB>` on disk must be the build that ran; a library updated since gives wrong names.
- addr2line gives file and line only with debug info; on a stripped test library it still named an exported function and printed `??` for a hidden one. The gdb lookup finds only global or static symbols the file still holds.

## Related
- segfault-line-fields-and-visibility: the fields of the line
- oops-address-to-source-line: the same mapping for a kernel func+offset

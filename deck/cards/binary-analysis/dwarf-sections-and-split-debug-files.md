---
id: dwarf-sections-and-split-debug-files
title: DWARF sections and how debug info is split from a binary
topic: binary-analysis
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, objcopy, gdb]
artifacts: [binary, debuginfo]
symptoms: [no debugging symbols found, gnu_debuglink, source file not found in gdb]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# DWARF sections and how debug info is split from a binary

## Summary
DWARF debug data lives in `.debug_*` sections of an ELF file. A split build moves them to a separate file; the stripped binary keeps a `.gnu_debuglink` section naming that file and its checksum.

## Details
- Evidence: gcc 16.2, binutils 2.47, gdb 17.2 on one openSUSE Tumbleweed host; other families and releases: not checked.
- `<BIN>` is the binary, `<DEBUGFILE>` the separate debug file.
- A `-g` build had `.debug_info`, `.debug_line` and `.debug_str`; `strip` or `strip --strip-debug` left none. In the `--only-keep-debug` file `.text` was NOBITS (header kept, no contents); it leaves `<BIN>` unchanged.
- `.gnu_debuglink` holds a file name without folders plus a CRC of the debug file (gdb.info).
- gcc 16.2 wrote DWARF 5 by default and `-gdwarf-4` version 4; one binary held both. The gcc man page says DWARF 5 needs GDB 8.0 or newer.
- if `readelf -S -W` shows no `.debug_info` and no `.gnu_debuglink` -> the binary names no debug file; try the build-id route.
- if gdb prints `(No debugging symbols found in <BIN>)` -> it found no debug file by link or build-id; on the host a link file next to `<BIN>` was found.
- if gdb prints `No such file or directory` for a source line -> `set substitute-path <OLD> <NEW>` maps the `DW_AT_comp_dir` folder to the real source folder (worked on the host).

CONFIRM WITH HUMAN: the `objcopy` rows write a file or change `<BIN>` in place; run them on a copy.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -S -W <BIN>` | man |
| all | `readelf --debug-dump=info --debug-dump=no-follow-links <BIN>` | man |
| all | `readelf --string-dump=.gnu_debuglink <BIN>` | man |
| all | `objcopy --only-keep-debug <BIN> <DEBUGFILE>` | unverified |
| all | `objcopy --add-gnu-debuglink=<DEBUGFILE> <BIN>` | unverified |

## Related
- build-id-links-binary-core-and-debug-file: matching the debug file to the binary
- debuginfod-urls-make-analysis-tools-contact-servers: readelf may query servers

---
id: build-id-links-binary-core-and-debug-file
title: Build-id ties a binary, a core and its separate debug file together
topic: debug-artifacts
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, file, eu-unstrip, gdb, ld]
artifacts: [binary, core, debuginfo]
symptoms: [no debugging symbols found, which debug file matches this binary, CRC mismatch]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Build-id ties a binary, a core and its separate debug file together

## Summary
A build-id is a note the linker can write into an ELF file. The binary, its stripped copy and its `--only-keep-debug` debug file showed one value on the test host; `eu-unstrip` lists one per core module.

## Details
- Evidence: one openSUSE Tumbleweed host (readelf 2.47, gdb 17.2, elfutils 0.196), not a supported family. AlmaLinux 10 readelf help words `-n` as core notes only; its effect on a binary there: not checked.
- `<BIN>` is an executable or library, `<CORE>` a core file, `<NN>` the first two hex digits of the build-id, `<REST>` the rest, `<DEBUGDIR>` a debug dir.
- gdb 17.2 tries `<DEBUGDIR>/.build-id/<NN>/<REST>.debug`, then the debug-link name beside the binary, in `.debug`, then under `<DEBUGDIR>`. This host: `/usr/lib/debug`.
- ld(1): `--build-id` asks for the note; styles sha1 (used when none is named), md5, xx, uuid (random) or a chosen hex string; not a content checksum. Plain `ld` wrote none here; `gcc` added it.
- if two files show one build-id -> both derive from one link (strip keeps the id). A chosen or random id proves nothing.
- if `readelf -n` shows no `NT_GNU_BUILD_ID` -> the link wrote none; use the debug link.
- if gdb warns `(CRC mismatch)` about a `.debug` file -> it differs from the debug link's checksum; gdb skipped it.
- if `eu-unstrip -n --core` prints `<ID>@0x<ADDR>` -> the id is before `@`; in the debug file column `-` means none found, `.` the file holds the debug data.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -n <BIN>` | unverified |
| all | `file <BIN>` | unverified |
| all | `eu-unstrip -n --core <CORE>` | unverified |
| all | `gdb -nx -batch -ex "show debug-file-directory"` | unverified |

## Related
- symbols-must-match-the-dump: the kernel side of the rule
- debuginfod-lookup-by-build-id: fetching by build-id
- debuginfod-urls-make-analysis-tools-contact-servers: eu-unstrip and gdb may query servers

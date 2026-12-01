---
id: oops-saved-log-decode-script
title: Symbolize a saved oops log with decode_stacktrace.sh
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [decode_stacktrace.sh, decodecode, gdb, addr2line]
artifacts: [kernel-log, vmlinux, debuginfo]
symptoms: [decode_stacktrace.sh, translate call trace to file and line, Code line disassemble, vmlinux image for release not found]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Symbolize a saved oops log with decode_stacktrace.sh

## Summary
The kernel script `scripts/decode_stacktrace.sh` adds file and line to each `func+off/size` entry of an oops read on standard input, and disassembles the `Code:` line with the sibling `decodecode` script.

## Details
- `<OOPS_FILE>` saved oops text; `<VMLINUX>` matching vmlinux with debug info; `<RELEASE>` release in the oops header; `<BASE_PATH>` source tree; `<KERNEL_SRC>` tree with the script.
- up to kernel 5.4 (RHEL 8's 4.18 copy) two arguments are required, `<VMLINUX> <BASE_PATH>`; from 5.9 one argument and `-r <RELEASE>` are enough.
- `-r` checks `/boot` and `/usr/lib/debug/boot` for `vmlinux-<RELEASE>` or its `.debug` twin, and `/lib/modules/<RELEASE>` and `build/` for `vmlinux`.
- if it reports `vmlinux image for release <RELEASE> is not found` (5.9 to 7.0) -> on RHEL it is in `/usr/lib/debug/lib/modules/<RELEASE>/`, which `-r` misses; pass `<VMLINUX>`.
- up to 7.0 offsets are decoded as printed; from 7.1 one byte is subtracted by default (not at offset 0) and `-R` keeps the printed address.
- module entries need the `.ko` with debug info; 6.12 warns when it has none or is missing, 4.18 leaves the line unchanged.
- 4.18 calls `nm`, `grep`, `awk`, `addr2line`, `head`; 6.12 calls `nm`, `awk`, `addr2line`, `readelf`, and `gdb` only for the release without `-r`.
- `decodecode` sits beside the script; what it needs (`as`, `objdump`) is unverified.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `<KERNEL_SRC>/scripts/decode_stacktrace.sh <VMLINUX> < <OOPS_FILE>` | unverified |
| all | `<KERNEL_SRC>/scripts/decode_stacktrace.sh <VMLINUX> <BASE_PATH> < <OOPS_FILE>` | unverified |
| all | `<KERNEL_SRC>/scripts/decode_stacktrace.sh -r <RELEASE> < <OOPS_FILE>` | unverified |

## Pitfalls
- Copy both scripts from the source tree of the logged kernel.

## Related
- oops-address-to-source-line: the same mapping for one address

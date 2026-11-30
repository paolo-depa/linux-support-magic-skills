---
id: oops-saved-log-decode-script
title: Symbolize a saved oops log with decode_stacktrace.sh
topic: kernel-evidence
kind: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [decode_stacktrace.sh, decodecode, gdb, addr2line]
artifacts: [kernel-log, vmlinux, debuginfo]
signals: [decode_stacktrace.sh, translate call trace to file and line, Code line disassemble, vmlinux image for release not found]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://raw.githubusercontent.com/torvalds/linux/master/scripts/decode_stacktrace.sh]
---

# Symbolize a saved oops log with decode_stacktrace.sh

## Summary
The kernel script `scripts/decode_stacktrace.sh` reads oops text on standard input and rewrites each `func+off/size` entry with file and line. It also disassembles the `Code:` line through the sibling script `decodecode`. It works on a saved log, so no live host is needed.

## Details
- `<OOPS_FILE>` is the saved oops text.
- `<VMLINUX>` is the vmlinux file with debug info for the crashed build. `<RELEASE>` is the kernel release string from the oops header.
- With `-r <RELEASE>` it searches `/boot`, `/usr/lib/debug/boot` and `/lib/modules/<RELEASE>` for the vmlinux.
- if it says the vmlinux image for the release is not found -> the debug package is missing or elsewhere; pass `<VMLINUX>` instead.
- Module entries need the `.ko` with debug info; the script warns when it has none.
- if a line stays unchanged -> that address did not resolve; the debug info does not match.
- It moves each call-trace address back one byte to land on the call. Option `-R` keeps the address as printed.
- It needs `nm`, `addr2line`, `readelf` and `awk`, plus `gdb` for module lookups. It finds `decodecode` in its own directory, so keep the two scripts together.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `<KERNEL_SRC>/scripts/decode_stacktrace.sh <VMLINUX> < <OOPS_FILE>` | unverified |
| all | `<KERNEL_SRC>/scripts/decode_stacktrace.sh -r <RELEASE> < <OOPS_FILE>` | unverified |
| all | `<KERNEL_SRC>/scripts/decodecode < <OOPS_FILE>` | unverified |

## Pitfalls
- Both scripts are in the kernel source tree; copy them from the matching major version.
- Families install the debug file under different names; if `-r` fails, find it with the package manager.

## Related
- oops-address-to-source-line: the same mapping for one address

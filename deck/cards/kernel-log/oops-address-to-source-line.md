---
id: oops-address-to-source-line
title: Turn an oops function offset into a source line
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [faddr2line, gdb, addr2line, readelf]
artifacts: [kernel-log, vmlinux, debuginfo]
symptoms: [RIP func+0x offset, Call Trace, BUG unable to handle page fault, which line crashed]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Turn an oops function offset into a source line

## Summary
An oops prints the faulting place as `RIP: <segment>:<FUNC>+<OFF>/<SIZE>`, and each call-trace entry repeats it. With the vmlinux of the exact build each pair maps to a file and line, which usually names the failing statement.

## Details
- `<FUNC>`, `<OFF>`, `<SIZE>` are the symbol, its hexadecimal offset and the function size after the slash; `<VMLINUX>` the vmlinux with DWARF for that release and build; `<KERNEL_SRC>` the kernel source tree.
- faddr2line takes `<FUNC>+<OFF>/<SIZE>` directly, so KASLR does not matter; the size picks between symbols that share a name.
- if an entry is a module (symbol in brackets) -> use its `.ko` with debug info; unverified on 4.18 and 5.14, 6.12 passes `--section` to addr2line.
- the 4.18 and 5.14 scripts need `awk`, `readelf`, `addr2line`, `size`, `nm`; 6.12 needs `awk`, `readelf`, `addr2line` plus `grep`, `sed`, `sort`.
- if the `Code:` line is needed -> the byte in angle brackets is the faulting one.
- Call-trace addresses are return addresses, the instruction after the call; a line from the exact offset can point one statement past the call.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `<KERNEL_SRC>/scripts/faddr2line <VMLINUX> <FUNC>+<OFF>/<SIZE>` | unverified |
| all | `gdb -batch -ex "list *(<FUNC>+<OFF>)" <VMLINUX>` | unverified |

## Pitfalls
- Fault headline changed at 5.2, not 5.14; `BUG: unable to handle kernel paging request at` and `BUG: unable to handle kernel NULL pointer dereference at` became `BUG: unable to handle page fault for address:` and `BUG: kernel NULL pointer dereference, address:`. Source: arch/x86/mm/fault.c at tags v5.1 and v5.2.
- `faddr2line` ships only in the kernel source tree; use the copy of the kernel's major version. A vmlinux of another build gives plausible but wrong lines, so compare release string and build-id.

## Related
- oops-saved-log-decode-script: symbolizes a whole saved log in one run

---
id: oops-address-to-source-line
title: Turn an oops function offset into a source line
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [faddr2line, gdb, addr2line]
artifacts: [kernel-log, vmlinux, debuginfo]
symptoms: [RIP func+0x offset, Call Trace, BUG unable to handle kernel paging request, which line crashed]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/bug-hunting.html, https://raw.githubusercontent.com/torvalds/linux/master/scripts/faddr2line]
---

# Turn an oops function offset into a source line

## Summary
An oops prints the faulting place as `RIP: <segment>:<FUNC>+<OFF>/<SIZE>` and a call trace of the same form. With the vmlinux file of the exact crashed build, each pair maps to a source file and line, which usually names the failing statement.

## Details
- `<FUNC>` is the symbol, `<OFF>` the hexadecimal offset, `<SIZE>` the hexadecimal function size printed after the slash.
- `<VMLINUX>` is the vmlinux file with DWARF info for the same release and build as the crash.
- faddr2line takes `<FUNC>+<OFF>/<SIZE>` directly, so KASLR does not matter. The size after the slash picks between symbols that share a name.
- if an entry belongs to a module (a name in square brackets) -> use that module's `.ko` file with debug info instead of vmlinux.
- if the `Code:` line is needed -> a byte in angle brackets is the faulting instruction.
- Call-trace addresses are return addresses, the instruction after the call. A line found from the exact offset can point one statement past the call.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `<KERNEL_SRC>/scripts/faddr2line <VMLINUX> <FUNC>+<OFF>/<SIZE>` | unverified |
| all | `gdb -batch -ex "list *(<FUNC>+<OFF>)" <VMLINUX>` | unverified |

## Pitfalls
- The headline changed in 5.14: 4.18 prints `unable to handle kernel paging request`, later kernels `unable to handle page fault for address`.
- `<KERNEL_SRC>/scripts/faddr2line` comes from the kernel source tree, not from every distro package; fetch the copy that matches the kernel's major version.
- A vmlinux of a different build gives plausible but wrong lines. Compare the release string and build-id first.

## Related
- oops-saved-log-decode-script: symbolizes a whole saved log in one run

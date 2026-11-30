---
id: crash-disassemble-and-symbols
title: Disassemble a crash address and resolve a symbol
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash, objdump]
artifacts: [vmcore, vmlinux]
symptoms: [what instruction faulted, disassemble a function in the dump, symbol not found in crash, which function is at this address]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Disassemble a crash address and resolve a symbol

## Summary
When a stack frame or a fault address is ambiguous, the instruction and the symbol table settle it. crash disassembles from the vmlinux the session already loaded, so the addresses match the dump.

## Details
- `<ADDR>` is an address or a register value from the dump; `<SYM>` is a symbol name.
- `dis -l <SYM>` disassembles a symbol and interleaves source lines when the debuginfo has them.
- `dis -r <ADDR>` disassembles backwards from an address, which is useful when the fault is mid-function.
- `sym <ADDR>` or `sym <SYM>` resolves one name or address; `sym -l` lists the symbol table.
- `sym -q <SYM>` searches for symbols matching a pattern when the exact name is unknown.
- if `dis` reports no source lines -> the vmlinux has symbols but no DWARF for that file; the assembly is still valid.
- if the faulting instruction is a memory access -> the fault is about the address it touches, not the opcode.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> dis -l <SYM>` | unverified |
| all | `crash> dis -r <ADDR>` | unverified |
| all | `crash> sym <ADDR>` | unverified |
| all | `crash> sym -q <SYM>` | unverified |
| all | `crash> sym -l` | unverified |

## Pitfalls
- Symbol names in a distro kernel are not the upstream names; a missing symbol can be a backport rename, not a wrong dump.
- Disassembly from a stale vmlinux looks right and is wrong; check the build-id first.

## Related
- symbols-must-match-the-dump: the check that comes before any disassembly
- crash-inspect-memory-and-structs: reading the data the instruction touched

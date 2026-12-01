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
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Disassemble a crash address and resolve a symbol

## Summary
An ambiguous stack frame or fault address is settled by the instruction and the symbol table. crash takes the instruction bytes from the dump and the names, function bounds and line numbers from the vmlinux the session loaded.

## Details
- `<ADDR>` is an address or register value from the dump; `<SYM>` is a symbol name; `<STRING>` is part of a name.
- `dis -l <SYM>` adds file and line number markers to a disassembly; `dis -s <ADDR>` also lists the source text when the source tree is on the machine.
- `dis -r <ADDR>` prints the function from its start up to and including that address, so the faulting instruction is the last line.
- `sym <ADDR>` or `sym <SYM>` resolves one name or address; `sym -l` prints the whole, very long, table, so redirect it to a file.
- `sym -q <STRING>` lists every symbol whose name contains the string.
- if `dis` reports no source lines -> the vmlinux has no line data for that file, or the line table lacks the function; the assembly is still valid.
- if the faulting instruction is a memory access -> the fault is about the address it touches, not the opcode.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> dis -l <SYM>` | unverified |
| all | `crash> dis -s <ADDR>` | unverified |
| all | `crash> dis -r <ADDR>` | unverified |
| all | `crash> sym <ADDR>` | unverified |
| all | `crash> sym -q <STRING>` | unverified |
| all | `crash> sym -l` | unverified |

## Pitfalls
- Symbol names in a distro kernel are not the upstream names; a missing symbol can be a backport rename, not a wrong dump.
- With a wrong vmlinux the instruction bytes are still the real ones from the dump, but the names and offsets beside them are wrong; check the symbols match first.

## Related
- symbols-must-match-the-dump: the check that comes before any disassembly
- crash-inspect-memory-and-structs: reading the data the instruction touched

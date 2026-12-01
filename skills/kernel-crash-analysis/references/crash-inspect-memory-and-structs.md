---
id: crash-inspect-memory-and-structs
title: Read kernel memory and structures in crash
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore]
symptoms: [inspect a struct in the dump, read raw memory at an address, who owns this pointer, page struct state]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read kernel memory and structures in crash

## Summary
A stack frame names a function; the next question is what structure it used. crash reads typed structures, raw memory and page information from the dump, which confirms or drops a corruption theory.

## Details
- `<TYPE>` is a kernel type such as `task_struct`; `<ADDR>` and `<SYM>` are an address and a symbol name; `<COUNT>` is a number of words; `<PID>` is a task id; `<HEXFLAGS>` is a hex flags value.
- `struct <TYPE> <ADDR>` prints the structure, decoded by type; `-o` adds member offsets.
- `rd -s <ADDR> <COUNT>` prints COUNT words and writes a symbol name beside values that point into kernel text or data.
- `rd -a <SYM>` prints the text stored at that symbol and stops at the first non-printable byte, for example `rd -a linux_banner`.
- `kmem -p <ADDR>` prints one page line: page address, physical address, mapping, index, count and flags; `kmem -g <HEXFLAGS>` decodes flags.
- `vm -p <PID>` maps that task's pages to physical addresses, or the current context's without a PID.
- if an address is in a module -> load its debug data with `mod -S` before trusting a type; raw reads work without it.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> struct <TYPE> <ADDR>` | unverified |
| all | `crash> rd -s <ADDR> <COUNT>` | unverified |
| all | `crash> rd -a <SYM>` | unverified |
| all | `crash> kmem -p <ADDR>` | unverified |
| all | `crash> vm -p <PID>` | unverified |
| all | `crash> mod -S` | unverified |

## Pitfalls
- A structure that prints with impossible values is more often a wrong address or wrong symbols than a corrupted field.
- Never run `kmem -p` without an address on a large dump: it walks every page. Give the page or address you care about, or redirect the output to a file and search it.

## Related
- symbols-must-match-the-dump: the first thing to rule out
- crash-disassemble-and-symbols: when the stack frame is not enough

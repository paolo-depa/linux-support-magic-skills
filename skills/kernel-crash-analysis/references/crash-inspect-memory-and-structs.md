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
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read kernel memory and structures in crash

## Summary
Once a stack names a function, the next question is what the structure it used contained. crash reads typed structures, raw memory and page information from the dump, which is how a theory about a corrupted field is confirmed or dropped.

## Details
- `<TYPE>` is a kernel type such as `task_struct`; `<ADDR>` is an address from a stack, a register or a symbol.
- `struct <TYPE> <ADDR>` prints the structure with every field, decoded by type.
- `rd -s <ADDR>` reads memory and marks strings; `rd -a <SYM>` prints a symbol as text, useful for a banner string.
- `kmem -p` prints the page structure for physical memory, which shows flags such as a poisoned or slab page.
- `vm -p` walks a task's virtual memory, mapping virtual addresses to physical pages.
- if a pointer looks plausible but the structure is nonsense -> the pointer is stale or the symbols are wrong; check the symbols before believing corruption.
- if an address is in a module -> the module's own debuginfo is needed for types; without it crash still reads raw memory.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> struct <TYPE> <ADDR>` | unverified |
| all | `crash> rd -s <ADDR>` | unverified |
| all | `crash> rd -a <SYM>` | unverified |
| all | `crash> kmem -p` | unverified |
| all | `crash> vm -p` | unverified |

## Pitfalls
- A structure that prints with impossible values is more often a wrong address or wrong symbols than a corrupted field.
- `kmem -p` output is huge; filter it with a supplied utility rather than reading it whole.

## Related
- symbols-must-match-the-dump: the first thing to rule out
- crash-disassemble-and-symbols: when the stack frame is not enough

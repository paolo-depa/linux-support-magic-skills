---
id: x86-fault-to-signal-and-si-code
title: Which x86 fault gave this signal, si_code and si_addr
topic: process-core
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb]
artifacts: [core, source]
symptoms: [SIGSEGV si_code 1 or 2, SIGILL after ud2, SIGSEGV si_code 128 si_addr 0, SIGBUS BUS_ADRERR]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Which x86 fault gave this signal, si_code and si_addr

## Summary
On x86_64 a user-mode fault becomes a signal whose `si_code` and `si_addr` name the kind of fault. Read them from the core before disassembling; the siginfo card lists the codes.

## Details
- Evidence: fault.c and traps.c cached at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 (base tags; distros backport); my own programs under gdb 17.2, one Tumbleweed host. `<BIN>` made `<CORE>`; `<ADDR>` is `si_addr`, `<PC>` the faulting instruction.
- if SIGSEGV with SEGV_MAPERR -> no mapping holds `<ADDR>` or it is in the kernel half. Seen: NULL plus 0x18 gave 0x18; a call through pointer 0x10 gave 0x10, also `<PC>`; 0xffff888000000000 gave that.
- if SIGSEGV with SEGV_ACCERR -> the mapping forbids the access; seen: write to a string literal.
- if SIGBUS with BUS_ADRERR -> valid mapping, page unavailable. Seen: read of a file mapping past end of file.
- if SIGFPE with FPE_INTDIV -> divide error; seen `<ADDR>` = the `idiv`.
- if SIGILL with ILL_ILLOPN -> invalid opcode; seen `<ADDR>` = the `ud2`. Not ILL_ILLOPC: traps.c has ILL_ILLOPN at all seven tags; ILL_ILLOPC only from v6.1, extended-state permission path.
- if SIGSEGV with `si_code` 128 and `<ADDR>` 0 -> a general protection fault, not a page fault; seen: pointer 0x0123456789abcdef, `hlt`. traps.c sets no code for it or `int3`; 128 is host-seen only.
- if SIGTRAP with 128 -> seen for `int3`: `<ADDR>` 0, `rip` after it.
- if `si_code` is 0 or below -> no fault, `si_addr` meaningless (seen: kill 0, raise -6, sigqueue -1).
- from source, not run: SEGV_PKUERR (protection key), BUS_MCEERR_AR (memory error), BUS_ADRALN (alignment check).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb -batch -ex 'p $_siginfo' -ex 'x/i $pc' <BIN> <CORE>` | unverified |

## Pitfalls
- A general protection fault hides the pointer: derive it from the registers the instruction at `<PC>` uses.

## Related
- siginfo-si-code-names-and-values: names and values
- x86-user-trap-lines-ip-sp-error: trap name to signal in the log

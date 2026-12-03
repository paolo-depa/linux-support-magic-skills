---
id: x86-64-registers-and-calling-convention
title: x86-64 argument and return registers as seen in gcc output and a core
topic: binary-analysis
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [gcc, objdump, gdb]
artifacts: [binary, core]
symptoms: [which register holds the first argument, where is the 7th argument, callee-saved registers, red zone]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# x86-64 argument and return registers as seen in gcc output and a core

## Summary
This card records what one compiler did, not what the System V x86-64 ABI document says; that document was not read. Confirm each point in the listing of the binary you debug.

## Details
- Evidence: gcc 16.2.1 `-O0` and `-O1`, gdb 17.2, one host, own test programs; elsewhere: not checked.
- a function with seven integer arguments read the first six from rdi, rsi, rdx, rcx, r8, r9, the seventh from 16(%rbp) (`-O0`) or 8(%rsp) (`-O1`). With `break *<FUNC>` (first instruction; `<FUNC>` is a function name) it was at `x/gx $rsp+8`; plain `break` stops after the prologue, where it was `$rsp+16`. The result was left in rax.
- a function that kept a value across calls (`-O1`) pushed rbx on entry and popped it before returning.
- a leaf function stored locals at -40(%rbp) without lowering rsp: memory below rsp can hold live data. Size of that area: not checked.
- `-O0` code copied each argument register to a stack slot (`mov %rdi,-0x8(%rbp)`), then loaded values into rax and rdx. if the crash is in such code -> argument registers may be overwritten; read the slot named in the listing, for example `x/gx $rbp-0x8`.
- `-O1`: in a crashing store `mov %rsi,(%rdi)` rdi and rsi still held both arguments.
- registers of outer frames: not checked.

## Commands

`<SRC>` is your own test source, without `.c`, `<ASM>` the output file, `<BIN>` an executable, `<CORE>` its core. Never run a customer's crashed program.

| Family | Command | Verified |
| - | - | - |
| all | `gcc -S -O0 -o <ASM> <SRC>.c` | unverified |
| all | `objdump -d <BIN>` | unverified |
| all | `gdb --batch --nx -ex "info registers" <BIN> <CORE>` | unverified |

## Pitfalls
- Floating-point and structure arguments, stack alignment: not checked.

## Related
- faulting-instruction-to-fault-address: use the registers to compute the fault address
- x86-64-syscall-registers-at-a-crash: the kernel interface uses other registers

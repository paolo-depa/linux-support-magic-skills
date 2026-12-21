---
id: faulting-instruction-to-fault-address
title: Compute the fault address from the faulting x86-64 instruction in a core
topic: binary-analysis
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb]
artifacts: [core, binary]
symptoms: [which pointer was bad, segfault at address 0x18, si_addr does not match]
verified: lab
risk: read-only
updated: 2026-12-15
lab_record: [20261215-059db92e, 20261215-06c92277, 20261215-3890a79d, 20261215-5c0dd817, 20261215-9e3af713, 20261215-c404d91e, 20261215-d7696b2b, 20261215-f6802139, 20261215-f96ae2b9]
---

# Compute the fault address from the faulting x86-64 instruction in a core

## Summary
In a SIGSEGV core, the instruction at `$pc` in frame 0 and the registers give the address the CPU tried to use. Comparing it with `si_addr` shows whether that instruction faulted.

## Details
- Evidence: gdb 17.2, gcc 16.2.1, one host. gdb defaults to AT&T syntax.
- `disp(base,index,scale)` (Intel `[base+index*scale+disp]`) is base + index * scale + disp. Seen: `movq $0x1,0x10(%rdi,%rsi,8)`, rdi 0, rsi 3: 0x28 = `si_addr`.
- if the result equals `si_addr` and `si_code` is 1 or 2 -> that instruction faulted; its base register held the bad pointer.
- if `si_code` is 128 (`SI_KERNEL`), `si_addr` is 0 and the result is not 0 -> seen for the non-canonical 0x4000000000000008 and a misaligned `movaps`. traps.c (v4.18, v6.12) makes a user-mode general protection fault SIGSEGV; why 128: not checked.
- if `si_code` is -6 (`SI_TKILL`) -> seen after `raise(SIGSEGV)`: `$pc` in libc, `si_addr` garbage; a process sent it.
- if the instruction has no memory operand -> `hlt` gave `si_code` 128, `si_addr` 0; a NULL function pointer call gave `$pc` 0, `x/i $pc` failed, `si_code` 1, the return address at `$rsp`.

## Commands

`<BIN>` is the executable, `<CORE>` its core, `<REG>` a register in the operand. Never run a customer's crashed program.

| Family | Command | Verified |
| - | - | - |
| all | `gdb --batch --nx -ex 'x/i $pc' -ex 'info registers <REG>' <BIN> <CORE>` | lab |
| all | `gdb --batch --nx -ex 'p $_siginfo.si_code' -ex 'p $_siginfo._sifields._sigfault.si_addr' <BIN> <CORE>` | lab |
| all | `gdb --batch --nx -ex 'set disassembly-flavor intel' -ex 'x/i $pc' <BIN> <CORE>` | lab |

## Pitfalls
- `frame 1` showed `$pc` after the call: use frame 0.

## Related
- x86-user-trap-lines-ip-sp-error: faults without an address

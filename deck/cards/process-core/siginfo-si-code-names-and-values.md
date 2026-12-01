---
id: siginfo-si-code-names-and-values
title: Signal record of a core - si_code names, values and si_addr
topic: process-core
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb]
artifacts: [core]
symptoms: [p $_siginfo, si_code SEGV_MAPERR, si_code 128 SI_KERNEL, si_code -6 SI_TKILL]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Signal record of a core - si_code names, values and si_addr

## Summary
A core can hold the fatal signal's siginfo (NT_SIGINFO note; kernel-written core not checked). `si_code` says who sent it and why; `si_addr` says where, for fault signals.

## Details
- Evidence: gdb 17.2, my own programs, one Tumbleweed host, its `siginfo.h`, sigaction(2). Reproduced: SEGV 1 and 2, BUS_ADRERR, ILL_ILLOPN, FPE_INTDIV; other values are header text only.
- `<BIN>` is the executable, `<CORE>` its core. `si_code` 0 or below: a process sent it; above 0: the kernel.
- sender codes: SI_USER 0 (kill), SI_QUEUE -1, SI_TIMER -2, SI_TKILL -6 (tkill or tgkill; seen from raise), SI_KERNEL 128 (kernel).
- SIGSEGV: SEGV_MAPERR 1 no mapping, SEGV_ACCERR 2 permission, SEGV_PKUERR 4 pkey.
- SIGBUS: BUS_ADRALN 1, BUS_ADRERR 2, BUS_OBJERR 3, BUS_MCEERR_AR 4, BUS_MCEERR_AO 5.
- SIGILL: ILL_ILLOPC 1, ILL_ILLOPN 2, ILL_ILLADR 3, ILL_ILLTRP 4, ILL_PRVOPC 5, ILL_PRVREG 6, ILL_COPROC 7, ILL_BADSTK 8.
- SIGFPE: FPE_INTDIV 1, FPE_INTOVF 2, FPE_FLTDIV 3, FPE_FLTOVF 4, FPE_FLTUND 5, FPE_FLTRES 6, FPE_FLTINV 7, FPE_FLTSUB 8.
- SIGTRAP: TRAP_BRKPT 1, TRAP_TRACE 2, TRAP_HWBKPT 4; seen: `int3` gave 128.
- sigaction(2): `si_addr` of SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGTRAP is the fault address; BUGS says the kernel does not always fill it. Seen: SIGILL, SIGFPE the instruction; SIGSEGV, SIGBUS the data or fetch address; 0 with `si_code` 128.
- `p $_siginfo` prints every union view: `_sigfault` for faults, `_kill` for senders.
- if `si_code` is 0 or below -> `si_addr` is no address: `si_pid` and `si_uid` sit on the same bytes. Seen (kill, raise, sigqueue): 0x3e80004b63c = uid 1000 (0x3e8) high, pid 0x4b63c low.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb -batch -ex 'p $_siginfo' <BIN> <CORE>` | unverified |

## Pitfalls
- Use single quotes: in double quotes the shell empties `$_siginfo`.
- The header lists other architectures' codes; sigaction(2) gives kernel versions.

## Related
- x86-fault-to-signal-and-si-code: which x86 fault gives which code

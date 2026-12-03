---
id: x86-64-syscall-registers-at-a-crash
title: x86-64 system call registers when a process stopped inside a syscall
topic: binary-analysis
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, grep]
artifacts: [core, binary]
symptoms: [which syscall was the process in, rax orig_rax, rax 0xffffffffffffffda, syscall number in a core]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# x86-64 system call registers when a process stopped inside a syscall

## Summary
A system call uses other registers than a function call. In a core just after a `syscall` instruction, the registers name the call and its arguments.

## Details
- syscall(2) table (man-pages 2026-02-02), x86-64: instruction `syscall`; number in eax; result in rax; arguments rdi, rsi, rdx, r10, r8, r9. The fourth is r10, not rcx.
- intro(2): most system calls return a negative error number; the C library makes it -1 plus errno. Seen: `write` to descriptor -1 left rax -9, errno 9 (`Bad file descriptor`).
- Seen in gdb 17.2: `orig_rax` was the call number (1 for write); a SIGSEGV core had -1; at a `catch syscall` entry stop rax was -38 (-ENOSYS, ptrace(2)).
- Own test, kernel 7.3.5: rcx 0x1111 and r11 0x2222 set before an inline `syscall` came back as the next instruction's address (equal to rip) and as 0x206 or 0x202. syscall(2) only says other registers may be clobbered.
- Seen: a read blocked on standard input, interrupted by SIGINT under gdb, saved with `generate-core-file`: rax -512, orig_rax 0, rdi 0, rdx 1; `x/2i $pc-2` showed `syscall` first. Meaning of -512, kernel-written core: not checked.
- if `x/2i $pc-2` shows `syscall` first -> read the registers with the table, look the number up.
- if the instruction is `int $0x80` -> the i386 row applies (ebx, ecx, edx, esi, edi, ebp).

## Commands

`<BIN>` is the executable, `<CORE>` its core, `<NUMBER>` a call number, `<NAME>` its name; header path per family: not checked.

| Family | Command | Verified |
| - | - | - |
| all | `gdb --batch --nx -ex 'info registers rax orig_rax rdi rsi rdx r10 r8 r9' -ex 'x/2i $pc-2' <BIN> <CORE>` | unverified |
| all | `gdb --batch --nx -ex 'catch syscall <NUMBER>' <BIN>` | unverified |
| all | `grep -w '__NR_<NAME>' /usr/include/asm/unistd_64.h` | unverified |

## Pitfalls
- With no program loaded, gdb 17.2 answered `catch syscall write` with number 4 and 202 with `getegid32`: the i386 table. Load the executable first.

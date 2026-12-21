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
verified: lab
risk: read-only
updated: 2026-12-15
lab_record: [20261215-14539fba, 20261215-6facaff9, 20261215-8c8ba731, 20261215-a5f84289, 20261215-ad2acf62, 20261215-d04e2333, 20261215-d9dd0e25, 20261215-e1aaccb8, 20261215-f785c00b]
---

# x86-64 system call registers when a process stopped inside a syscall

## Summary
A system call uses other registers than a function call. In a core just after a `syscall` instruction, the registers name the call and its arguments.

## Details
- syscall(2) table, x86-64: instruction `syscall`; number in eax; result in rax; arguments rdi, rsi, rdx, r10, r8, r9. The fourth is r10, not rcx.
- intro(2): most system calls return a negative error number; the C library makes it -1 plus errno.
- Seen in gdb 17.2: `orig_rax` was the call number (1 for write); a SIGSEGV core had -1; at a `catch syscall` entry stop rax was -38 (-ENOSYS).
- Seen: a read blocked on standard input, interrupted by SIGINT under gdb, saved with `generate-core-file`: rax -512, orig_rax 0, rdi 0, rdx 1; `x/2i $pc-2` showed `syscall` first. A kernel-written core (SIGSEGV sent to the blocked read) gave the same on four lab guests. Meaning of -512: not checked.
- if `x/2i $pc-2` shows `syscall` first -> read the registers with the table, look the number up.
- if the instruction is `int $0x80` -> the i386 row applies (ebx, ecx, edx, esi, edi, ebp).

## Commands

`<BIN>` is the executable, `<CORE>` its core, `<NUMBER>` a call number, `<NAME>` its name.

| Family | Command | Verified |
| - | - | - |
| all | `gdb --batch --nx -ex 'info registers rax orig_rax rdi rsi rdx r10 r8 r9' -ex 'x/2i $pc-2' <BIN> <CORE>` | lab |
| all | `gdb --batch --nx -ex 'catch syscall <NUMBER>' <BIN>` | lab |
| rhel | `grep -w '__NR_<NAME>' /usr/include/asm/unistd_64.h` | lab |
| sles | `grep -w '__NR_<NAME>' /usr/include/asm/unistd_64.h` | lab |
| debian | `grep -w '__NR_<NAME>' /usr/include/x86_64-linux-gnu/asm/unistd_64.h` | lab |

## Pitfalls
- With no program loaded, gdb 17.2 answered `catch syscall write` with number 4: the i386 table. Load the executable first.

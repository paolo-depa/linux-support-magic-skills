---
id: segfault-line-fields-and-visibility
title: Read the fields of the kernel segfault line and when it is missing
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [segfault at ip sp error, segfault at 0 ip, likely on CPU core socket]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the fields of the kernel segfault line and when it is missing

## Summary
For an x86_64 process that gets SIGSEGV from a user-mode page fault, the kernel can log `<COMM>[<PID>]: segfault at <ADDR> ip <IP> sp <SP> error <ERR>`: the process, the address touched, the instruction and stack pointers, and the page-fault error code.

## Details
- `<ADDR>`, `<IP>`, `<SP>`, `<ERR>` are hex; the user-mode flag is always set in `<ERR>`. The bit meanings are in the error-code card named in Related.
- if `<ADDR>` is below one page -> probably a NULL pointer plus a field offset; the kernel's oops code applies that rule to its NULL headline, for user space it is unverified.
- the ` in <LIB>` text after the line comes from print_vma_addr, not cached; the recipe to map `<IP>` is in the library-offset card named in Related.
- a missing line proves nothing: it needs show_unhandled_signals, a true `unhandled_signal(tsk, SIGSEGV)` (meaning not checked) and printk_ratelimit.
- a task whose `task_pid_nr(tsk)` is 1 or less logs at emergency level, others at info level; which pid namespace that number belongs to is not checked.
- fault.c prints it only from its bad-area path, not from do_sigbus.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "segfault at"` | unverified |

## Pitfalls
- ` likely on CPU <N> (core <C>, socket <S>)` ends the line at v6.1, v6.4, v6.8, v6.12; absent at v4.18, v5.14, v5.15 (RHEL 8, RHEL 9, Ubuntu 22.04 bases); first release between v5.15 and v6.1 not checked.
- `segfault at %lx ip %px sp %px error %lx` is identical at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12. Base tags are evidence, not proof; distro kernels backport.

## Related
- segfault-ip-to-library-offset: turn `<IP>` into a library offset
- x86-page-fault-error-code-decode: what the error flags mean

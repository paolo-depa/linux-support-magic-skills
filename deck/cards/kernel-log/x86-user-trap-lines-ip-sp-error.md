---
id: x86-user-trap-lines-ip-sp-error
title: Read x86 user-mode trap lines - trap NAME and general protection fault
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, grep]
artifacts: [kernel-log, source]
symptoms: [general protection fault ip sp error, trap invalid opcode ip sp error, trap divide error ip sp error, trap int3 ip sp error]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read x86 user-mode trap lines - trap NAME and general protection fault

## Summary
A user-mode x86 exception other than a page fault makes traps.c log one line and signal the process; no oops follows. The line is `<COMM>[<PID>] trap <NAME> ip:<IP> sp:<SP> error:<ERR>`, or `<COMM>[<PID>] general protection fault ip:...` for a general protection fault.

## Details
- `<IP>`, `<SP>`, `<ERR>` are hex without `0x`; ` in <LIB>` text can follow.
- `<NAME>` is a literal in traps.c, same set at v4.18 and v6.12: divide error, overflow, invalid opcode, coprocessor segment overrun, invalid TSS, segment not present, stack segment, alignment check, bounds, int3. `iret exception` also exists in traps.c but only under CONFIG_X86_32.
- signals: divide error and coprocessor segment overrun SIGFPE; invalid opcode SIGILL; overflow, invalid TSS, bounds and general protection fault SIGSEGV; segment not present, stack segment, alignment check SIGBUS; int3 SIGTRAP.
- if the line is missing -> no proof: it needs show_unhandled_signals, a true `unhandled_signal()` (meaning not checked) and printk_ratelimit; some user faults are fixed up silently (UMIP emulation and others).
- a `pr_fmt` prefix from KBUILD_MODNAME starts the line; its value here is a build fact, not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep -n -E "ip:[0-9a-f]+ sp:[0-9a-f]+ error:[0-9a-f]+" <LOG>` | man |
| all | `journalctl -k -g "ip:.* sp:.* error:"` | unverified |

`<LOG>`: a saved kernel log file.

## Pitfalls
- v4.18 (RHEL 8 base) prints `general protection ip:...` without `fault`; v5.14 and later print `general protection fault ip:...`. `trap <NAME> ip:` is the same at all seven tags.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- segfault-line-fields-and-visibility: the page-fault line and its gate
- segfault-ip-to-library-offset: map `<IP>` to a library offset
- x86-general-protection-fault-line-fields: the kernel-mode oops form

---
id: log-routine-looking-lines-that-are-faults
title: Routine-looking kernel log lines that belong to a kernel fault
topic: system-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [CR2 line in dmesg, Corrupted page table at address, Thread overran stack or stack corrupted, kernel tried to execute NX-protected page, PMD has incorrect permission bits]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Routine-looking kernel log lines that belong to a kernel fault

## Summary
A few short lines read like a register dump or a one-off warning, yet the kernel prints them from a page-fault path that goes on to an oops or a warning: look for the oops around them. Source: `arch/x86/mm/fault.c` (`fault.c`) at the seven cached kernel tags v4.18 to v6.12, same wording on all.

## Details
- `CR2: <ADDR>`: a summary in case the oops body scrolled away (fault.c); it ends a page-fault oops, at default level.
- if a `CR2:` line has no `BUG:` headline before it -> the headline may be lost or filtered; read earlier lines. Other code may print `CR2` too (not checked).
- `<COMM>: Corrupted page table at address <ADDR>`: alert level, from the reserved-bit check for user addresses (any mode), before a `Bad pagetable` oops.
- `Thread overran stack, or stack corrupted`: emergency level, in the oops path when the stack-end check fails.
- `kernel tried to execute NX-protected page - exploit attempt? (uid: <UID>)` and `unable to execute userspace code (SMEP?) (uid: <UID>)`: critical level, while an instruction-fetch fault is reported; the first is worded as a question, so neither proves an attack.
- `PMD has incorrect permission bits`: a `WARN_ONCE` (the macro itself is not cached); fault.c comments that it means a bug in the page tables.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -p crit --no-pager` | unverified |

## Pitfalls
- `-p crit` shows crit, alert and emergency only (journalctl(1)); it misses the `WARNING:` line (`pr_warn`, kernel/panic.c); the priority of `CR2:` is not checked.

## Related
- oops-address-to-source-line: decode the faulting address
- kernel-taint-flags-decode: taint letters after a warning or oops
- crash-blocked-task-forensics: blocked tasks in a dump
- log-alarming-wording-but-informational: the reverse case

---
id: drgn-list-uninterruptible-tasks-in-vmcore
title: Open a vmcore in drgn and list tasks stuck in D state
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [drgn]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [which tasks are in D state in the dump, drgn missing debugging symbols, drgn open vmcore]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://drgn.readthedocs.io/en/latest/user_guide.html, https://drgn.readthedocs.io/en/latest/helpers.html, https://drgn.readthedocs.io/en/latest/getting_debugging_symbols.html]
---

# Open a vmcore in drgn and list tasks stuck in D state

## Summary
drgn is a Python debugger that reads vmcores with debug symbols. Listing tasks in uninterruptible sleep (state D) with their stacks shows what a hung system waited on.

## Details
- `<VMCORE>` is the dump file. `<VMLINUX>` is the vmlinux with DWARF info for that exact kernel, not the boot image.
- if drgn prints "missing debugging symbols" -> symbols do not match; install the right package or pass `-s <VMLINUX>`.
- Interactive mode and `drgn -e` define `prog` and import all helpers. A script imports each helper it calls and `from drgn import stack_trace`.
- `<PID>` is the thread id, for `stack_trace(<PID>)`.
- Idle kernel threads (TASK_IDLE) get `I` from the helper, so a D list omits them.
- `prog.task_iterator()` does not exist; `for_each_task(prog)` walks every thread, not only group leaders.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `drgn -c <VMCORE> -s <VMLINUX>` | unverified |
| all | `from drgn.helpers.linux.pid import for_each_task` | unverified |
| all | `from drgn.helpers.linux.sched import task_state_to_char` | unverified |
| all | `from drgn import stack_trace` | unverified |
| all | `[(t.pid.value_(), t.comm.string_().decode()) for t in for_each_task(prog) if task_state_to_char(t) == "D"]` | unverified |
| all | `print(stack_trace(<PID>))` | unverified |

## Pitfalls
- RHEL 8: no `drgn` in AppStream; EPEL has 0.0.32. RHEL 9 and 10: `drgn` 0.0.33 in AppStream (checked on AlmaLinux, not on RHEL).
- Debian 12: `python3-drgn` 0.0.22, no `drgn` binary package. Debian 13: 0.0.31. Ubuntu 24.04: 0.0.25 from universe. Ubuntu 22.04: not confirmed.
- SLES: nothing found in the BCI repositories; SDK and PackageHub were not checked.

## Related
- task-struct-state-field-rename: why a hand-written state check can fail on the dump

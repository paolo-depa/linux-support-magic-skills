---
id: drgn-list-uninterruptible-tasks-in-vmcore
title: Open a vmcore in drgn and list tasks stuck in D state
topic: kernel-dump
kind: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [drgn]
artifacts: [vmcore, vmlinux, debuginfo]
signals: [which tasks are in D state in the dump, drgn missing debugging symbols, drgn open vmcore]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://drgn.readthedocs.io/en/latest/user_guide.html, https://drgn.readthedocs.io/en/latest/helpers.html, https://drgn.readthedocs.io/en/latest/getting_debugging_symbols.html]
---

# Open a vmcore in drgn and list tasks stuck in D state

## Summary
drgn is a Python debugger that reads a kernel vmcore with the matching debug symbols. Listing every task in uninterruptible sleep (state D) and printing their kernel stacks shows what a hung system was waiting for.

## Details
- `<VMCORE>` is the dump file. `<VMLINUX>` is the vmlinux file with DWARF debug info for the exact kernel that crashed, not the compressed boot image.
- if drgn prints "missing debugging symbols" -> the debuginfo does not match or is not installed; install the package for that exact release or pass `-s <VMLINUX>`.
- Interactive mode imports the helpers by itself. In a script file, import them and use `prog`, which drgn defines.
- if the list is long -> group by the top stack frames; tasks with the same frames wait on the same thing.
- Do not use `prog.task_iterator()`; it does not exist. The iterator is `for_each_task(prog)`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `drgn -c <VMCORE> -s <VMLINUX>` | unverified |
| all | `from drgn.helpers.linux.pid import for_each_task` | unverified |
| all | `from drgn.helpers.linux.sched import task_state_to_char` | unverified |
| all | `[(t.pid.value_(), t.comm.string_().decode()) for t in for_each_task(prog) if task_state_to_char(t) == "D"]` | unverified |
| all | `print(stack_trace(<PID>))` | unverified |

## Pitfalls
- drgn is not guaranteed to be packaged for every family and release; check the repository before relying on it.
- Option names may differ in old drgn releases; run `drgn --help` on the installed version.

## Related
- task-struct-state-field-rename: why a hand-written state check can fail on the dump

---
id: task-struct-state-field-rename
title: The task state field is named state before Linux 5.14 and __state after
topic: kernel-dump
kind: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [drgn, crash]
artifacts: [vmcore, vmlinux]
signals: [has no member named state, AttributeError __state, task_struct state, find D state tasks in vmcore]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://raw.githubusercontent.com/torvalds/linux/v5.13/include/linux/sched.h, https://raw.githubusercontent.com/torvalds/linux/v5.14/include/linux/sched.h, https://drgn.readthedocs.io/en/latest/helpers.html]
---

# The task state field is named state before Linux 5.14 and __state after

## Summary
In the kernel headers up to 5.13 the run state of a task is `task_struct.state`, a `long`. From 5.14 it is `__state`, an `unsigned int`. A drgn or crash expression that names the old field fails on a newer kernel, and the new name fails on an older one. Distro kernels carry a version number from their base kernel, so check the field in the dump.

## Details
- `<TASK>` is a `struct task_struct *`, for example from `for_each_task(prog)`.
- if the error says there is no member `state` -> the dump is from a 5.14 or newer base kernel; use `__state`.
- if the error says there is no member `__state` -> the base kernel is older than 5.14; use `state`.
- if the code only needs a letter such as R, S or D -> call the helper `task_state_to_char(<TASK>)`, which reads whichever field exists.
- if the code compares the raw number with a constant such as 2 -> do not; the bit values and the field type changed, use the helper.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `from drgn.helpers.linux.sched import task_state_to_char` | unverified |
| all | `task_state_to_char(<TASK>)` | unverified |
| all | `<TASK>.member_("__state")` | unverified |

## Pitfalls
- A distro may backport fields, so the kernel version string alone does not prove the name; a failed lookup is the proof.
- RHEL 8 is based on 4.18 and uses `state`; scripts written on a newer workstation fail there first.

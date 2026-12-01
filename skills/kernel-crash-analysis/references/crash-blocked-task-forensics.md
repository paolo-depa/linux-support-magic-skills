---
id: crash-blocked-task-forensics
title: Read the blocked-task list in a dump and find the shared wait
topic: vmcore
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore]
symptoms: [tasks stuck in D state in the dump, foreach UN shows many tasks, all tasks wait on one lock, hung system dump]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read the blocked-task list in a dump and find the shared wait

## Summary
In a hang, the signal is the shape of the whole list, not one task. Tasks that stack on the same frames wait for the same thing, and that thing is the answer.

## Details
- `ps` prints a two-letter state: `UN` uninterruptible sleep (what user-space tools call `D`), `RU` running, `IN` interruptible sleep, `ZO` zombie.
- `foreach UN ps -m` lists the uninterruptible tasks with the time since each last ran, not memory use.
- `foreach UN bt` prints each of those stacks; the output is large, so redirect it to a file.
- `bt -a` shows only the task active on each CPU, not the blocked ones.
- if the blocked tasks share the top two or three frames -> one resource; the frame names it, for example a filesystem or a block queue.
- if they share only a low-level frame such as `schedule` -> walk down until the frames diverge; that first divergence is the cause.
- if one task holds the lock the others wait for -> `bt` that task; it is the owner, not a victim.
- if the list is empty though the system was reported hung -> the hang may be in a task that has since exited; read `log` for the watchdog report.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> ps` | unverified |
| all | `crash> foreach UN ps -m` | unverified |
| all | `crash> foreach UN bt` | unverified |
| all | `crash> bt` | unverified |
| all | `crash> bt -a` | unverified |

## Pitfalls
- A large `UN` list is normal during heavy I/O; the anomaly is depth and shared frames, not the count.
- The state field is the kernel's own; a helper that reads it is safer than a hand-written member name across kernel versions.

## Related
- crash-triage-first-commands: where this fits in the order
- task-struct-state-field-rename: why a hand-written state field can fail

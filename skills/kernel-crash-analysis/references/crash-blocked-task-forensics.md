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
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read the blocked-task list in a dump and find the shared wait

## Summary
In a hang, the useful signal is not one blocked task but the shape of the whole list. Tasks that stack on the same frames are waiting for the same thing, and that thing is the answer.

## Details
- `ps` prints a state column; `D` is uninterruptible sleep, `R` running, `S` interruptible sleep, `Z` zombie.
- `foreach UN ps -m` prints only tasks in uninterruptible sleep, with their memory information.
- if the blocked tasks share the top two or three frames -> one resource; the frame names it, for example a filesystem, a block queue or a network call.
- if they share only a low-level frame such as `schedule` -> keep walking down until the frames diverge; the first divergence is the cause.
- if one task holds the lock the others wait for -> `bt` that task; it is the owner, not a victim.
- if the list is empty while the system was reported hung -> the hang may have been in a task that has since exited; read `log` for the watchdog report instead.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> ps` | unverified |
| all | `crash> foreach UN ps -m` | unverified |
| all | `crash> bt` | unverified |
| all | `crash> bt -a` | unverified |

## Pitfalls
- A large `D` list is normal during heavy I/O; the anomaly is depth and shared frames, not the count.
- The state field in the dump is the kernel's own field; a helper that reads it is safer than a hand-written member name across kernel versions.

## Related
- crash-triage-first-commands: where this fits in the order
- task-struct-state-field-rename: why a hand-written state field can fail

---
id: crash-triage-first-commands
title: The first crash commands on an unfamiliar vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore]
symptoms: [where do I start with this vmcore, crash triage order, which cpu panicked, which tasks were running]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# The first crash commands on an unfamiliar vmcore

## Summary
Read an unknown dump in one order: what the kernel said, which CPU died and where, what each CPU's active task was doing, which tasks were blocked, which modules were loaded. Each answer narrows the next question.

## Details
- `log` first: the panic string, the oops and the last warnings are usually the whole story.
- `bt` reads the stack of the crashing task; `bt -p` prints only the panic task's stack.
- `bt -a` prints the task that was active on each CPU; a task asleep at the time does not appear.
- if several CPUs show the same top frames -> they wait on one lock or one resource; name it from the frames.
- `ps` shows a two-letter state; `foreach UN ps -m` lists the tasks in uninterruptible sleep, each with the time since it last ran.
- `mod` lists the loaded modules by name; `sys -t` prints the taint letters that mark an out-of-tree or proprietary module.
- `sys` shows the panic string, the uptime and the version in one screen, a cheap check of the symbol match.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> log` | unverified |
| all | `crash> bt` | unverified |
| all | `crash> bt -a` | unverified |
| all | `crash> ps` | unverified |
| all | `crash> foreach UN ps -m` | unverified |
| all | `crash> mod` | unverified |
| all | `crash> sys -t` | unverified |

## Pitfalls
- `bt -a` prints one stack per CPU; send it to a file and read the crashing CPU first.
- `foreach UN ps -m` needs last-run timestamps in the kernel; if `-m` is refused, run `ps` and keep the `UN` rows.

## Related
- crash-blocked-task-forensics: reading the blocked-task list
- crash-bootstrap-and-symbol-check: the session that must work before any of this

---
id: crash-triage-first-commands
title: The first five crash commands on an unfamiliar vmcore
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
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# The first five crash commands on an unfamiliar vmcore

## Summary
An unknown dump is read in one order: what the kernel said, which CPU died and where, what every CPU was doing, which tasks were awake, and which modules were loaded. Each answer narrows the next question.

## Details
- `log` first: the panic string, the oops and the last warnings are usually the whole story.
- `bt` reads the stack of the crashing task; `bt -a` reads every CPU.
- if several CPUs show the same top frames -> they wait on one lock or one resource; name it from the frames.
- `ps` lists tasks with their state; `foreach UN ps -m` lists only the uninterruptible ones, which is where a hang shows.
- `mod` lists loaded modules with their sizes and addresses; an out-of-tree module here changes how far the dump can be trusted.
- `sys` shows the panic string, the uptime and the version in one screen, which is a cheap sanity check of the symbol match.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> log` | unverified |
| all | `crash> bt` | unverified |
| all | `crash> bt -a` | unverified |
| all | `crash> ps` | unverified |
| all | `crash> foreach UN ps -m` | unverified |
| all | `crash> mod` | unverified |

## Pitfalls
- `bt -a` on a large machine prints hundreds of lines; pipe it to a file and read the crashing CPU first.
- `foreach UN ps -m` walks every task; on a host with many thousands of tasks it is slow but it is the reliable list of blocked tasks.

## Related
- crash-blocked-task-forensics: reading the blocked-task list
- crash-bootstrap-and-symbol-check: the session that must work before any of this

---
id: nfs-hang-d-state-and-killable-waits
title: Why NFS-blocked tasks sit in D state without a hung-task report
topic: kernel-log
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [ps]
artifacts: [kernel-log]
symptoms: [NFS task stuck in D state, no hung task report, nfs server not responding, kill -9 on an NFS D state task]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Why NFS-blocked tasks sit in D state without a hung-task report

## Summary
A process waiting for an NFS reply can stay in `D` in `ps` with no hung-task report. The cached detector code skips killable and idle waits; the mount options decide whether the request fails.

## Details
- `D` in the `ps` state column means uninterruptible sleep, usually I/O (host ps(1)).
- The hung-task detector checks only uninterruptible tasks that are neither killable nor idle: the cached `kernel/hung_task.c` skips `TASK_KILLABLE` NFS waits at v4.18, v5.14 and v5.15, and tests the wake-kill and no-load bits from v6.1; the change point is not checked.
- So a killable wait stays out of the report: no report does not mean no wait.
- Which NFS and SunRPC waits are killable is not checked; no `fs/nfs` or `net/sunrpc` file is in the cached kernel tree, and this card names no wait function.
- Whether `kill -9` ends such a wait is not checked; do not use it as a diagnostic or a fix.
- `hard` retries indefinitely; `soft` returns EIO and `softerr` ETIMEDOUT after `retrans` retries; `intr` is ignored after kernel 2.6.25 (host nfs(5)).
- `timeo` is in deciseconds, TCP default 600; `retrans` defaults to 3 (UDP) and 2 (TCP) (host nfs(5)).
- nfs(5) says a "server not responding" message follows `retrans` retries; the exact text and trigger are not checked.

## Commands

`<PID>` is the process ID of a task shown in `D`.

| Family | Command | Verified |
| - | - | - |
| all | `ps -eo pid,stat,wchan:32,comm` | unverified |
| all | `cat /proc/<PID>/stack` | unverified |
| all | `cat /proc/<PID>/wchan` | unverified |

## Pitfalls
- An `intr` option in an old mount entry is ignored after kernel 2.6.25 (host nfs(5)).

## Related
- nfs-client-evidence-nfsstat-ss-and-rpcdebug: counters and stacks for the same tasks
- crash-blocked-task-forensics: the same wait in a vmcore

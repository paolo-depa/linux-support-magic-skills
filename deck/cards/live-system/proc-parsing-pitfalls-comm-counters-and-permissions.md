---
id: proc-parsing-pitfalls-comm-counters-and-permissions
title: Parse /proc text safely: comm, counters and permissions
topic: live-system
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat, grep]
artifacts: [kernel-log]
symptoms: [/proc/PID/stat parse fails on a name, /proc/PID/io permission denied, hidepid proc mount]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Parse /proc text safely: comm, counters and permissions

## Summary
Several /proc parsing faults are text faults: names hold spaces and `)`, counters grow, and a ptrace-mode gate can deny reads of some per-process files.

## Details
- `<PID>` a process ID.
- `(2) comm` in `/proc/<PID>/stat` is the executable name in parentheses, cut at 16 characters including the null (proc_pid_stat(5)).
- run on one host: a process with comm `x y) z` gave `<PID> (x y) z) S ...` in its stat file; a split on spaces read state `y)`, so split after the last `)`; the page does not state this.
- `/proc/<PID>/io` counts characters, syscalls and bytes for the process and its waited-for children (proc_pid_io(5), since Linux 2.6.20); not atomic (page). usual practice: read twice and subtract (grew between two reads here).
- `/proc/<PID>/io` and following `/proc/<PID>/fd` links need PTRACE_MODE_READ_FSCREDS; `/proc/<PID>/syscall` needs PTRACE_MODE_ATTACH_FSCREDS (pages).
- `hidepid=n` (since 3.3) is 0, 1 or 2, `gid=<GID>` (a group ID) exempts a group, `subset=pid` (since 5.8) hides non-task top-level files (proc(5)); this host sets no hidepid.
- a read can fail if the process exits mid-read: usual caution, unmeasured.
- evidence: one host (openSUSE Tumbleweed, man-pages 2026); other families, releases and versions not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `grep " proc " /proc/mounts` | unverified |
| all | `cat /proc/<PID>/io` | unverified |

## Pitfalls
- a name cut at 16 characters can make two processes share a comm; use the PID.
- `hidepid=1` blocks files inside other users' process directories, `hidepid=2` also hides those directories (proc(5)).

## Related
- stuck-process-first-split-by-state-letter-and-syscall: state letters
- strace-attach-to-a-live-process-limits-and-cost: the same ptrace gate
- proc-pid-fd-limits-io-and-maps-files: the io and fd files
- proc-pid-stat-and-status-fields-and-state: the stat fields

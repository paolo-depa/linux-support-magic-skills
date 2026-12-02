---
id: proc-pid-fd-limits-io-and-maps-files
title: Open files, limits, I/O counters and memory maps of one process
topic: live-system
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat, ls]
artifacts: [kernel-log]
symptoms: [how to see open file limit and io counters, which proc file lists memory mappings, process io counters look wrong]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Open files, limits, I/O counters and memory maps of one process

## Summary
`fd` lists open files as links, `limits` the resource limits, `io` the I/O counters and `maps`, `smaps` and `statm` the mappings and memory use.

## Details
- `<PID>` is a process ID.
- `fd/`: one symbolic link per open file named by descriptor; pipes and sockets read `type:[inode]`; reading needs a ptrace check (host proc_pid_fd(5)).
- `limits` (since Linux 2.6.24): the soft and hard limit and units per resource; rows here include `Max cpu time` and `Max file size` (host proc_pid_limits(5); rows from a run).
- `io` (since Linux 2.6.20): `rchar` and `wchar` count bytes returned by read and write calls; `read_bytes` and `write_bytes` count bytes at the storage layer; access needs a ptrace check; the page calls the counters not atomic: a read can tear where 64-bit operations may (host proc_pid_io(5)).
- `maps` lists range, permissions, offset, device, inode and pathname; access needs `CAP_PERFMON` since Linux 6.15 or a ptrace check (proc_pid_maps(5)).
- `smaps` gives `Rss`, `Pss` and `Swap` per mapping; `statm` is in pages and its resident value is inaccurate (proc_pid_smaps(5), proc_pid_statm(5)).
- Evidence: one host (openSUSE Tumbleweed, man-pages 2026); families, releases and kernels not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `ls -l /proc/self/fd` | unverified |
| all | `cat /proc/self/limits` | unverified |
| all | `cat /proc/self/io` | unverified |

## Pitfalls
- An `fd` target's `(deleted)` suffix is not in the page; not checked.
- The `io` kernel config gate is not checked.

## Related
- proc-pid-stat-and-status-fields-and-state: state fields
- core-dump-gates-rlimit-and-core-pattern: core limit
- hung-task-knobs-and-live-d-state-evidence: D-state evidence
- proc-parsing-pitfalls-comm-counters-and-permissions: counters and permission gates

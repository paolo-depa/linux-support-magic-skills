---
id: core-file-not-written-checklist
title: Why a crashed process left no core file
topic: process-core
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [bash, cat, df]
artifacts: [core]
symptoms: [no core file after crash, core dumped but no file, core_pattern empty, cannot find core file]
verified: lab
risk: read-only
updated: 2026-12-01
lab_record: [20261210-0e22edac, 20261210-1ee5c478, 20261210-4538502b, 20261210-4ca13006, 20261210-83bd9905, 20261210-85632ffe, 20261210-880791d6, 20261210-8ba3090e, 20261210-8c19427c, 20261210-9e29cbfb, 20261210-c0a620ac, 20261210-f9ce3287]
---

# Why a crashed process left no core file

## Summary
A signal that normally dumps core can still leave no file: the kernel skips the write for any of the reasons core(5) lists. Check them before blaming the program.

## Details
- `<CORE_DIR>` is the directory the pattern writes into, not necessarily the process's.
- if `ulimit -c` or the service's `LimitCORE=` is 0, or RLIMIT_FSIZE is 0 -> no core. core(5): RLIMIT_CORE is ignored for a pipe; RLIMIT_FSIZE with a pipe is not checked.
- if `<CORE_DIR>` is missing, not writable, full, out of inodes, read-only, or over quota -> the write fails.
- if the target name is a directory, a symlink, a file that is not writable, or a file with more than one hard link -> no core.
- if the executable is not readable, or is set-user-ID or set-group-ID owned by another user, or has file capabilities -> no core (see `suid_dumpable`).
- if `core_pattern` is empty and `core_uses_pid` is 0 -> no core.
- if the kernel was built without CONFIG_COREDUMP (since Linux 3.7) -> no core.
- if memory was marked MADV_DONTDUMP or filtered by `coredump_filter` -> it is absent, but a core is still written.
- if a core exists but is smaller than the process -> excluded mappings, or RLIMIT_CORE capping the size.
- signal(7) lists which signals dump core.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `bash -c 'ulimit -c'` | lab |
| all | `cat /proc/sys/kernel/core_pattern` | lab |
| all | `df -h <CORE_DIR>` | lab |
| all | `df -i <CORE_DIR>` | lab |

## Pitfalls
- A core taken by a pipe handler has no pattern name; it is wherever that handler stored it.
- Backports of these core(5) reasons to a given kernel are not checked.

## Related
- core-dump-gates-rlimit-and-core-pattern: limit and pattern in full
- coredumpctl-find-and-extract-a-core: systemd-coredump cores

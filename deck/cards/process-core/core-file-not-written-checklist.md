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
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Why a crashed process left no core file

## Summary
A signal that normally dumps core can still leave no file: the kernel skips the write for any of the reasons core(5) lists. Check them before blaming the program; a core that exists can still lack memory that was excluded.

## Details
- `<CORE_DIR>` is the directory the pattern writes into, not necessarily the process's own directory.
- if `ulimit -c` or the service's `LimitCORE=` is 0, or RLIMIT_FSIZE is 0 -> no core. core(5) says RLIMIT_CORE is ignored for a pipe; RLIMIT_FSIZE with a pipe is not checked.
- if `<CORE_DIR>` is missing, not writable, full, out of inodes, read-only, or over quota -> the write fails.
- if the target name exists as a directory, a symlink, or a file that is not writable -> no core.
- if that file has more than one hard link -> no core.
- if the executable is not readable, or is set-user-ID or set-group-ID owned by another user, or has file capabilities -> no core (see `suid_dumpable`).
- if `core_pattern` is empty and `core_uses_pid` is 0 -> no core.
- if the kernel was built without CONFIG_COREDUMP (since Linux 3.7) -> no core.
- if memory was marked MADV_DONTDUMP or filtered by `coredump_filter` -> it is absent, but a core is still written.
- if a core exists but is smaller than the process -> excluded mappings, or RLIMIT_CORE capping the size (core(5): an upper limit on the core size).
- Which signals dump core is listed in signal(7).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `bash -c 'ulimit -c'` | unverified |
| all | `cat /proc/sys/kernel/core_pattern` | unverified |
| all | `df -h <CORE_DIR>` | man |
| all | `df -i <CORE_DIR>` | man |

## Pitfalls
- A core taken by a pipe handler has no name from the pattern; it is wherever that handler stored it.
- The reasons are the core(5) list; backports to a given kernel are not checked.

## Related
- core-dump-gates-rlimit-and-core-pattern: the limit and the pattern in full
- coredumpctl-find-and-extract-a-core: cores stored by systemd-coredump

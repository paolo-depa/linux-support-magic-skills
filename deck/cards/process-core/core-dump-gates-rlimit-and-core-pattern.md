---
id: core-dump-gates-rlimit-and-core-pattern
title: The two gates a process core must pass, and the core_pattern template
topic: process-core
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [bash, cat]
artifacts: [core]
symptoms: [no core file written, core_pattern pipe, core_uses_pid, core dump size limit]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# The two gates a process core must pass, and the core_pattern template

## Summary
A core file must pass two gates: RLIMIT_CORE and `/proc/sys/kernel/core_pattern`. The pattern names the file or pipes it to a program.

## Details
- `<PATTERN>` is the content of `/proc/sys/kernel/core_pattern`; core(5) names `core` as the kernel default, a host may differ.
- Specifiers: `%p`/`%P` pid, own/initial ns, `%u` uid, `%g` gid, `%s` signal, `%t` epoch time, `%h` host, `%e` comm, `%E` exe path (`/`->`!`), `%f` exe name, `%c` core limit, `%d` dumpable mode, `%i`/`%I` tid, own/initial ns, `%C` cpu, `%F` pidfd, `%%` `%`.
- if `<PATTERN>` starts with `|` -> the rest runs as root with the core on stdin, in the initial mount namespace; the kernel writes no file itself.
- Name limit 128 bytes; trailing `%` or unknown `%x` dropped; `core_uses_pid` nonzero and no `%p` -> `.PID` appended.
- `core_pipe_limit`: parallel piped crashes; 0 = unlimited, no wait; above a nonzero limit cores are skipped and logged.
- RLIMIT_CORE: `ulimit -c` in bash (1024-byte blocks, 512 in POSIX mode), `LimitCORE=` in systemd.exec(5) (bytes); not enforced for a pipe.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/core_pattern` | unverified |
| all | `cat /proc/sys/kernel/core_uses_pid` | unverified |
| all | `cat /proc/sys/kernel/core_pipe_limit` | unverified |
| all | `bash -c 'ulimit -c'` | unverified |

## Pitfalls
- core(5) marks `%C` since Linux 6.2 (absent at v4.18 to v6.1, present from v6.4) and `%F` since 6.16 (above every base tag, max v6.12). `%f` since 5.9. Kernel source not cached; backports unchecked.
- Pipe templates are split into arguments after expansion before 5.3.0, before expansion from 5.3.0 (core(5)).
- `bash -c 'ulimit -c'` shows that new shell's limit, not the crashed process's.
- Reading the pattern is safe; a `|` value written to it runs that program as root.

## Related
- core-file-not-written-checklist: no file, gates pass
- coredumpctl-find-and-extract-a-core: systemd-coredump cores

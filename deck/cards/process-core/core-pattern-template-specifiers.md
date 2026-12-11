---
id: core-pattern-template-specifiers
title: The core_pattern template specifiers and their release availability
topic: process-core
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat]
artifacts: [core]
symptoms: [core_pattern, core pattern specifiers, no core file written]
verified: unverified
risk: read-only
updated: 2026-12-11
---

# The core_pattern template specifiers and their release availability

## Summary
The `core_pattern` template is expanded by the kernel into a core filename or a pipe; the specifiers below are the placeholders it substitutes, with the release each first appeared.

## Details
- The kernel reads `/proc/sys/kernel/core_pattern`; a value not starting with `|` names a file, one that does pipes the core to a program.
- Specifiers: `%p`/`%P` pid, own/initial ns, `%u` uid, `%g` gid, `%s` signal, `%t` epoch time, `%h` host, `%e` comm, `%E` exe path (`/`->`!`), `%f` exe name, `%c` core limit, `%d` dumpable mode, `%i`/`%I` tid, own/initial ns, `%C` cpu, `%F` pidfd, `%%` `%`.
- core(5) marks `%C` since Linux 6.2 (absent at v4.18 to v6.1, present from v6.4) and `%F` since 6.16 (above every base tag, max v6.12). `%f` since 5.9. Kernel source not cached; backports unchecked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/core_pattern` | unverified |

## Pitfalls
- The availability above is per kernel version, not per distribution; a distro's backport schedule may differ.

## Related
- core-dump-gates-rlimit-and-core-pattern: the two gates the core must pass

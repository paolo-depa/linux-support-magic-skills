---
id: makedumpfile-dump-levels
title: What makedumpfile leaves out of a vmcore, and why it matters
topic: vmcore
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [makedumpfile]
artifacts: [vmcore]
symptoms: [vmcore too small, user process memory missing from dump, dump_level 31, cannot inspect a userspace process in the vmcore]
verified: unverified
risk: read-only
updated: 2026-12-02
sources: [https://manpages.debian.org/trixie/makedumpfile/makedumpfile.8.en.html]
---

# What makedumpfile leaves out of a vmcore, and why it matters

## Summary
makedumpfile can drop whole classes of page while it writes the dump, which is why a 1 TB host can produce a 2 GB vmcore. The bitmask `-d <LEVEL>` decides what a later analysis cannot see.

## Details
- `<LEVEL>` is the bitmask given as `-d <LEVEL>`; the accepted range is 0 to 31.
- unverified: the bits are reported as 1 zero-filled pages, 2 non-private cache, 4 all cache, 8 user data, 16 free pages; check `man makedumpfile` on the host.
- if `-d` is 0 -> no class is dropped and the file is nearly the size of RAM.
- if a dump lacks user-space memory -> the level in use includes the user-data bit.
- Compression is separate and changes size, not content; SLES 15 SP6 maps `KDUMP_DUMPFORMAT` to `-c`, `-l`, `-p` or `-z`, and zstd `-z` on RHEL and Debian was not confirmed.
- RHEL `/etc/kdump.conf` ships `core_collector makedumpfile -l --message-level 7 -d 31`; SLES `/etc/sysconfig/kdump` has `KDUMP_DUMPLEVEL` (31 by default) and `KDUMP_DUMPFORMAT`. Checked on RHEL 8/9/10 and SLES 15 SP6 only; the Debian key was not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| rhel | `grep core_collector /etc/kdump.conf` | unverified |
| sles | `grep KDUMP_DUMPLEVEL /etc/sysconfig/kdump` | unverified |
| debian | `grep -i makedumpfile /etc/default/kdump-tools` | unverified |

## Pitfalls
- A dump that looks "too small" is usually correct: cache and user pages were excluded on purpose.
- If a process's heap is missing from a dump, the level dropped user pages; that is a configuration choice, not corruption.

## Related
- kdump-capture-chain: where the `-d` value is configured
- read-kernel-release-from-vmcore: identifying the dump before trusting it

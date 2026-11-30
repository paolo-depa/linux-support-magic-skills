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
updated: 2026-11-30
sources: [https://manpages.debian.org/trixie/makedumpfile/makedumpfile.8.en.html]
---

# What makedumpfile leaves out of a vmcore, and why it matters

## Summary
makedumpfile can drop whole classes of page while it writes the dump, which is why a 1 TB host can produce a 2 GB vmcore. The choice is a bitmask, `-d <LEVEL>`, and the bits decide what a later analysis cannot see.

## Details
- `<LEVEL>` is the sum of the bit values below; the maximum is 31.
- Each bit drops a class of page: 1 pages filled with zero, 2 non-private cache pages, 4 all cache pages, 8 user process data pages, 16 free pages.
- if `-d` includes 8 -> user-space memory is not in the dump; you cannot reconstruct a process image from it.
- if `-d` is 31 -> zeros, all cache, user data and free pages are gone; the kernel image and its structures remain.
- if `-d` is 0 -> every page is kept and the file is nearly the size of RAM.
- A comma list such as `-d 11,31` makes makedumpfile retry with the second level when the file would exceed the size limit.
- Compression is separate: `-c` zlib, `-l` lzo, `-p` snappy, `-z` zstd. Compression changes size, not content.
- Many distributions pass a `-d` value in the dump configuration, so read what the host actually uses before assuming a class of page is present.

## Commands

| Family | Command | Verified |
| - | - | - |
| rhel | `grep core_collector /etc/kdump.conf` | unverified |
| sles | `grep KDUMP_DUMPLEVEL /etc/sysconfig/kdump` | unverified |
| debian | `grep -i makedumpfile /etc/default/kdump-tools` | man |

## Pitfalls
- A dump that looks "too small" is usually correct: cache and user pages were excluded on purpose.
- Asking for a process's heap from a level-31 dump fails for a real reason, not because the dump is corrupt.

## Related
- kdump-capture-chain: where the `-d` value is configured
- read-kernel-release-from-vmcore: identifying the dump before trusting it

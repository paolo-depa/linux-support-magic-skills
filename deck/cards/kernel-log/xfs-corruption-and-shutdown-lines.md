---
id: xfs-corruption-and-shutdown-lines
title: Read XFS corruption and shutdown lines and their wording per release
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [Corruption detected. Unmount and run xfs_repair, Shutting down filesystem, Please unmount the filesystem and rectify the problem, Metadata I/O Error, Log I/O error]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read XFS corruption and shutdown lines and their wording per release

## Summary
XFS reports corruption with fixed advice and shuts the filesystem down when it cannot go on. The shutdown sentence and the advice word changed between release bases.

## Details
- every line starts `XFS (<DEV>): ` (`xfs_message.c`, all bases).
- `Corruption detected. Unmount and run xfs_repair` follows the corruption error report (`xfs_error.c`, all bases).
- v4.18: a notice `xfs_do_force_shutdown(0x<FLAGS>) called from line <LINE> of file <FILE>.` comes first, then `Log I/O Error Detected.  Shutting down filesystem`, `I/O Error Detected. Shutting down filesystem` or variants, with no flags or address.
- v5.14: `Log I/O error (0x<FLAGS>) detected at <ADDR> (<FILE>:<LINE>). Shutting down filesystem`, likewise for other reasons.
- v5.15 to v6.12: `<REASON> (0x<FLAGS>) detected at <ADDR> (<FILE>:<LINE>).  Shutting down filesystem.` with `<REASON>` one of `Log I/O Error`, `Corruption of in-memory data`, `Metadata I/O Error`; `Corruption of on-disk metadata` from v6.1, `Block device removal` from v6.8.
- the advice is `Please unmount the filesystem and rectify the problem(s)` at v5.14 and later, `Please umount ...` at v4.18.
- the filesystem is not unmounted, only shut down; nothing persistent happens to it afterwards (comment in `fs/xfs/xfs_fsops.c`).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "Shutting down filesystem"` | unverified |
| all | `journalctl -k -g "Unmount and run xfs_repair"` | unverified |

## Pitfalls
- `Please unmount` misses a v4.18-base kernel (RHEL 8 base): it writes `umount`.
- Match `Shutting down filesystem` and read the words before it.
- A shutdown is not a read-only mount (mount flags not checked); do not report one as the other.
- Base tags are evidence; distros backport.

## Related
- ext4-error-line-and-journal-abort: the ext4 lines
- block-io-error-line-fields: the device error

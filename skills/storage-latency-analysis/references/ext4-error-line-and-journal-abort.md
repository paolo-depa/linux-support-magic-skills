---
id: ext4-error-line-and-journal-abort
title: Read an ext4 error line and the journal abort that follows it
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [EXT4-fs error (device dm-0), Remounting filesystem read-only, Aborting journal on device, Journal has aborted, error count since last fsck]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read an ext4 error line and the journal abort that follows it

## Summary
When ext4 meets an inconsistency or a write failure it logs one rate-limited line with the device, the kernel location and a reason, then applies its error policy. Unless the policy is `continue`, the journal is aborted too, in a jbd2 line.

## Details
- `EXT4-fs error (device <DEV>): <FUNC>:<LINE>: comm <COMM>: <REASON>` at all bases; the inode form adds `inode #<INO>:`, sometimes `block <BLK>:`.
- `<REASON>` is built by the caller; `Journal has aborted` stands for a read-only error after the journal stopped.
- the mount option decides: `errors=remount-ro` prints `EXT4-fs (<DEV>): Remounting filesystem read-only`; `errors=continue` keeps the mount; `errors=panic` panics.
- v6.8 and v6.12: the handler sets a shutdown flag and later `ext4_error` calls print nothing, so the last line is not the last fault; v4.18 to v6.4 set no such flag there. At v6.12 the mount is not marked read-only.
- `error count since last fsck: <N>` comes from a timer (5 minutes after mount if the superblock holds errors, then daily), not from the error.
- jbd2 prints `Aborting journal on device <JDEV>.` with no prefix, once per abort; `<JDEV>` is `<DEV>-<inode number>` for an internal journal (`fs/jbd2/journal.c`).
- `JBD2: Error <ERRNO> detected when updating journal superblock for <JDEV>.` at v4.18 to v5.15; `JBD2: I/O error when updating journal superblock for <JDEV>.` at v6.1 to v6.12.
- if `Remounting filesystem read-only` is present -> writes stopped; later errors are consequences.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "EXT4-fs error"` | unverified |
| all | `journalctl -k -g "journal superblock for"` | unverified |

## Pitfalls
- The jbd2 superblock line changed at v6.1; filter `journal superblock for`.
- Base tags are evidence only; distros backport.

## Related
- xfs-corruption-and-shutdown-lines: the XFS lines
- block-io-error-line-fields: the device error

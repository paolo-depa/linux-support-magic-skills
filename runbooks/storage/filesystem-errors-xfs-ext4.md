---
id: filesystem-errors-xfs-ext4
title: Handle XFS and ext4 filesystem errors safely
area: storage
symptoms: [XFS metadata corruption, Structure needs cleaning, filesystem remounted read-only, ext4 errors in log, mount fails after crash]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: both
risk: disruptive
requires_root: true
vendor: none
verified: man
sources: [https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-error_handling_mechanisms_in_xfs, https://manpages.debian.org/trixie/xfsprogs/xfs_repair.8.en.html, https://manpages.debian.org/trixie/xfsprogs/xfs_metadump.8.en.html, https://manpages.debian.org/trixie/e2fsprogs/e2fsck.8.en.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-repairing_an_ext2_ext3_or_ext4_file_system_with_e2fsck, https://btrfs.readthedocs.io/en/latest/btrfs-check.html, https://www.kernel.org/doc/html/latest/admin-guide/xfs.html]
updated: 2026-11-27
---

# Handle XFS and ext4 filesystem errors safely

## When to use
A filesystem reports errors, remounts read-only, or fails to mount. Never repair a mounted filesystem. Defaults: RHEL uses XFS; SLES uses Btrfs for the OS and XFS for data; Debian uses ext4; the Ubuntu default is unconfirmed. `<DEV>` is the unmounted block device.

## Check first

### S1 Read filesystem errors in the kernel log
Sources [S1] [S7].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k --case-sensitive=false -g "xfs"` | man |
| all | `journalctl -k --case-sensitive=false -g "ext4"` | man |

### S2 Identify the filesystem and its geometry
`crc=1` in `xfs_info` means XFS v5. Sources [S2] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `lsblk -f` | man |
| all | `xfs_info <MOUNTPOINT>` | man |
| all | `dumpe2fs -h <DEV>` | man |

## Act

### S3 Save a metadata image before repair
CONFIRM WITH HUMAN: reads the whole metadata of an unmounted filesystem and writes a file; keep it off the damaged device. It is not a data backup.
Sources [S3] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `xfs_metadump <DEV> <FILE>` | man |
| all | `e2image -Q <DEV> <FILE>` | man |

### S4 Run a read-only check
CONFIRM WITH HUMAN: needs the filesystem unmounted, which means downtime for it.
Sources [S2] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `xfs_repair -n <DEV>` | man |
| all | `e2fsck -n <DEV>` | man |

### S5 Repair
CONFIRM WITH HUMAN: modifies the filesystem; the S3 image and a data backup must exist; for a failing disk copy it to a good disk first.
Sources [S2] [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `xfs_repair <DEV>` | man |
| all | `e2fsck -p <DEV>` | man |

## Interpret
- if XFS says `Structure needs cleaning` or `Metadata CRC error` -> the filesystem is corrupt and may have shut down; run S4 after unmounting.
- if `xfs_repair` exits 2 -> the log is dirty; mount then unmount once to replay it, then rerun; `xfs_repair -L` zeroes the log, loses in-flight metadata and is a last resort.
- if `xfs_repair -n` exits 1 -> corruption was found; the `-n` result is not fully accurate.
- if `e2fsck` exit code is 4 or higher -> errors remain or the run failed; code 1 or 2 means errors were corrected (2 needs a reboot).
- if the device shows hardware I/O errors -> repair does not fix the disk; copy it with `dd` to a good device first.
- if it is btrfs (SLES default root) -> `btrfs check` is read-only by default; `--repair` only on a developer's advice and never on a mounted filesystem; use `btrfs scrub start -B -r <PATH>` to verify checksums.
- if the host is rhel10 and the filesystem is XFS v4 -> it cannot be mounted; back up, make a v5 filesystem and restore.
- if boot runs `fsck.xfs` -> it does nothing; XFS replays its log at mount.

## Next
- block-io-latency: errors come with slow I/O
- multipath-path-failure: the device is a SAN LUN
- lvm-state-recovery: the logical volume is missing

## Guardrails
- Keep repair tools away from mounted filesystems.
- Keep the metadata image and the original device untouched until the check results are reviewed.

---
id: btrfs-space-evidence-df-show-usage-and-snapper-list
title: Read Btrfs space and snapshots before any cleanup
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [btrfs, snapper]
artifacts: [live]
symptoms: [btrfs space full, df shows free]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Read Btrfs space and snapshots before any cleanup

## Summary
On Btrfs, `df` hides the block-group split; a snapshot shares data blocks with its original; read both before cleanup.

## Details
- `<M>` is a Btrfs mount point.
- `btrfs filesystem df` prints a terse allocation summary, needing interpretation.
- Data, System, Metadata are separate block groups; `total` is a type's reservation, not filesystem size; GlobalReserve is emergency Metadata.
- if Metadata `used` plus GlobalReserve `total` equals Metadata `total` -> metadata is exhausted.
- `btrfs filesystem show` adds device and space-allocation detail; with no path it also lists unmounted ones.
- `btrfs filesystem usage` adds device unallocated space and is meant to replace `df` in the long run; non-root it warns that RAID5/6 numbers are wrong.
- `snapper list-configs` lists configs, `snapper list` snapshots.
- zypper and YaST create pre/post snapshot pairs when modifying the system.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `btrfs filesystem df <M>` | unverified |
| all | `btrfs filesystem show` | unverified |
| all | `btrfs filesystem usage <M>` | unverified |
| all | `snapper list-configs` | unverified |
| all | `snapper list` | unverified |

## Pitfalls
- `df` Avail is the statfs data estimate, so Metadata exhaustion is not shown (inference); non-root `usage` misreports RAID5/6.
- Source is one host's man pages; family use of a Btrfs root and snapper: not checked.

## Related
- package-history-sources-rpm-zypp-dnf-and-dpkg: zypper actions
- lsof-and-fuser-find-holders-of-a-file-or-mount: busy mount
- btrfs-space-recovery-balance-usage-quota-disable-and-snapshot-delete: the recovery steps and what each costs

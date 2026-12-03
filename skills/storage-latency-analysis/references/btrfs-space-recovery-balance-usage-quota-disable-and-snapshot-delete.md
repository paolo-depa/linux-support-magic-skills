---
id: btrfs-space-recovery-balance-usage-quota-disable-and-snapshot-delete
title: Btrfs space recovery steps and their costs
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [btrfs, snapper]
artifacts: [live]
symptoms: [btrfs balance enospc, balance usage filter, btrfs quota disable]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Btrfs space recovery steps and their costs

## Summary
Reclaim Btrfs space by balancing, deleting snapshots or disabling quotas; each changes state.

## Details
- `<M>` mount point, `<P>` percent, `<N>` snapshot number or range.
- Balance needs a mounted filesystem; without filters it moves everything, slowly.
- `-dusage=<P>` balances only data block groups under that usage; `-dusage=0` reclaims unused ones; helps if balance returns ENOSPC and the filesystem is not too full.
- Balance needs unused work space, else ENOSPC (not a full filesystem).
- Qgroups slow extent processing and, as snapshots scale, commits; not recommended unless used.
- `btrfs quota disable` turns quota off. `snapper delete` removes a snapshot or range; Btrfs normally frees space asynchronously.
- Number cleanup prunes snapshots; `NUMBER_LIMIT` sets how many stay, `NUMBER_CLEANUP` enables it.

CONFIRM WITH HUMAN: `btrfs balance start` rewrites block groups and may return ENOSPC.
CONFIRM WITH HUMAN: `btrfs quota disable` stops quota enforcement.
CONFIRM WITH HUMAN: `snapper delete` removes snapshots permanently.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `btrfs balance start -dusage=<P> <M>` | unverified |
| all | `btrfs quota disable <M>` | unverified |
| all | `snapper delete <N>` | unverified |

## Pitfalls
- `snapper list` marks the mounted snapshot `-`, next-boot default `+`; check before deleting.
- One host's man pages; no page gives an order; families unchecked.

## Related
- package-history-sources-rpm-zypp-dnf-and-dpkg: zypper actions
- btrfs-space-evidence-df-show-usage-and-snapper-list: read space and snapshots before any cleanup

---
id: xfs-metadump-before-repair-flags-dirty-log-and-limits
title: Preserve XFS metadata with xfs_metadump before repair
topic: support-bundles
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [xfs_metadump, xfs_repair, xfs_info]
artifacts: [live]
symptoms: [xfs_metadump anonymized, dirty log blocks xfs_repair]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Preserve XFS metadata with xfs_metadump before repair

## Summary
`xfs_metadump` copies XFS metadata to a file without changing the source.

## Details
- `<D>` device or image, `<I>` destination, `<L>` external log.
- Unmounted or read-only mounted; `-o` turns obfuscation off. By default most names are obfuscated (5 to 8 characters partly, 4 or fewer clear), no data copied.
- The log cannot be obfuscated; if possible mount and unmount first for a clean log, dump again.
- Dirty log: `-o` if names are not sensitive, else tell the recipient.
- External log: v2 format is the default, `-v 2` selects it.
- if `xfs_repair` exits 2 -> dirty log; replay by mounting and unmounting on the same machine class.
- `xfs_repair -n` scans and reports only; repair needs it unmounted.
- `xfs_info` shows geometry; a shutdown field: not checked.
- Last resort if mounting fails: `xfs_repair -L` zeroes the log, losing in-progress metadata; not a step.

CONFIRM WITH HUMAN: mount and unmount replays the log and writes to the filesystem.
CONFIRM WITH HUMAN: `xfs_metadump` writes a possibly large `<I>`; keep the filesystem unmounted.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `xfs_repair -n <D>` | unverified |
| all | `xfs_metadump <D> <I>` | unverified |
| all | `xfs_metadump -v 2 -l <L> <D> <I>` | unverified |

## Pitfalls
- Source is one host's man pages; `-v` on older xfsprogs: not checked.

## Related
- evidence-archive-check-size-and-checksum-before-upload: checksum and size
- xfs-corruption-and-shutdown-lines: kernel shutdown lines

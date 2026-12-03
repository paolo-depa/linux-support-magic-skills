---
id: block-io-error-line-fields
title: Read a block-layer I/O error line and the status word in it
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [I/O error, dev sda, critical medium error, dev dm-0, Failing path, blk_update_request]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read a block-layer I/O error line and the status word in it

## Summary
The block layer logs one line per failed request: a status word, the disk and the start sector. Fields differ by release base.

## Details
- `<DEV>` is the disk name (`sda`, `dm-0`); `<SECTOR>` is where the request starts, not necessarily the bad spot.
- `<STATUS>` comes from `blk_errors` in `block/blk-core.c`. `I/O`, `timeout`, `critical medium`, `critical target` and `protection` are in all seven tagged bases.
- the table drifts: `critical nexus` (v4.18 to v6.4) is `reservation conflict` at v6.8 and v6.12; `device offline` is there at v6.1 and later.
- v4.18 (RHEL 8): `print_req_error: <STATUS> error, dev <DEV>, sector <SECTOR>`.
- v5.14 and v5.15 (RHEL 9, Ubuntu 22.04): `blk_update_request: <STATUS> error, dev <DEV>, sector <SECTOR> op 0x<OP>:(<OPNAME>) flags 0x<F> phys_seg <P> prio class <C>`.
- v6.1 to v6.12: the same without the function name.
- if `<DEV>` is a multipath map -> its target logs `%s: Failing path %s.` at v5.14 and later, `Failing path %s.` at v4.18; the DMWARN prefix is not in the cached sources (unverified).
- the status is the driver's class, not the cause: at v5.14 NVMe maps read error and write fault to `critical medium`, SCSI maps host byte DID_MEDIUM_ERROR to it. Read the driver lines. No cached file sets `timeout`.
- the line is rate limited; a `callbacks suppressed` line carries the count.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "error, dev"` | unverified |
| all | `journalctl -k -g "Failing path"` | unverified |

## Pitfalls
- The function name in front is not stable; filter on `error, dev` and read the status word.
- Look a status word up in `blk_errors` of the matching tag; do not translate it from memory.
- Base tags are evidence; distro kernels backport.

## Related
- scsi-command-failure-and-sense-lines: the SCSI lines for the same request
- nvme-timeout-and-reset-lines: timeouts on an NVMe controller
- xfs-corruption-and-shutdown-lines: what XFS did next

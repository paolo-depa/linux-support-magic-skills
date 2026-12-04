---
id: smartctl-exit-status-bitmask-decode
title: Decode the smartctl exit status bitmask
topic: hardware
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [smartctl]
artifacts: [live]
symptoms: [smartctl exit status 2, smartctl return code, DISK FAILING exit, smartctl bitmask]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Decode the smartctl exit status bitmask

## Summary
`smartctl` returns a bitmask in `$?`: each bit names a different condition, and the set bits add up.

## Details
- `<DEVICE>` is the device path; run with the rights that open the device.
- the page lists these bits for ATA disks; only some may apply to SCSI.
- bit 0: the command line did not parse.
- bit 1: the device did not open, did not return an IDENTIFY DEVICE structure, or is in a low-power mode.
- bit 2: a SMART or other ATA command failed, or a checksum error.
- bit 3: the status check returned `DISK FAILING`.
- bit 4: prefail attributes are at or below threshold.
- bit 5: status `DISK OK`, but some attributes were at or below threshold in the past.
- bit 6: the device error log has records of errors.
- bit 7: the self-test log has records of errors (ATA only).
- if the status is exactly 2 -> only bit 1 is set: an open failure or a low-power device, not a failing disk.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `smartctl -H <DEVICE>; echo $?` | unverified |

## Pitfalls
- Source: smartmontools 7.5 here; other versions, rhel and debian not checked.
- The NVMe meaning of the bits is not checked.
- Bit 7 is ATA only.
- `-n POWERMODE` returns status 2 (bit 1) for a low-power device unless its STATUS argument sets another status.

## Related
- smartctl-first-pass-health-flags-and-exit-status-bits: the first-pass flags

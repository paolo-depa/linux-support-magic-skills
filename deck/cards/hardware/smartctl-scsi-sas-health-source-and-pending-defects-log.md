---
id: smartctl-scsi-sas-health-source-and-pending-defects-log
title: SCSI and SAS health and the background-scan defects log
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [smartctl, lsscsi]
artifacts: [live]
symptoms: [smartctl -H SCSI, Elements in grown defect list, pending defects]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# SCSI and SAS health and the background-scan defects log

## Summary
On a SCSI or SAS disk `smartctl -H` takes health from sense data rather than an ATA status word, and `-l defects` lists LBAs the background scan could not read, possibly before any application reads them.

## Details
- `<DEVICE>` is the SCSI or SAS disk path, e.g. `/dev/sda`; run with rights that open it.
- `-H` health comes from the ASC and ASCQ of the Informal Exceptions log page, and/or from sense data.
- `-a` for SCSI is `-H -i -A -l error -l selftest`.
- `-x` is `-a` plus `-g all`, `-l background`, `-l sasphy`, `-l defects`, `-l envrep`, `-l genstats`, `-l ssd` and `-l zdevstat`.
- `-l defects` prints the LBAs the background scan could not read, with the power-on hours at which it found each.
- the smartctl 7.5 binary holds the label `Elements in grown defect list`; which option prints it and what the count means: not checked.
- `lsscsi -H` lists SCSI hosts and NVMe controllers, not disks; `lsscsi -g` adds the sg node.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `smartctl -H <DEVICE>` | unverified |
| all | `smartctl -x <DEVICE>` | unverified |
| all | `smartctl -l defects <DEVICE>` | unverified |
| all | `lsscsi -g` | unverified |

## Pitfalls
- Source: smartctl(8) and lsscsi(8) here; other versions, rhel and debian not checked.
- The grown defect count and its threshold are not local: read no number into it.
- `lsscsi -H` is hosts, not disks.
- `-l defects` on an ATA disk reads a different log, the ATA Pending Defects log.

## Related
- scsi-command-failure-and-sense-lines: the kernel-log side
- multipath-state-marginal-path-settings-and-multipathd-show: path state

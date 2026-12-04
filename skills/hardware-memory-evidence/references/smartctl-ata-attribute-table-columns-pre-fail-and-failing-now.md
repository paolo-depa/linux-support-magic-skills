---
id: smartctl-ata-attribute-table-columns-pre-fail-and-failing-now
title: Read the smartctl ATA attribute table and WHEN_FAILED
topic: hardware
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [smartctl]
artifacts: [live]
symptoms: [smartctl -A output, WHEN_FAILED FAILING_NOW, Pre-fail attribute]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Read the smartctl ATA attribute table and WHEN_FAILED

## Summary
`smartctl -A` on ATA prints the SMART attribute table, a normalized `VALUE` and `THRESH` per row; `VALUE` against `THRESH`, shown in `WHEN_FAILED`, tells whether a row has failed, not a high raw number.

## Details
- `<DEVICE>` is the ATA disk path, e.g. `/dev/sda`; run it with rights that open the device.
- attributes number 1 to 253; a row has `RAW_VALUE`, `VALUE` (normalized), `THRESH`, `WORST`, `TYPE`, `UPDATED` and `WHEN_FAILED`.
- smartctl only reports firmware values; it does not convert raw to normalized, and raw units are vendor-specific.
- if `VALUE` <= `THRESH` -> the attribute has failed: for a pre-failure type, failure is pending; for an old-age type, end of product life by wear.
- `TYPE` is pre-failure (printed `Pre-fail`) or old age; `Pre-fail` alone does not mean imminent failure, only `VALUE` at or below `THRESH` counts.
- `WHEN_FAILED`: `FAILING_NOW` = at or below threshold now; `In_the_past` = only the worst was; `-` = never.
- `WORST` is the smallest normalized value since SMART was enabled; some vendors raise it for rate-type.
- smartmontools 7.5 defaults: ID 5 `Reallocated_Sector_Ct`, 197 `Current_Pending_Sector`, 199 `UDMA_CRC_Error_Count`; meanings are not local.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `smartctl -A <DEVICE>` | unverified |

## Pitfalls
- Source is smartctl(8) and the drive database of smartmontools 7.5 on this host; other versions and rhel and debian were not checked.
- A high raw value alone is not a failure; names differ per model.

## Related
- scsi-command-failure-and-sense-lines: kernel-log side
- block-io-error-line-fields: block-layer line

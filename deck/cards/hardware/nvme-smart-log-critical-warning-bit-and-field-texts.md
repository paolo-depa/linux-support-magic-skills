---
id: nvme-smart-log-critical-warning-bit-and-field-texts
title: NVMe SMART log critical-warning bits and fields
topic: hardware
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [nvme]
artifacts: [live]
symptoms: [critical_warning, avail_spare, percent_used, media_errors]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# NVMe SMART log critical-warning bits and fields

## Summary
The SMART/Health log, Log Identifier 02h, holds a `critical_warning` bit mask and usage fields below. `nvme log smart <DEVICE>` prints it; `<DEVICE>` is the NVMe controller device or a namespace block device.

## Details
- Bits show current state, not persistent. 0 available spare below threshold; 1 temperature at or above the over-temperature or at or below the under-temperature threshold; 2 reliability degraded by significant media-related errors or an internal error; 3 all media read-only; 4 volatile memory backup failed, only with such a device; 5 persistent memory region read-only or unreliable.
- `temperature` is a composite in Kelvins.
- `avail_spare` is a normalized 0 to 100 percentage of remaining spare capacity.
- `spare_thresh` is a normalized percentage; an event may complete when spare falls below it; 101 to 255 are reserved.
- `percent_used` is a vendor-specific life-used estimate; 100 means the estimated endurance is consumed, which may not indicate a failure; above 254 shows as 255.
- `media_errors` counts unrecovered data integrity errors.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nvme log smart <DEVICE>` | unverified |

## Pitfalls
- Source: libnvme `types.h` and kernel `nvme.h`, upstream master text; distro kernels and packages not checked.
- The nvme 3.2 binary on one host holds `available_spare` and `percentage_used`; the header has `avail_spare` and `percent_used`; output not checked, needs root.
- The header text gives no advice on what to do when a bit is set.

## Related
- nvme-cli-smart-log-critical-warning-and-command-names: commands and bit names

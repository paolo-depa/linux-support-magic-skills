---
id: sg-ses-read-pages-es-ed-and-join-for-enclosure-state
title: Read SES enclosure pages with sg_ses and join them
topic: hardware
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [sg_ses, lsscsi]
artifacts: [live]
symptoms: [sg_ses, enclosure slot status, lsscsi -g, SES device not found]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Read SES enclosure pages with sg_ses and join them

## Summary
A SES device answers diagnostic pages (dpages) that show enclosure elements; `--join` merges the element pages into one view.

## Details
- a SES device is a dedicated enclosure processor (type 13, 0xd) or a disk whose INQUIRY has the EncServ bit.
- `lsscsi` lists a type-0xd unit; `lsscsi -g` adds the sg node.
- `<DEVICE>` is the SES or sg node.
- `sg_ses <DEVICE>` with no option lists the supported dpages.
- pages: `es`/`ec` Enclosure Status/Control 0x2, `ed` Element Descriptor 0x7, `cf` Configuration 0x1, `aes` Additional Element Status 0xa.
- `ed` holds the descriptor names that `--descriptor` matches; support is optional and names may be unhelpful, e.g. all "0".
- `--join` groups Element Descriptor, Enclosure Status and Additional Element Status.
- a read sends RECEIVE DIAGNOSTIC RESULTS; a change sends SEND DIAGNOSTIC.
- `--readonly` opens read-only; the default is read-write.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `lsscsi -g` | unverified |
| all | `sg_ses --readonly <DEVICE>` | unverified |
| all | `sg_ses --readonly --page=es <DEVICE>` | unverified |
| all | `sg_ses --readonly --join <DEVICE>` | unverified |

## Pitfalls
- Source: sg_ses(8) and lsscsi(8) here; other versions, rhel and debian not checked.
- Some RAID controllers hide the SES node; the page names a controller-specific expose command, a human change.
- This host has no enclosure; no sg_ses output was captured.

## Related
- scsi-command-failure-and-sense-lines: the kernel-log side
- support-state-facts-to-record-before-escalation: record

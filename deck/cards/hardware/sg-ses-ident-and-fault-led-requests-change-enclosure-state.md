---
id: sg-ses-ident-and-fault-led-requests-change-enclosure-state
title: Request a SES ident LED for a disk slot
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sg_ses, lsscsi]
artifacts: [live]
symptoms: [ident LED, locate LED, sg_ses --set=ident, enclosure LED]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Request a SES ident LED for a disk slot

## Summary
A request to flash a locator LED on a disk tray goes through the RQST IDENT field, named `ident` (or `locate`). `--set=ident` and `--clear=ident` change enclosure state; confirm the slot first.

## Details
- `<DEVICE>` is the SES or sg node; `lsscsi -g` lists a type-0xd unit and adds its sg node.
- `<DESCRIPTOR>` is an `ed` page name for `--descriptor`; `<N>` is a device slot number for `--dev-slot-num`, found in the Additional Element Status page.
- `ed` holds the names.
- `--set=STR` and `--clear=STR` change an Enclosure Control field, imply `--control` and need an index option.
- changing a page is typically a read-modify-write cycle: read, change, write back.

## Commands
CONFIRM WITH HUMAN: sets the RQST IDENT field for the named slot, so that tray's locator LED may flash.
CONFIRM WITH HUMAN: clears the RQST IDENT field for the named slot, so the locator LED stops.

| Family | Command | Verified |
| - | - | - |
| all | `sg_ses --descriptor=<DESCRIPTOR> --set=ident <DEVICE>` | unverified |
| all | `sg_ses --dev-slot-num=<N> --clear=ident <DEVICE>` | unverified |

## Pitfalls
- Source: sg_ses(8) and lsscsi(8) here; other versions, rhel and debian not checked.
- The page's descriptor and slot numbers are examples, not defaults; find the real value.
- `fault` is an acronym for Device slot and Array device slot; its LED effect is not checked.
- Other LED-control tools and per-family patterns have no local source; not checked.
- No enclosure on this host; nothing captured.

## Related
- sg-ses-read-pages-es-ed-and-join-for-enclosure-state: read the pages
- support-state-facts-to-record-before-escalation: record before escalation

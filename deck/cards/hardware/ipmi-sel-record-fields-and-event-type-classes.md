---
id: ipmi-sel-record-fields-and-event-type-classes
title: SEL record fields and event-type classes
topic: hardware
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [ipmitool]
artifacts: [live]
symptoms: [sel record layout, event type code]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# SEL record fields and event-type classes

## Summary
`ipmitool` reads each SEL entry as a 16-byte record and prints it by type. It gives field order and classes, not event meanings.

## Details
- `<COUNT>` = a number of newest SEL entries. Record byte `n` = reply byte `n+2`; bytes 0-1 record ID (low first), byte 2 type.
- Standard (below 0xC0): 3-6 timestamp (4, low first), 7-8 gen ID (2), 9 EvM rev, 10 sensor type, 11 sensor num, 12 event type (low 7 bits) + direction (top bit), 13-15 event data (3).
- Class: below 0xC0 standard, 0xC0-0xDF OEM timestamped, 0xE0+ OEM non-timestamped; `-v` labels the two OEM classes.
- OEM timestamped: timestamp 3-6, 3-byte manufacturer ID 7-9 (printed byte 9 first), then OEM bytes; non-timestamped: only OEM bytes.
- Event type (low 7 bits): 0 Unspecified, 1 Threshold, 0x02-0x0B Generic Discrete, 0x6F Sensor-specific Discrete, 0x70-0x7F OEM, else Reserved.
- Direction: 0 `Asserted`/`Assertion Event`, 1 `Deasserted`/`Deassertion Event`.
- Default list (not `-v`): timestamp below 0x20000000 (type below 0xE0) prints `Pre-Init`, not a date; `-v` prints a date.
- Type 0xF0 prints as a Linux kernel panic, string up to 11 characters; kernel write `not checked`.
- `-v` adds labels to each field and a Description.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ipmitool sel list last <COUNT>` | unverified |
| all | `ipmitool -v sel list last <COUNT>` | unverified |

## Pitfalls
- Sensor types, event offsets and meanings `not checked`; not in the source read.
- Vendor decoders print vendor event text; this card names none.
- Source: `master` `ipmitool` `ipmi_sel.c` and man template; distro packages `not checked`.

## Related
- ipmi-bmc-in-band-access-and-sel-read-first-pass: in-band access and SEL reads

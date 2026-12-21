---
id: ipmi-sel-read-triage-clock-and-clear
title: BMC SEL read, triage, SEL clock and clear with ipmitool
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ipmitool]
artifacts: [live]
symptoms: [BMC event log entries, SEL shows Pre-Init, BMC log time is wrong, clear the BMC event log]
verified: unverified
risk: disruptive
updated: 2026-12-04
sources: [https://raw.githubusercontent.com/ipmitool/ipmitool/master/doc/ipmitool.1.in, https://raw.githubusercontent.com/ipmitool/ipmitool/master/lib/ipmi_sel.c]
---

# BMC SEL read, triage, SEL clock and clear with ipmitool

## Summary
The BMC keeps a System Event Log (SEL) of hardware events. This card reads and triages it with `ipmitool`; clear and clock set stay with a human.

## Details
- `<COUNT>` = a number of SEL entries (0 = all); `<TIME>` = the clock value `sel time set` takes, format `not checked`.
- `sel info`: version, entries, free space, percent used, last add/del time, overflow, supported cmds.
- `sel elist`: SEL entries with the sensor that caused each; `sel elist last <COUNT>`: the newest `<COUNT>`.
- `sel time get`: SEL clock; the man page says entry times show `Pre-Init` when the clock needs setting.
- if `sel time get` or entries show `Pre-Init` -> the clock needs setting, a human step; read the sensor and event text, not the time.
- if `sel info` shows overflow -> record percent used and free space before any change.

## Commands

CONFIRM WITH HUMAN: `sel clear` deletes every SEL entry; it cannot be undone.
CONFIRM WITH HUMAN: `sel time set` changes the SEL clock.

| Family | Command | Verified |
| - | - | - |
| all | `ipmitool sel info` | unverified |
| all | `ipmitool sel elist` | unverified |
| all | `ipmitool sel elist last <COUNT>` | unverified |
| all | `ipmitool sel time get` | unverified |
| all | `ipmitool sel clear` | unverified |
| all | `ipmitool sel time set <TIME>` | unverified |

## Pitfalls
- Adding or deleting SEL records is also a human step; no command is named here.
- `sel elist` can be slow.
- Source: `master` man template and `ipmi_sel.c`; distro packages `not checked`.

## Related
- ipmi-bmc-in-band-access-and-sel-read-first-pass: in-band access
- ipmi-sel-record-fields-and-event-type-classes: SEL record layout
- mce-and-apei-ghes-hardware-error-lines: machine-check lines
- edac-memory-ce-and-ue-lines-and-counters: memory errors
- pcie-aer-error-report-lines: PCIe AER lines

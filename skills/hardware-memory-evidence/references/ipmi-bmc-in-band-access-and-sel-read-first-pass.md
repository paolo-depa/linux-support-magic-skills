---
id: ipmi-bmc-in-band-access-and-sel-read-first-pass
title: BMC in-band SEL access with ipmitool
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ipmitool]
artifacts: [live]
symptoms: [sel info, sdr elist]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# BMC in-band SEL access with ipmitool

## Summary
The BMC (Baseboard Management Controller) exposes a System Event Log (SEL) and sensor records. `ipmitool` reads them in-band through the kernel IPMI driver and `/dev/ipmi*`.

## Details
- Modules: `ipmi_msghandler` messages, `ipmi_devintf` userland, `ipmi_si` KCS/SMIC/BT.
- Node: `/dev/ipmi0`, or `/dev/ipmi/0` with udev; the user running `ipmitool` must be able to open it, permissions `not checked`.
- `sel info`: information about the SEL and its contents.
- `sel elist [last <COUNT>]`: SEL, causing sensor; `last` = the most recent `<COUNT>` entries (`<COUNT>` = a number of SEL entries; 0 = all).
- `sel time get`: SEL clock; `Pre-Init Time-stamp` in entry times = the SEL clock needs setting (human step, see Pitfalls).
- `sdr elist`: sensor name, reading, status, number, entity id and instance, asserted discrete states; default types full and compact only.
- `mc info`: device and firmware revision, IPMI version, manufacturer ID.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ipmitool sel info` | unverified |
| all | `ipmitool sel elist` | unverified |
| all | `ipmitool sel elist last <COUNT>` | unverified |
| all | `ipmitool sel time get` | unverified |
| all | `ipmitool sdr elist` | unverified |
| all | `ipmitool mc info` | unverified |

## Pitfalls
- State changes for the human: `sel clear` (cannot be undone), add/delete SEL records, `sel time set`, `sdr fill` (clears SDR), `mc reset`, `mc setenables`, `chassis`/`power`, `modprobe`/`hotmod`.
- `elist` can be slow; `-I open` = OpenIPMI; default interface `not checked`.
- Source: `master` `ipmitool` man template and `ipmi.rst`; host modules; rhel, sles, debian packages `not checked`.

## Related
- mce-and-apei-ghes-hardware-error-lines: machine-check and APEI/GHES error lines
- edac-memory-ce-and-ue-lines-and-counters: memory error lines and counters
- pcie-aer-error-report-lines: PCIe AER error report lines

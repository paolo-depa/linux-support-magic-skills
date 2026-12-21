---
id: ipmi-bmc-in-band-access-and-sel-read-first-pass
title: BMC in-band access and first sensor read with ipmitool
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ipmitool]
artifacts: [live]
symptoms: [cannot open /dev/ipmi0, no BMC access from inside the OS, read BMC sensor values on the host, ipmi driver not loaded]
verified: unverified
risk: read-only
updated: 2026-12-04
sources: [https://raw.githubusercontent.com/ipmitool/ipmitool/master/doc/ipmitool.1.in, https://raw.githubusercontent.com/torvalds/linux/master/Documentation/driver-api/ipmi.rst]
---

# BMC in-band access and first sensor read with ipmitool

## Summary
The BMC (Baseboard Management Controller) answers requests from the host through the kernel IPMI driver. `ipmitool` uses that in-band path to read the BMC identity and sensor records.

## Details
- Modules: `ipmi_msghandler` messages, `ipmi_devintf` userland, `ipmi_si` KCS/SMIC/BT.
- Node: `/dev/ipmi0`, or `/dev/ipmi/0` with udev; the user must be able to open it, permissions `not checked`.
- `sdr elist`: sensor name, reading, status, number, entity id and instance, asserted discrete states; default types full and compact only.
- `mc info`: device and firmware revision, IPMI version, manufacturer ID.
- if `/dev/ipmi0` does not exist -> the kernel IPMI driver is not loaded; loading the modules is a human step (see Pitfalls).
- if the node exists but cannot be opened -> check its permissions and the user; the rule is `not checked` here.
- if `sdr elist` lists a sensor with asserted discrete states -> record its name, number and entity id.
- if the sensor you need is missing -> it may be a type outside the default full and compact set; other types are `not checked`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ipmitool sdr elist` | unverified |
| all | `ipmitool mc info` | unverified |

## Pitfalls
- State changes for the human: `sdr fill` (clears SDR), `mc reset`, `mc setenables`, `chassis`/`power`, `modprobe`/`hotmod`.
- `-I open` = OpenIPMI; default interface `not checked`.
- Source: `master` `ipmitool` man template and `ipmi.rst`; host modules; rhel, sles, debian packages `not checked`.

## Related
- ipmi-sel-read-triage-clock-and-clear: reading, triaging and clearing the SEL
- sg-ses-read-pages-es-ed-and-join-for-enclosure-state: enclosure status pages with sg_ses

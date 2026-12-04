---
id: smartctl-first-pass-health-flags-and-exit-status-bits
title: smartctl first pass: -H, -x, --scan and exit bits
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [smartctl]
artifacts: [live]
symptoms: [smartctl -H, DISK FAILING, Permission denied]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# smartctl first pass: -H, -x, --scan and exit bits

## Summary
`smartctl -H` prints health status; the exit status is a bitmask: open failure and failing disk both give non-zero.

## Details
- `<DEVICE>` is the device path; run with rights that open it.
- `-H` failing: already failed or failure predicted within 24 hours.
- `-H` source per interface: ATA SMART RETURN STATUS command, SCSI ASC and ASCQ from the Informal Exceptions log page or sense data, NVMe Critical Warning byte of the SMART/Health log.
- `-x` prints all SMART and non-SMART info; `-a` expands to a different option set per interface and is no longer recommended for ATA: it does not enable the options that need 48-bit ATA commands.
- `--scan` lists devices with type and protocol.
- `-n POWERMODE` (`never`, `sleep`, `standby` or `idle`) makes smartctl exit before checks when the disk is in that low-power mode, so it is not spun up; it may need `-d TYPE`, the device type. Default exit status 2 in that case.
- exit status bits, as the page lists them for ATA: bit 0 command line did not parse, 1 open failed or low-power mode, 2 command or checksum error, 3 `DISK FAILING`, 4 prefail at or below threshold, 5 at or below threshold in the past, 6 error log has errors, 7 self-test log has errors (ATA only); some may also apply to SCSI; NVMe not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `smartctl -H <DEVICE>` | unverified |
| all | `smartctl -x <DEVICE>` | unverified |
| all | `smartctl --scan` | unverified |
| all | `smartctl -n standby <DEVICE>` | unverified |

## Pitfalls
- Source: smartmontools 7.5 here; other versions, rhel and debian not checked.
- No open rights: `Permission denied`, exit status 2 (bit 1 set), an open failure, not a disk fault.
- CONFIRM WITH HUMAN: `-t TEST`, `-s on|off`, `-o on|off` and `-X` change the device (run a self-test, switch SMART, switch automatic offline test, abort a self-test); they are not read-only.

## Related
- d-state-storage-wait-causes-and-first-evidence: hangs
- support-state-facts-to-record-before-escalation: record

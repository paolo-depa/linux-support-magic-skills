---
id: smartctl-first-pass-health-flags-and-exit-status-bits
title: "smartctl first pass: -H, -x and --scan"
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

# smartctl first pass: -H, -x and --scan

## Summary
`smartctl -H` prints the health status, `-x` prints all SMART and non-SMART information and `--scan` lists devices with type and protocol.

## Details
- `<DEVICE>` is the device path; run with the rights that open the device.
- `-H` failing: already failed or failure predicted within 24 hours.
- `-H` source per interface: ATA SMART RETURN STATUS, SCSI ASC and ASCQ from the Informal Exceptions log page or sense data, NVMe Critical Warning byte.
- `-x` prints all SMART and non-SMART information; `-a` expands to a different option set per interface and is no longer recommended for ATA: it does not enable the options that need 48-bit ATA commands.
- `-n POWERMODE` (`never`, `sleep`, `standby`, `idle`) exits before checks in that low-power mode, avoiding a spin-up; it may need `-d TYPE`. Status is 2 unless changed.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `smartctl -H <DEVICE>` | unverified |
| all | `smartctl -x <DEVICE>` | unverified |
| all | `smartctl --scan` | unverified |
| all | `smartctl -n standby <DEVICE>` | unverified |

## Pitfalls
- Source: smartmontools 7.5 here; other versions, rhel and debian not checked.
- No open rights: `Permission denied`, exit status 2, an open failure and not a disk fault.
- CONFIRM WITH HUMAN: `-t TEST`, `-s on|off`, `-o on|off` and `-X` change the device (run a self-test, switch SMART, switch automatic offline test, abort a self-test); they are not read-only.

## Related
- smartctl-exit-status-bitmask-decode: decode the exit status bits
- d-state-storage-wait-causes-and-first-evidence: hangs
- support-state-facts-to-record-before-escalation: record

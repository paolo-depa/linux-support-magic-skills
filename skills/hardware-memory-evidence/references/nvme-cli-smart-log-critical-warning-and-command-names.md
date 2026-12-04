---
id: nvme-cli-smart-log-critical-warning-and-command-names
title: NVMe SMART log and critical warnings
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nvme, smartctl]
artifacts: [live]
symptoms: [critical_warning, nvme smart-log]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# NVMe SMART log and critical warnings

## Summary
`nvme log smart <DEVICE>` prints the SMART/Health log; first byte `critical_warning` is a bit mask that `smartctl -H` reads. `<DEVICE>` is `/dev/nvme0` or `/dev/nvme0n1`. `<ENTRIES>` is the error-log count, default 64.

## Details
- Set bit n names the bit-n fault (libnvme names); 0 means none.
- bit 0 `NVME_SMART_CRIT_SPARE`
- bit 1 `NVME_SMART_CRIT_TEMPERATURE`
- bit 2 `NVME_SMART_CRIT_DEGRADED` (kernel `nvme.h`: `NVME_SMART_CRIT_RELIABILITY`)
- bit 3 `NVME_SMART_CRIT_MEDIA`
- bit 4 `NVME_SMART_CRIT_VOLATILE_MEMORY`
- bit 5 `NVME_SMART_CRIT_PMR_RO` (Persistent Memory Region; kernel `nvme.h`: no bit-5 name)
- smartctl 7.5 has six texts, in order: spare, temperature, reliability, read-only media, failed backup, persistent region; they match these bits by meaning, its own bit mapping not checked.
- Here `/sys/class/nvme/nvme0/hwmon1/temp1_input` was readable without root; the hwmon number may differ; other hosts not checked.
- Without root, `nvme log smart` gives `Permission denied`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nvme list` | unverified |
| all | `nvme log smart <DEVICE>` | unverified |
| all | `nvme smart-log <DEVICE>` | unverified |
| all | `nvme log error <DEVICE> -e <ENTRIES>` | unverified |
| all | `smartctl -H <DEVICE>` | unverified |

## Pitfalls
- Source: Tumbleweed pages (nvme-cli 3.2, smartmontools 7.5), libnvme `types.h` and kernel `nvme.h`, master; `smart-log`/`error-log` are deprecated aliases; distro kernels and packages not checked.
- The nvme-cli 3.2 page says `smart-log` was the form before 3.0; the first version with `nvme log smart`: not checked.

## Related
- nvme-smart-log-critical-warning-bit-and-field-texts: bit and field texts
- nvme-timeout-and-reset-lines: resets
- smartctl-first-pass-health-flags-and-exit-status-bits: smartctl first pass
- smartctl-exit-status-bitmask-decode: exit status bits
- nvme-of-subsystem-paths-ana-state-and-reconnect-options: fabrics
- pcie-aer-error-report-lines: link errors

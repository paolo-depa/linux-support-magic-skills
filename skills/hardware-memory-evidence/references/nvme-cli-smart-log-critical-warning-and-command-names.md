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
- Set bit n names the bit-n fault (kernel header names, upstream master); 0 means none.
- bit 0 `NVME_SMART_CRIT_SPARE`
- bit 1 `NVME_SMART_CRIT_TEMPERATURE`
- bit 2 `NVME_SMART_CRIT_RELIABILITY`
- bit 3 `NVME_SMART_CRIT_MEDIA`
- bit 4 `NVME_SMART_CRIT_VOLATILE_MEMORY`
- smartctl 7.5 holds six texts in this order: spare, temperature, reliability, read-only media, failed backup, persistent region; the first five match the header order only, the sixth has no header bit; the mapping of bits to texts is not checked.
- The nvme binary holds `available_spare`, `percentage_used`; the header has `avail_spare`, `percent_used`; output not checked (needs root).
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
- Source: Tumbleweed pages (nvme-cli 3.2, smartmontools 7.5) and upstream `include/linux/nvme.h`; `smart-log`/`error-log` are deprecated aliases; distros not checked.
- The nvme-cli 3.2 page says `smart-log` was the form before 3.0; the first version with `nvme log smart`: not checked.

## Related
- nvme-timeout-and-reset-lines: resets
- smartctl-first-pass-health-flags-and-exit-status-bits: smartctl first pass
- smartctl-exit-status-bitmask-decode: exit status bits
- nvme-of-subsystem-paths-ana-state-and-reconnect-options: fabrics
- pcie-aer-error-report-lines: link errors

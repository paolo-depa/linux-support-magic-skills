---
id: nvme-of-subsystem-paths-ana-state-and-reconnect-options
title: Read NVMe subsystem paths, the ANA log and reconnect options
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nvme]
artifacts: [live]
symptoms: [nvme list-subsys, nvme ana-log deprecated]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Read NVMe subsystem paths, the ANA log and reconnect options

## Summary
`nvme list-subsys` shows each NVMe subsystem with its controllers; `nvme log ana` reads the ANA log page of one controller. This card runs no `nvme connect`.

## Details
- `<CTRL_DEV>` is a controller character device such as `/dev/nvme0`.
- `nvme list-subsys` scans sysfs for subsystems and returns their controllers. `nvme log ana <CTRL_DEV>` prints the ANA log page; `-g` omits namespaces.
- `nvme ana-log` is a deprecated alias of `nvme log ana`, kept for scripts written for nvme-cli older than 3.0. Older versions offering only that name: not checked.
- `nvme connect -l` (`--ctrl-loss-tmo`) is the maximum seconds to retry reconnects after controller loss; `-c` (`--reconnect-delay`) the seconds before a reconnect attempt. The page gives no default.
- On one PCIe host (openSUSE Tumbleweed, kernel 7.3.5) `/sys/module/nvme_core/parameters/multipath` and `/sys/class/nvme/nvme0/state` and `transport` exist. A fabrics host: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nvme list-subsys` | unverified |
| all | `nvme log ana <CTRL_DEV>` | unverified |
| all | `nvme ana-log <CTRL_DEV>` | unverified |
| all | `cat /sys/module/nvme_core/parameters/multipath` | unverified |
| all | `cat /sys/class/nvme/nvme0/state /sys/class/nvme/nvme0/transport` | unverified |

## Pitfalls
- ANA state names and reconnect defaults are not in the local pages: not checked.
- Evidence is man pages and one host; families: not checked.

## Related
- nvme-timeout-and-reset-lines: kernel lines
- multipath-state-marginal-path-settings-and-multipathd-show: the device-mapper topology and path states over these

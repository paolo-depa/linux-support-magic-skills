---
id: multipath-state-marginal-path-settings-and-multipathd-show
title: Read multipath path state and marginal-path settings
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [multipath, multipathd]
artifacts: [live]
symptoms: [multipath path flapping, path in delayed state]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Read multipath path state and marginal-path settings

## Summary
`multipath -ll` shows the topology, `multipathd show paths` each path's state. Marginal-path settings hold back or regroup intermittent paths.

## Details
- `multipath -l` reads sysfs and the device mapper; `-ll` adds checkers.
- `multipathd show paths format` takes path wildcards: `%d` sysfs name, `%w` WWID, `%t` device-mapper state, `%T` checker state, `%M` marginal or normal, `%m` its multipath device.
- if `%T` shows `delayed` -> the path looks usable but is held back for marginal checking.
- Marginal check keys: `marginal_path_double_failed_time`, `marginal_path_err_sample_time`, `marginal_path_err_rate_threshold`, `marginal_path_err_recheck_gap_time`. The first acts only when the other three are set; the threshold is a permillage.
- `san_path_err_threshold`, `san_path_err_forget_rate`, `san_path_err_recovery_time` form the older method.
- `marginal_pathgroups` `on` or `fpin`: a marginal path goes to a separate pathgroup, not held back.

## Commands
CONFIRM WITH HUMAN: `multipathd reconfigure` rereads the configuration and reloads changed maps, which can alter live paths.

| Family | Command | Verified |
| - | - | - |
| all | `multipath -ll` | unverified |
| all | `multipathd show paths format "%d %w %t %T %M %m"` | unverified |
| all | `multipathd reconfigure` | unverified |

## Pitfalls
- The page lists FPIN as a third method; its details: not checked.
- Evidence is one host's man pages; families: not checked.

## Related
- block-io-error-line-fields: the `Failing path` line
- scsi-command-failure-and-sense-lines: the SCSI result and sense behind a failed path
- nvme-of-subsystem-paths-ana-state-and-reconnect-options: NVMe-oF path and ANA state beside the device-mapper view

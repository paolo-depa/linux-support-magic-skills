---
id: systemd-boot-targets-and-required-versus-wanted-units
title: Boot targets and required versus wanted units
topic: system-log
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [systemctl]
artifacts: [kernel-log]
symptoms: [systemctl is-system-running degraded, failed required unit, local-fs.target failed]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Boot targets and required versus wanted units

## Summary
systemd starts `default.target` at boot and pulls in the rest through unit dependency lines. `Requires=` versus `Wants=` decides whether one failure stops the units that depend on it.

## Details
- `default.target` is the unit started at bootup, usually aliased to `multi-user.target` or `graphical.target` (host systemd.special(7)).
- `Wants=` is weak: a listed unit that fails leaves the transaction valid; `Requires=` with `After=` on the same unit keeps the caller from starting when the listed unit fails (host systemd.unit(5)).
- requirement dependencies do not set order; `After=` and `Before=` do (host systemd.unit(5)).
- `emergency.target` starts a shell on the main console and pulls in no other services or mounts (host systemd.special(7)).
- a failed check on a required filesystem is a documented way into `emergency.target` (host systemd.special(7)).
- on one checked host (systemd 262.2), `local-fs.target` sets `OnFailure=emergency.target`; host file only.
- `list-dependencies` shows required and wanted units; `list-jobs --after` shows, for each job, which other jobs wait for it (host systemctl(1)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `systemctl list-dependencies local-fs.target` | unverified |
| all | `systemctl list-jobs --after` | unverified |

## Pitfalls
- The page states the start-blocking rule only for `Requires=` together with `After=`; `Requires=` alone sets no order.

## Related
- log-emergency-and-rescue-entry: the log before the emergency shell
- log-unit-result-strings: the `Result` value of a failed unit
- fstab-nofail-and-device-timeout-against-emergency-mode: `nofail` makes a mount wanted
- failed-unit-triage-is-system-running-and-systemctl-failed: failed units after boot

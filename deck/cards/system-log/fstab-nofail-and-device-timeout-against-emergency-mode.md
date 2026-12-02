---
id: fstab-nofail-and-device-timeout-against-emergency-mode
title: Keep an offline data disk out of emergency mode
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [findmnt]
artifacts: [kernel-log]
symptoms: [emergency mode after a disk is offline, failed to mount at boot, add nofail to fstab]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Keep an offline data disk out of emergency mode

## Summary
systemd makes a mount unit from each `/etc/fstab` entry at boot, so a missing non-root disk can hold the boot into emergency mode.

## Details
- `/etc/fstab` entries become mount units at boot and on a manager reload (host systemd.mount(5)).
- `nofail` makes a mount only wanted, not required, by `local-fs.target` or `remote-fs.target`, so boot continues without it (host systemd.mount(5)).
- `x-systemd.device-timeout=` waits for a device to appear; `x-systemd.mount-timeout=` waits for the mount command (host systemd.mount(5)).
- both options work only in `/etc/fstab` and are ignored in a unit `Options=` (host systemd.mount(5)).
- the default device wait is 90 s on the page (`DefaultDeviceTimeoutSec=`, host systemd-system.conf(5)); other releases not checked.
- `findmnt --verify` checks `/etc/fstab` parsability and usability (host findmnt(8)); run it before the edit and again after.
- add the options to a non-root data entry only, not `/` or `/usr`; `10s` is a valid time.

## Commands
CONFIRM WITH HUMAN: editing `/etc/fstab` changes how the next boot mounts that entry; `systemctl daemon-reload` reruns the generators and reloads all unit files.

| Family | Command | Verified |
| - | - | - |
| all | `findmnt --verify --fstab` | unverified |
| all | `systemctl daemon-reload` | unverified |

## Pitfalls
- `nofail` stops the boot being held, not the mount from failing: the mount unit can still end up failed. A timeout only bounds the wait.
- fstab(5) words `nofail` only as no error for an absent device; boot order is systemd.mount(5).

## Related
- log-emergency-and-rescue-entry: the log before the emergency shell
- systemd-boot-targets-and-required-versus-wanted-units: wanted versus required
- failed-unit-triage-is-system-running-and-systemctl-failed: failed units

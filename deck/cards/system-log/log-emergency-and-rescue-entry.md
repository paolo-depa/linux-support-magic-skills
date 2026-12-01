---
id: log-emergency-and-rescue-entry
title: What the log shows before a boot drops to emergency or rescue mode
topic: system-log
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemctl]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [boot drops to emergency mode, welcome to emergency mode, rescue mode after boot, boot stops with a failed mount, systemctl is-system-running maintenance]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# What the log shows before a boot drops to emergency or rescue mode

## Summary
systemd enters `emergency.target` when a check on a required filesystem fails or when the kernel command line asks for it; `rescue.target` is the less reduced single-user mode. The journal of that boot should show the unit that failed before the shell appeared. Read it; do not repair here.

## Details
- `emergency.target` starts an emergency shell on the main console and pulls in no other services or mounts; it is used when a check on a required filesystem fails and boot cannot continue (systemd.special(7), host man page).
- `rescue.target` pulls in the base system and all mounts, then a rescue shell; select it with `systemd.unit=rescue.target`.
- if `systemctl is-system-running` prints `maintenance` -> a rescue or emergency target is active, not a normal multi-user boot.
- if the boot fell to emergency after a mount -> the journal before the shell names the mount unit and its error; record that unit first.
- A mount with `nofail` is wanted, not required: boot continues whether or not it mounts (systemd.mount(5), host man page).
- A failed `fsck` on a required filesystem is a documented trigger; its message wording is not checked.
- `<BOOT>` is a boot offset: `0` in the emergency shell, `-1` after a reboot (needs a saved journal).
- Repairs (fstab, `nofail`, fsck) change state: out of scope.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --boot=<BOOT> -p err --no-pager` | unverified |
| all | `systemctl --failed` | unverified |
| all | `systemctl is-system-running` | unverified |

## Pitfalls
- Whether a command-line choice lasts beyond one boot depends on where it was set; not checked.

## Related
- log-journalctl-previous-boot-and-saved-journal: reading the failed boot
- log-initramfs-and-early-boot: failure before the real root is mounted

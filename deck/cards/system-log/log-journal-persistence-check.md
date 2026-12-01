---
id: log-journal-persistence-check
title: Check whether the journal survives a reboot
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemd-analyze]
artifacts: [sosreport, supportconfig]
symptoms: [journal lost after reboot, no persistent journal, previous boot log missing, only one boot in journal]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Check whether the journal survives a reboot

## Summary
An earlier boot can be read only if journald stored it on disk. Check the boot list, the directory and the storage setting first.

## Details
- `Storage=` in journald.conf(5) is `persistent`, `volatile`, `auto` or `none`. `auto` stores on disk only if `/var/log/journal` exists, else in memory (`/run/log/journal`). `none` stores nothing.
- Unset means the build default; what each family ships is not checked.
- Settings are `/etc/systemd/journald.conf` plus drop-ins in `journald.conf.d` (also in `/run/systemd`, `/usr/lib/systemd`); the last in name order wins (systemd 262 man page; drop-in support on older releases not checked).
- Size limits (`SystemMaxUse=` etc.) delete archived files only.
- if `--list-boots` as root shows one line -> nothing older is stored.
- if `/var/log/journal` is missing and the effective `Storage=` is `auto` -> the journal was in memory and the earlier boot is gone; use text logs. `persistent` creates the directory.
- if the directory exists but one boot is listed -> look for `Storage=volatile` or `none`, a size limit, `MaxRetentionSec=`.
- Creating the directory keeps future boots only and changes the host; a human decides.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | unverified |
| all | `ls -ld /var/log/journal /run/log/journal` | unverified |
| all | `systemd-analyze cat-config systemd/journald.conf` | unverified |

## Pitfalls
- The effective `Storage=` comes from the build default plus every drop-in: read the merged result, not only the main file.
- `cat-config` is not checked on older releases; else read the files by hand.

## Related
- log-journalctl-previous-boot-and-saved-journal: reading the boot you found

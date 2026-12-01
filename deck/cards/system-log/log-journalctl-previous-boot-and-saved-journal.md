---
id: log-journalctl-previous-boot-and-saved-journal
title: Read the previous boot or a copied journal with journalctl
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [journalctl -b -1, previous boot logs, read journal from another host, logs before the reboot]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the previous boot or a copied journal with journalctl

## Summary
`journalctl -b -1` shows the boot before the newest one in the journal being read; the same options read a journal copied from another host. Offsets count from the journal's end: after a second reboot, match the failure time to `--list-boots` and use `<BOOT_ID>`.

## Details
- `<BOOT_ID>` is the 32-character id from `--list-boots`; `-b 1` is the first boot.
- `-k` shows kernel messages only and implies the current boot, so use `-k -b -1` for the previous one.
- `-p err` keeps emerg down to err; `--utc` prints UTC so zones line up.
- `<JOURNAL_DIR>` is a copy of a host's directory under `/var/log/journal/`. `-D` reads it instead of the local journal; `--file=<GLOB>` reads files matching `<GLOB>`; `--root=<ROOT>` reads `<ROOT>/var/log/journal` of a mounted root. Reading or copying any journal file is safe.
- on a copied journal a bare `-b` looks for the boot of the host you run on, which the copy may lack (journalctl(1) names this exception); give `-b -1`, `-b 1` or `<BOOT_ID>`.
- if `-b -1` finds no entry -> the journal holds one boot only; is it persistent?
- if you are not root or in group `systemd-journal`, `adm` or `wheel` -> system entries are missing.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | unverified |
| all | `journalctl -b -1 -p err --no-pager` | unverified |
| all | `journalctl -k -b -1 --no-pager` | unverified |
| all | `journalctl -b <BOOT_ID> --utc --no-pager` | unverified |
| all | `journalctl -D <JOURNAL_DIR> --list-boots` | unverified |
| all | `journalctl --file=<GLOB> --utc --no-pager` | unverified |

## Pitfalls
- `--image=<IMAGE>` reads a disk image and needs systemd 247 or newer by the man page; release versions are not checked.

## Related
- log-journal-persistence-check: why earlier boots may be missing

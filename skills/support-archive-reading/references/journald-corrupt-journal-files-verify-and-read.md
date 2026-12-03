---
id: journald-corrupt-journal-files-verify-and-read
title: Verify journal files and read a damaged or copied journal
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemd-journald]
artifacts: [log]
symptoms: [journal file corrupted, .journal~ after power loss]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Verify journal files and read a damaged or copied journal

## Summary
`journalctl --verify` only checks journal files for consistency; it repairs nothing. journald renames a corrupt or uncleanly stopped file with a `.journal~` suffix and opens a new one; journalctl can still read it.

## Details
- `<FILE>` is a `*.journal` or `*.journal~` file.
- `--verify` checks consistency only (host journalctl(1), systemd 262); here it printed one `PASS: <FILE>` line per file.
- After an unclean stop or on corruption journald renames the file to `<name>.journal~` and opens a new one (host systemd-journald.service(8)); the host binary (systemd 262.2) contains `%s: Journal file corrupted, rotating.`
- Reading or copying any journal file, active or archived, is safe on the host (systemd-journald.service(8)).
- `--header` shows header information instead of entries; read a copied journal with `-D`, `--file=` or `--root=`.

## Commands
CONFIRM WITH HUMAN: `--rotate` archives active files and opens new empty ones.
CONFIRM WITH HUMAN: `--flush` moves `/run/log/journal` data into `/var/log/journal` when persistence is on.
CONFIRM WITH HUMAN: `--vacuum-size=<SIZE>` (`<SIZE>` is a size that takes K, M, G or T suffixes) deletes the oldest archived files and cannot be undone.

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --verify` | unverified |
| all | `journalctl --header --file=<FILE>` | unverified |
| all | `journalctl --rotate` | unverified |
| all | `journalctl --flush` | unverified |
| all | `journalctl --vacuum-size=<SIZE>` | unverified |

## Pitfalls
- A `.journal~` name is no proof of damage: a renamed copy here printed PASS.
- Vacuuming is not a repair: it removes archived files, not damage.
- The rename and rotating text are from systemd 262 only; other releases and families are not checked.

## Related
- log-journalctl-previous-boot-and-saved-journal: reading a copied journal
- log-journal-persistence-check: whether the journal is on disk
- log-rotated-and-compressed-text-logs: text logs when the journal is unreadable

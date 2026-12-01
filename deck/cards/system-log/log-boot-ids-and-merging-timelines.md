---
id: log-boot-ids-and-merging-timelines
title: Boot ids and one timeline across reboots and log files
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [which boot is this line from, journalctl -b -1 wrong boot, merge two journals]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Boot ids and one timeline across reboots and log files

## Summary
Each journal entry carries a kernel boot id and a monotonic timestamp that together identify it; the wall-clock field can move. List the boots, read each by id, and merge files only after checking time zones.

## Details
- Each entry stores `_BOOT_ID=` (128-bit hex), `__MONOTONIC_TIMESTAMP=` (CLOCK_MONOTONIC) and `__REALTIME_TIMESTAMP=` (CLOCK_REALTIME); the monotonic value addresses an entry only with the boot id (systemd.journal-fields(7)). A wall-clock step can send the realtime value backwards within a boot, the monotonic one never (not run).
- `--list-boots` prints each boot's offset, id, and first and last message time.
- `-b <BOOT_ID>` selects it; `-b -1` the one before the newest; `-b` alone the newest (on a copied journal it looks for this host's boot); positive offsets count from the journal's start, the rest from its end (journalctl(1)).
- `-m` interleaves all available journals, remote ones too; `--file=<GLOB>` reads the matching journal files (journalctl(1)).
- `-o short-monotonic` prints the monotonic value instead of wall time; it restarts each boot. With the default output, `--utc` prints every journal's wall times in UTC so zones line up (journalctl(1)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | unverified |
| all | `journalctl -b <BOOT_ID> -o short-monotonic --no-pager` | unverified |
| all | `journalctl -m -o short-monotonic --no-pager` | unverified |
| all | `journalctl --file=<GLOB> -o short-monotonic --no-pager` | unverified |

## Pitfalls
- `-b -1` counts from the journal's end and names a different boot after another reboot; match by id.
- Plain text logs have no journal fields; infer a reboot there, for example from the kernel's startup lines.

## Related
- log-journalctl-previous-boot-and-saved-journal: reading one boot
- log-journal-persistence-check: why earlier boots are absent
- log-clock-jumps-and-time-source: when wall-clock order is wrong

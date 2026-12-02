---
id: sar-read-a-saved-sysstat-data-file
title: Read a saved sysstat data file with sar and sadf
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sar, sadf]
artifacts: [kernel-log]
symptoms: [read sa file from another host, sar -f shows nothing, Invalid system activity file, sar times off by hours]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read a saved sysstat data file with sar and sadf

## Summary
A sysstat data file is a binary archive written by `sar -o` or sadc; `sar -f` displays its activities. Times are the reader's local time unless `-t` is given.

## Details
- `<FILE>` is a saved data file; a directory means the directory of the daily files (host sar(1)).
- Daily files are `saDD`, or `saYYYYMMDD` with `sadc -D`; the default directory is `/var/log/sa` (host sadc(8)).
- `sar -f <FILE>` prints the reader's local time; `-t` the creator's (host sar(1), sysstat 12.8.1).
- With `LC_ALL=C TZ=Asia/Tokyo`: 23:33 without `-t`, 15:33 with it (collector's CET time); the en_US locale prints `11:33 PM`.
- A `sar -o` file made with only `-u` held 40 activities, readable with `-r` and `-d`; sar(1): `-o` calls sadc with `-S ALL`.
- `sadf -H <FILE>` shows creating version, host, UTC file time, timezone and activity count.
- if `Invalid system activity file: <FILE>` appears -> not a sysstat file or an incompatible format; an `.xz` copy gives it too, so expand first.
- `sadf -c` converts a datafile of version 9.1.6 or later with sadf 11.1.1 or later (host sadf(1), FAQ 2.1); not run here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sar -f <FILE>` | unverified |
| all | `sar -t -f <FILE>` | unverified |
| all | `sadf -H <FILE>` | unverified |

## Pitfalls
- Without a file, `-f` reads the current daily file; `-1` is yesterday's (host sar(1)).
- A gap proves only missing records, not an idle host; its cause is not checked.
- Evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); other families, releases and versions not checked.

## Related
- sadf-export-formats-and-utc-timestamps: exporting and zones
- sar-cpu-run-queue-memory-and-swap-reports: report options
- log-rotated-and-compressed-text-logs: expand a copy first
- log-gaps-from-rate-limits-and-ring-wrap: missing records
- sysstat-collection-restart-marks-and-retention: daily files and retention

---
id: sadf-export-formats-and-utc-timestamps
title: sadf export formats and UTC timestamps
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sadf]
artifacts: [kernel-log]
symptoms: [sadf times differ from sar, export sar data to csv, sadf json output, sadf -s and -e show nothing]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# sadf export formats and UTC timestamps

## Summary
`sadf` converts a sysstat data file to CSV, JSON, XML or raw text; it prints timestamps in UTC unless a flag changes them.

## Details
- `<FILE>` is a saved sysstat data file.
- `-d` writes semicolon fields for a database, `-p` tabs for awk, `-j` JSON, `-J` NDJSON, `-x` XML, `-r` raw counters, `-C` comment lines; `-h` with `-d` puts all activities on one line (host sadf(1)).
- `-H` prints only the header or the file metadata; `--` separates sadf options from sar options (host sadf(1)).
- sadf prints UTC by default; `-T` the reader's local time, `-t` the creator's local time, `-U` seconds since the epoch (host page).
- Checked with `TZ=Asia/Tokyo`: 14:33 UTC plain, 23:33 JST with `-T`, 15:33 CET with `-t`.
- `-s` and `-e` follow the printed timestamps since 12.1.5, UTC by default and local with `-T`; older versions used local time (host FAQ 2.8). A `-t` run matched the creator's zone; `-U` not checked. At the UTC default a 15:33 window matched nothing, a 14:33 window two records.
- FAQ item 2.7: strip the `UTC` text for a database that cannot parse zones.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sadf -d <FILE>` | unverified |
| all | `sadf -j <FILE>` | unverified |
| all | `sadf -h -d <FILE>` | unverified |
| all | `sadf -r <FILE>` | unverified |
| all | `TZ=Asia/Tokyo sadf -T -d <FILE>` | unverified |
| all | `TZ=Asia/Tokyo sadf -t -d <FILE>` | unverified |
| all | `sadf -U -d <FILE>` | unverified |
| all | `sadf -d -s 14:33:10 -e 14:33:12 <FILE>` | unverified |

## Pitfalls
- `sadf -h` means horizontal with `-d`, while `sar -h` means `--pretty --human` (host pages).
- Evidence is one host (openSUSE Tumbleweed, sysstat 12.8.1); other families, releases and versions are not checked.

## Related
- sar-read-a-saved-sysstat-data-file: reading the same file with sar
- log-clock-jumps-and-time-source: time zones and clock changes in logs

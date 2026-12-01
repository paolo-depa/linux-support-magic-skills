---
id: log-rotated-and-compressed-text-logs
title: Find and read rotated and compressed text logs under /var/log
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [zgrep, zcat, xzcat, logrotate]
artifacts: [sosreport, supportconfig]
symptoms: [rotated log files, messages-20261101.gz, grep compressed logs, log older than a week]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Find and read rotated and compressed text logs under /var/log

## Summary
Older text logs sit beside the live file as rotated copies, often compressed. The host's logrotate configuration sets the names, the compression and the number of copies, so read it before assuming a gap.

## Details
- The `compress` directive turns compression on, with gzip by default; `compresscmd` changes the program, `compressext` the extension, `nocompress` keeps plain files. Whether a family's shipped config sets `compress`: not checked.
- `dateext` puts a date such as `-20261101` in the name instead of a number: the rotation day, unless `dateyesterday` is set, so the entries are older than the date.
- `rotate <COUNT>` is how many copies are kept; the default is 0, which removes old copies instead of keeping them.
- `<FILE>`, `<FILE_1>`, `<FILE_2>` are log files; `<CONF>` is a logrotate config file; `<PATTERN>` is the search text.
- `zcat` is `gunzip -c`: it expands gzip data, so use `xzcat` for an `.xz` file. `zgrep` also reads xz, zstd and bzip2 on the host checked because its gzip package carries a distribution patch; RHEL, SLES and Debian: not checked, so pipe `xzcat <FILE>.xz` into grep when unsure.
- Settings live in the file given to logrotate and its includes; paths and shipped values per family are not checked.
- if a log has no copy for the day you need -> `rotate` or `maxage` removed it, or nothing wrote it; read the journal.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ls -l /var/log` | unverified |
| all | `zgrep <PATTERN> <FILE_1> <FILE_2>` | unverified |
| all | `zcat <FILE>.gz` | unverified |
| all | `xzcat <FILE>.xz` | unverified |
| all | `logrotate -d <CONF>` | unverified |

## Pitfalls
- `logrotate -d` changes no logs or state, by its man page; plain `logrotate <CONF>` may rotate and compress files, so never run it on evidence.

## Related
- log-sources-journald-and-rsyslog: which source exists at all

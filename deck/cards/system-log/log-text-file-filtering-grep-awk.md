---
id: log-text-file-filtering-grep-awk
title: Filter a plain text log with grep and awk
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [grep, awk]
artifacts: [sosreport, supportconfig]
symptoms: [grep /var/log/messages, search syslog for a string, awk print matching lines, filter log between two timestamps]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Filter a plain text log with grep and awk

## Summary
A text log holds one entry per line, so grep selects lines and awk adds record numbers or a time window. The usual names are `/var/log/messages` and `/var/log/syslog`, but which family writes which is not proven here; read the host's rsyslog configuration first.

## Details
- `<TEXT_LOG>` is the text log; `<PATTERN>` a regex, extended with `-E`; `<TEXT>` a fixed string; `<N>` a number of context lines; `<START>` and `<END>` are stamps in the file's own format.
- `grep -c` counts matching lines, not matches; grep exits 1 when nothing matched, which is not an error.
- `awk '/<PATTERN>/ { print NR ": " $0 }'` puts the input record number `NR` and the whole line `$0` in front of each hit.
- Comparing whole lines as text selects a window only when the stamp is year-first, as in `2026-12-01T10:00`; a `Dec  1` stamp sorts by month name, not by date.
- The whole line is compared with `<END>`, so a line starting with exactly `<END>` is longer and falls outside; use a later `<END>`.
- if a window returns nothing -> the stamps are not in the order the comparison assumes; filter on the first field instead.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep -n -i -E "<PATTERN>" <TEXT_LOG>` | man |
| all | `grep -c -F "<TEXT>" <TEXT_LOG>` | man |
| all | `grep -n -C <N> -E "<PATTERN>" <TEXT_LOG>` | man |
| all | `awk '/<PATTERN>/ { print NR ": " $0 }' <TEXT_LOG>` | unverified |
| all | `awk '$0 >= "<START>" && $0 <= "<END>"' <TEXT_LOG>` | unverified |

## Pitfalls
- The awk recipes use no gawk extension (`gawk --posix` accepted them) but were run on gawk only; Debian's default awk is reported to be mawk (not checked).
- `grep -E` reads `(`, `+` and `|` as regex syntax; a literal match needs `-F`.

## Related
- log-sources-journald-and-rsyslog: which logging layer exists
- log-rotated-and-compressed-text-logs: older copies of the file
- log-counting-and-deduplicating-messages: counting instead of listing

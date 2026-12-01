---
id: log-journalctl-filter-flags
title: What journalctl -p -u -k -g --since --until and -o select
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log, supportconfig]
symptoms: [journalctl priority filter, filter journal by unit, kernel messages this boot, journal between two times, journal output format]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# What journalctl -p -u -k -g --since --until and -o select

## Summary
Filters on different fields combine with AND; two matches on the same field are alternatives, as with two `-u`. Three options do more than their names suggest: `-p` widens to more important levels, `-k` also picks a boot, `-g` is a regex.

## Details
- `<UNIT>` a unit such as `sshd.service`; `<PATTERN>` a PCRE2 regex on MESSAGE; `<TIME>` a date systemd.time(7) accepts, e.g. `2026-12-01 10:00:00`, `yesterday`, `-2h`.
- `-p err` or `-p 3` keeps err and every more important level (emerg, alert, crit, err); a range `-p 3..4` keeps the ends too.
- `-u <UNIT>` matches `_SYSTEMD_UNIT`, plus systemd's messages about the unit and cores it left; a slice brings its children.
- `-k` matches `_TRANSPORT=kernel` and implies `--boot=0`: the newest boot's kernel lines, not the whole buffer.
- `-g` is case-insensitive when all lowercase; `--since` and `--until` bound the entry time, and a date without a time starts at 00:00:00.
- `-o` names the line format (`short` default, `short-iso` RFC 3339, `short-monotonic`, `cat` message only, `json`); `--no-pager` skips the pager in captures.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -u <UNIT> -p err --since "<TIME>" --no-pager` | unverified |
| all | `journalctl -k -g "<PATTERN>" --no-pager` | unverified |
| all | `journalctl --since "<TIME>" --until "<TIME>" -o short-iso --no-pager` | unverified |

## Pitfalls
- `-p err` is not "only err": crit, alert and emerg come with it.
- `-k` implies the newest boot; add `-b -1` for the previous.
- `-g` with `-n` reverses the order unless the `-n` argument starts with `+`.
- if `-g` is refused -> the systemd predates 237, the version its man page names; the version each release ships is not checked here.

## Related
- log-journalctl-previous-boot-and-saved-journal: earlier boots
- log-counting-and-deduplicating-messages: counting a selection
- log-sources-journald-and-rsyslog: no journal present

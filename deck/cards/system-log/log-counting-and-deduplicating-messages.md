---
id: log-counting-and-deduplicating-messages
title: Count and deduplicate repeated log messages with sort and uniq
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [awk, cut, sort, uniq]
artifacts: [sosreport, supportconfig]
symptoms: [top repeated log messages, count messages per hour, collapse pids before counting, uniq -c counts one of each]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Count and deduplicate repeated log messages with sort and uniq

## Summary
Counting answers how often a line repeats and which message dominates a period. `uniq` collapses only adjacent equal lines, so sort first, and lines differing only in a stamp, pid, number or address must be normalised before they count as one.

## Details
- `<TEXT_LOG>` is the text log; `<N>` and `<ADDR>` are placeholders the normalisation writes; stages are joined with the shell pipe `|`.
- Top repeated messages: `awk '{ m = $0; sub(/^[^ ]+ /, "", m); gsub(/0x[0-9a-f]+/, "<ADDR>", m); gsub(/[0-9]+/, "<N>", m); print m }' <TEXT_LOG> | sort | uniq -c | sort -rn` normalises, sorts, counts, then orders by count.
- `sub()` drops the first field only: the whole stamp for an ISO stamp, but a `Dec  1 10:00:01` stamp has three fields. `gsub()` replaces every match, so run the hex rule before the digit rule, or `0xdeadbeef` becomes `<N>xdeadbeef`.
- Per-hour count on a year-first stamp: `cut -c1-13 <TEXT_LOG> | sort | uniq -c`; characters 1-13 of `2026-12-01T10:05:00` give the hour.
- `sort -n` compares numbers, `-r` reverses; plain sort puts 10 before 9.
- if every count is 1 -> a stamp or pid is still inside the line; strip one more field.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `awk '{ m = $0; sub(/^[^ ]+ /, "", m); gsub(/[0-9]+/, "<N>", m); print m }' <TEXT_LOG>` | unverified |
| all | `uniq -c` | unverified |
| all | `sort -rn` | unverified |
| all | `cut -c1-13 <TEXT_LOG>` | unverified |

## Pitfalls
- `uniq` detects repeats only between adjacent lines, by its man page; unsorted input hides equal messages.
- The awk programs use only `sub`, `gsub` and `print`; they ran on gawk only (mawk not run).

## Related
- log-text-file-filtering-grep-awk: selecting lines before counting
- log-line-triage-by-context: whether a high count matters
- log-first-error-versus-cascade: order of events

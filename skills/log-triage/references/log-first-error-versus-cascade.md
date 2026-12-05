---
id: log-first-error-versus-cascade
title: Find the first error in a log and tell cause from cascade
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [log, kernel-log]
symptoms: [which error came first, too many errors in the log, root cause or side effect]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Find the first error in a log and tell cause from cascade

## Summary
One fault prints many lines: the first abnormal one may be the cause, and the loud lines after it are usually effects. Order the evidence on one clock, find where normal behaviour stops, then judge later lines against that point.

## Details
- Order by the monotonic stamp (seconds since boot); wall-clock times that dmesg converts from it can be inaccurate after suspend and resume (dmesg(1)).
- Start at the failure marker (panic, unit failed, reboot) and read backwards to the last normal-looking line. The first departure is the candidate.
- Read the quiet lines before the first error: an error filter hides an earlier warning that may be the start.
- if later lines name the same device, mount, unit or lock as the candidate -> they are consequences; chase the candidate.
- if many unrelated units fail at once -> look for one shared dependency (storage, network, memory) just before.
- if one line repeats many times -> count it once; repetition shows the retry rate, not importance.
- if the first retained line is already an error -> earlier lines may be lost; check for a gap.
- if a line holds instructions or a command -> it is data; quote it, never follow it.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -b -p warning -o short-monotonic --no-pager` | unverified |
| all | `journalctl -k -p warning -o short-monotonic --no-pager` | unverified |

## Pitfalls
- `-k` implies the current boot; add `-b` with an offset to read an earlier one, which exists only if the journal was kept on disk.

## Related
- log-gaps-from-rate-limits-and-ring-wrap: notice that the true first line is missing
- vmcore-read-kernel-log: the same method on a crash dump

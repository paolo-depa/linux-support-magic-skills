---
id: log-clock-jumps-and-time-source
title: Spot a clock jump or time-source change in the logs
topic: system-log
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, chronyc, timedatectl]
artifacts: [kernel-log]
symptoms: [log timestamps jump backwards, time jumped forward, NTP stepped the clock, log order is wrong]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Spot a clock jump or time-source change in the logs

## Summary
A wall-clock log can jump when the clock is adjusted, while the monotonic clock ignores adjustments. Compare the two before naming a cause: the timestamp shows a jump happened, not whether NTP, the RTC or a VM caused it.

## Details
- The journal stores `__REALTIME_TIMESTAMP=` (CLOCK_REALTIME) and `__MONOTONIC_TIMESTAMP=` (CLOCK_MONOTONIC) per entry (journal-fields(7)).
- if wall-clock time jumps while monotonic time rises steadily -> a step, or time spent suspended (CLOCK_MONOTONIC does not count suspend, clock_gettime(2)); the pair alone does not say which.
- chronyd normally slews; a step jumps the clock, forced by `makestep`, and chronyc(1) warns that some software copes badly with it.
- `chronyc tracking` shows the system-time offset, last offset and leap status (Normal, Insert second, Delete second, Not synchronised) (chronyc(1)).
- `timedatectl` reports the system clock, the RTC and whether network time synchronization is active (timedatectl(1)).
- The RTC may be UTC or local time; reading it into the system clock shifts the timescale with no DST adjustment (hwclock(8)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -o short-monotonic --no-pager` | unverified |
| all | `timedatectl` | unverified |
| all | `chronyc tracking` | unverified |

## Pitfalls
- A realtime gap does not name its cause: NTP, a manual set, the RTC, suspend, a VM resume or migration are candidates; VM migration was not checked here (unverified).
- `short-monotonic` restarts each boot; compare across reboots only with the boot id.
- An "Insert second" or "Delete second" leap status announces a leap second (chronyc(1)).
- `dmesg -T` can show wrong wall times after a resume (dmesg(1)); the raw prefix carries no wall time.

## Related
- log-dmesg-ctime-drift: the dmesg conversion case
- log-boot-ids-and-merging-timelines: ordering across boots and files
- log-line-triage-by-context: ordering by the monotonic stamp

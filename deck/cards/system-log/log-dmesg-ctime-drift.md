---
id: log-dmesg-ctime-drift
title: Why dmesg -T wall-clock timestamps drift and can be wrong
topic: system-log
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [dmesg -T timestamps wrong, kernel log time off after suspend, dmesg time does not match journal, dmesg -e inaccurate]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Why dmesg -T wall-clock timestamps drift and can be wrong

## Summary
The kernel stamps each printk record with a boot-relative clock reading (`local_clock()`), not wall-clock time. `dmesg -T` and `-e` convert that stamp to local time with an offset that changes after suspend/resume, and dmesg(1) warns the result can be inaccurate. Read the raw monotonic prefix when order matters.

## Details
- The prefix `[<SEC>.<USEC>]` is whole seconds since boot plus microseconds, taken from `local_clock()` stored as `ts_nsec` and divided by one billion (`kernel/printk/printk.c`, all seven tags v4.18 to v6.12).
- if a console or syslog(2) read shows no prefix -> `printk_time` is off (`CONFIG_PRINTK_TIME`, module parameter `time`; printk.c). dmesg reads `/dev/kmsg` by default and its records always hold the stamp (printk.c, all seven tags); output with the switch off: not run.
- dmesg(1) warns about `-T`: the kernel's log clock is not corrected across a suspend and resume, and dmesg converts with the present boottime-versus-monotonic difference, which fits only lines printed since the last resume.
- `dmesg -e` carries the same caveat (dmesg(1)).
- if a converted time disagrees with the journal -> keep the monotonic order; the wall time is approximate.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `dmesg -T` | unverified |
| all | `dmesg -e` | unverified |
| all | `journalctl -k -o short-monotonic --no-pager` | unverified |

## Pitfalls
- `[ 12.345678]` is 12 s after boot, not a time of day.
- A wall-clock step may also shift converted values (not tested); check `log-clock-jumps-and-time-source` before blaming the kernel.
- The journal's monotonic stamp is when journald received the entry (systemd.journal-fields(7)), not the kernel prefix.

## Related
- log-clock-jumps-and-time-source: the wall-clock step behind a drift
- log-line-triage-by-context: ordering evidence on the monotonic stamp
- log-first-error-versus-cascade: why the first error needs one clock

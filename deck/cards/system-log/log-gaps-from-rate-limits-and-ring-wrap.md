---
id: log-gaps-from-rate-limits-and-ring-wrap
title: Missing log lines - ring-buffer wrap, rate limits and rotation
topic: system-log
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [log, kernel-log]
symptoms: [log starts in the middle of boot, expected message is missing, messages dropped]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Missing log lines - ring-buffer wrap, rate limits and rotation

## Summary
A missing line does not prove the event did not happen: lines can be overwritten, dropped by a limiter, rotated away, or never written before a crash. Check for a gap before you read absence as evidence.

## Details
- The kernel ring buffer has a fixed size and overwrites the oldest lines when full. The size is configurable; the default per family is not checked.
- if the first line is not the kernel version banner, or the first stamp is well above zero -> the buffer may have wrapped and early boot may be gone.
- Some kernel code skips a message when `printk_ratelimit()` says so; the x86 user segfault line is one case (fault.c, all seven cached tags). The limiter starts at 10 messages per 5 seconds (printk.c, same at all seven tags); sysctl changes were not checked, and when it skips calls lib/ratelimit.c prints `<FUNC>: <N> callbacks suppressed`. A crash-looping process can fault more often than it logs.
- journald drops a service's messages beyond a burst within an interval and logs how many it dropped. Limits sit in `journald.conf` and per unit; values per family are not checked.
- if a service floods the log -> look for its drop notice before counting lines.
- Rotation and size limits can remove old entries and whole boots.
- if the on-disk log stops just before a panic -> the last messages stayed in the ring buffer; read the vmcore's log.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `dmesg -d` | unverified |
| all | `journalctl --list-boots` | unverified |

## Pitfalls
- Do not count lines to measure an event rate while a limiter is active.
- `dmesg -d` shows the delta between lines; a long delta is quiet time or loss, and the delta cannot tell which.

## Related
- log-first-error-versus-cascade: why the missing line may be the cause
- vmcore-read-kernel-log: recover the final messages from a dump

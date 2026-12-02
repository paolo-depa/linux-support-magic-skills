---
id: journald-rate-limit-and-size-limit-settings
title: journald rate limiting and journal size settings
topic: system-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemd-journald]
artifacts: [log]
symptoms: [messages suppressed from one service, journal too large, rate limit dropping lines, old journal files deleted]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# journald rate limiting and journal size settings

## Summary
journald drops a service's messages above a burst in an interval and logs how many it dropped. Size and age keys bound the disk use. Defaults below are from the systemd 262 host page.

## Details
- `RateLimitIntervalSec=` and `RateLimitBurst=`: a service that logs more than the burst within the interval has further messages dropped, and journald logs how many. The limit is per service (host journald.conf(5), systemd 262); per-unit `LogRateLimitIntervalSec=` and `LogRateLimitBurst=` override it (systemd.exec(5)).
- Host default: 10000 messages in 30s.
- The host binary holds `Suppressed %i messages from %s` (RUN-HOST, systemd 262.2); the prefix before it and the unit-name form are not checked.
- Size and age keys: `SystemMaxUse=` caps disk use, `SystemKeepFree=` the space left free, `SystemMaxFileSize=` the largest single file, `MaxFileSec=` the time per file, `MaxRetentionSec=` the maximum entry age (host page).
- Host defaults: `SystemMaxUse` 10% and `SystemKeepFree` 15% of the filesystem, each capped at 4G; `SystemMaxFileSize` one eighth of `SystemMaxUse` (cap 128M); `MaxFileSec` one month; `MaxRetentionSec` 0, off.
- Setting either rate key to 0 turns the limit off (host page); that hides the loss, so a human decides.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --disk-usage` | unverified |

## Pitfalls
- The burst is multiplied by a factor from the free disk space for the journal, so the effective limit can exceed the default (host journald.conf(5)).
- `System*` keys apply to `/var/log/journal`, `Runtime*` keys to `/run/log/journal` (host page).
- Defaults are from the systemd 262 host page only; other releases and families are not checked.

## Related
- log-gaps-from-rate-limits-and-ring-wrap: why a missing line is not absence
- log-journal-persistence-check: reading the merged config and `Storage=`
- journald-corrupt-journal-files-verify-and-read: checking file integrity

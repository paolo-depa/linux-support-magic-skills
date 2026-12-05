---
id: log-line-triage-by-context
title: Decide if a log line matters from first sight, rate, neighbours and changes
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, dmesg]
artifacts: [log, kernel-log]
symptoms: [is this error new, how often does this message repeat, what happened before this log line, same message on every boot, same second as the error]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Decide if a log line matters from first sight, rate, neighbours and changes

## Summary
Wording rarely says whether a line matters; four context questions do. No numeric threshold: none has a local source, so compare with the same host's earlier boots.

## Details
- `<TEXT>` is a fixed phrase of the line without pids and addresses; `<BOOT>` a boot offset such as `-1`; `<START>` and `<END>` bound a short window.
- First sight: search `<TEXT>` in each listed boot.
- if it appears in every boot at a similar count -> probably baseline for this host; if it starts in the newest boot -> look at what changed.
- Rate: count matches per boot or window; the count is a floor, since the segfault line is rate limited (`printk_ratelimit`, fault.c) and journald limits each service (journald.conf(5)).
- Neighbours: read the unfiltered lines of the same second.
- if neighbours name the same device, process or unit -> judge them as one event.
- Order by monotonic stamp; dmesg(1) says converted times can be wrong after suspend and resume.
- What changed: read the lines before the first hit for boot, module or configuration changes (method; no source).
- if unrelated programs segfault on one CPU (kernel v6.1 or later) -> fault.c says the CPU field can help find faulty hardware but is a racy snapshot; a hypothesis only.
- if the answers are unclear -> report the line as unclassified, not harmless.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | unverified |
| all | `journalctl -k -b <BOOT> -g "<TEXT>" --no-pager` | unverified |
| all | `journalctl -k -o short-monotonic -S "<START>" -U "<END>" --no-pager` | unverified |

## Related
- log-first-error-versus-cascade: order evidence, find the first error
- log-lines-over-reading-pitfalls: limits of these checks

---
id: sbd-watchdog-and-storage-based-fencing-evidence
title: SBD device and watchdog evidence
topic: ha-cluster
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [sbd, wdctl, crm, pcs]
artifacts: [live]
symptoms: [sbd dump header, SBD_WATCHDOG_TIMEOUT, wdctl status]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# SBD device and watchdog evidence

## Summary
SBD fences by messages in shared block storage; diskless mode resets the node by watchdog. Read header, slots, watchdog first.

## Details
- `sbd -d <DEVICE> dump`/`list` (`<DEVICE>`: SBD device path; sbd runs as root): header timeouts and slots; fenced-not-restarted shows its message.
- Watchdog: one process only, others off; hardware over softdog.
- `wdctl`: status; busy -> sysfs, flags missing. Only where SBD holds it; unused not checked.
- upstream sysconfig: STARTMODE always (clean = not fenced before), TIMEOUT_ACTION flush,reboot; on-disk timeout wins.
- WATCHDOG_TIMEOUT: placeholder upstream, 5 in pcs. `-S 1`: start only after clean exit or empty slot.
- `crm sbd status`/`configure show`: runtime/config; `pcs stonith sbd status --full`: headers; Debian 12/13 sbd 1.5.2-1/1.5.2-5.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sbd -d <DEVICE> dump` | unverified |
| all | `sbd -d <DEVICE> list` | unverified |
| all | `crm sbd status` | unverified |
| all | `pcs stonith sbd status --full` | unverified |
| all | `wdctl` | unverified |

## Pitfalls
- Path `/etc/sysconfig/sbd`: SLE HA 15 SP6 text; RHEL/Debian not checked.
- Human-only: `sbd test-watchdog` resets the node if the watchdog works; `sbd query-watchdog` arms it; `pcs stonith sbd watchdog list` may restart it; `sbd message` (`reset`, `off`, `crashdump` hit the target; `test`, `clear` can overwrite a fence request); `sbd create` overwrites the first megabyte, no prompt.

## Related
- sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations: timeout link.
- stonith-fencing-loop-evidence-and-delay-options: delay options that curb a loop

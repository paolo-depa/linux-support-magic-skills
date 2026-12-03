---
id: netdev-watchdog-tx-queue-timeout
title: Decode a NETDEV WATCHDOG transmit queue timeout line
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, ip]
artifacts: [kernel-log]
symptoms: [NETDEV WATCHDOG, transmit queue 0 timed out, transmit queue timed out]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Decode a NETDEV WATCHDOG transmit queue timeout line

## Summary
When a transmit queue of a network device stays stopped longer than the device watchdog timeout, `dev_watchdog()` in `net/sched/sch_generic.c` logs a `NETDEV WATCHDOG` line and calls the driver's timeout handler. The line names the queue, not the cause.

## Details
- the number in the line is the transmit queue index; the timer stops at the first stopped queue past its timeout, so other queues may still have been sending.
- the timer is armed only for a driver that has a timeout handler; with no driver value the timeout is 5 s (v4.18 to v6.12).
- the check runs only while the device is present, up and has carrier, so the line means the queue stalled while carrier was up.
- the driver's timeout handler runs right after the line; its output is driver code, unverified here.
- if the same queue repeats -> the stall came back after the handler ran.
- counters: `ip -s -s link show <DEV>` (`<DEV>` is the interface name); the meaning of its carrier columns is not checked here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "NETDEV WATCHDOG"` | unverified |
| all | `ip -s -s link show <DEV>` | unverified |

## Pitfalls
- v4.18, v5.14, v5.15, v6.1 (RHEL 8, RHEL 9, Ubuntu 22.04, Debian 12) print `NETDEV WATCHDOG: %s (%s): transmit queue %u timed out`, naming device and driver in the text. v6.4 (SLES 15) appends ` %u ms`. v6.8, v6.12 (Ubuntu 24.04, RHEL 10, Debian 13, SLES 16) print `NETDEV WATCHDOG: CPU: %d: transmit queue %u timed out %u ms`, the device name coming from the `netdev_crit` prefix.
- v4.18 to v6.4 report through `WARN_ONCE`, so the log also holds a `WARNING: CPU: <N> PID: <P> at <FILE>:<LINE>` header (`__warn` in `kernel/panic.c`) and a stack trace, once. v6.8 and v6.12 print each time the timer finds a timed-out queue. With `panic_on_warn` set, `__warn` panics (v4.18 code read).

## Related
- link-state-lines-from-bonding-and-ipv6-core: link events on the same interface
- log-line-triage-by-context: whether one occurrence matters

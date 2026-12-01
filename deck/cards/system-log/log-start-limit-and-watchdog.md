---
id: log-start-limit-and-watchdog
title: Start limits, restart loops and watchdog failures in unit logs
topic: system-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemctl]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [start request repeated too quickly, service restart loop, start-limit-hit, watchdog timeout, unit restarted many times]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Start limits, restart loops and watchdog failures in unit logs

## Summary
A service that restarts in a loop is stopped by systemd's start rate limit when one applies: further starts are refused and the result becomes `start-limit-hit`. A watchdog failure is a separate stop, recorded as `watchdog`.

## Details
- `<UNIT>` is the unit name; `<TIME>` is a time systemd.time(7) accepts, such as `-2h`.
- `Restart=` takes modes such as no, on-failure and always; `on-failure` covers a non-zero exit, an abnormal signal, a timeout and a watchdog miss (systemd.service(5), host man page).
- `RestartSec=` is the delay before each restart; the default is 100ms.
- Start rate limiting uses `StartLimitIntervalSec=` and `StartLimitBurst=`; more than the burst inside the interval stops further starts until it passes (systemd.unit(5)).
- if restarts stop and the result is `start-limit-hit` -> the limit was hit; count starts inside one interval in the journal.
- `WatchdogSec=` activates after start; the service must send keep-alive pings (`WATCHDOG=1` through sd_notify). A missed deadline fails the unit and sends SIGABRT (or `WatchdogSignal=`); the result is `watchdog`.
- if a unit starts and stops many times -> read the interval, each run's exit status and `Restart=`; a clean exit with `Restart=always` still loops.
- Exact log wording for a refused start and a watchdog abort is not in the local man pages: message wording not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -u <UNIT> --since "<TIME>" --no-pager` | unverified |
| all | `systemctl cat <UNIT>` | unverified |
| all | `systemctl show -p Result <UNIT>` | unverified |

## Pitfalls
- `StartLimitIntervalSec=0` disables rate limiting; `infinity` instead caps the total number of start attempts (systemd.unit(5)).

## Related
- log-unit-result-strings: what the result value means
- log-first-error-versus-cascade: separating the first failure from repeats

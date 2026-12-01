---
id: log-unit-result-strings
title: Reading systemd unit result strings in the journal
topic: system-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, systemctl]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [Failed with result exit-code, start-limit-hit, unit timed out, service killed by signal, core-dump result]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Reading systemd unit result strings in the journal

## Summary
When a unit fails, systemd records a result value such as `exit-code`, `timeout` or `start-limit-hit`. The value says how the unit ended, not only that it failed. Read it before guessing a cause.

## Details
- `<UNIT>` is the unit name, for example `sshd.service`.
- systemd passes the result to ExecStop= and ExecStopPost= as `$SERVICE_RESULT`; systemd.exec(5) lists the defined values (checked on the host man page, not an enterprise release).
- `exit-code` -> a process returned a non-zero code; `$EXIT_STATUS` holds the number.
- `signal` / `core-dump` -> a process was killed by a signal, with or without a core dump.
- `timeout` -> a start, stop or reload step exceeded its timeout.
- `watchdog` -> the service missed its keep-alive deadline (WatchdogSec=).
- `start-limit-hit` -> a start limit was defined and hit, so the unit failed to start (see log-start-limit-and-watchdog).
- The journald sentence that carries the result (for example "Failed with result ...") is not in the local man pages: message wording not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -u <UNIT> --boot=-1 --no-pager` | unverified |
| all | `systemctl show -p Result <UNIT>` | unverified |

## Pitfalls
- The man page gives no release for each value; check `man systemd.exec` on the target before relying on a value.
- Whether `Result` keeps an earlier failure after a later successful start: not checked; read the journal lines of each run.

## Related
- log-start-limit-and-watchdog: start limit and watchdog restarts
- log-journalctl-previous-boot-and-saved-journal: reading the earlier boot

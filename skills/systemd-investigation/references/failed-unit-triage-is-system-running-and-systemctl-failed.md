---
id: failed-unit-triage-is-system-running-and-systemctl-failed
title: Triage failed systemd units
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [systemctl]
artifacts: [live]
symptoms: [systemctl is-system-running degraded, systemctl --failed, degraded vs maintenance, reset-failed]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Triage failed systemd units

## Summary
`is-system-running` prints one state word and sets an exit code; `--failed` lists units recorded as failed. Read both before acting.

## Details
- `is-system-running` exits 0 only when the system is fully running, with no failed services (host systemctl(1)).
- it prints the state word; the page table titled `is-system-running output` names the states and their exit codes (host systemctl(1)).
- if the word is not `running` -> read that table row, then run `--failed`; do not reset anything yet.
- `--failed` lists failed units; it equals `--state=failed` (host systemctl(1)).
- `status <UNIT>` prints runtime state then the latest journal lines for that unit (host systemctl(1)); `<UNIT>` names a unit such as `data.mount`.
- a failure record lasts until the unit is stopped or restarted, or until `reset-failed` (host systemctl(1)).
- `reset-failed` clears that record; run `status` first, because the evidence is gone after.

## Commands
CONFIRM WITH HUMAN: `systemctl reset-failed <UNIT>` clears the recorded failure.

| Family | Command | Verified |
| - | - | - |
| all | `systemctl is-system-running` | unverified |
| all | `systemctl --failed --no-pager` | unverified |
| all | `systemctl status <UNIT> --no-pager` | unverified |
| all | `systemctl reset-failed <UNIT>` | unverified |

## Pitfalls
- an empty `--failed` does not prove nothing failed earlier: a restart or `reset-failed` clears the record.

## Related
- log-unit-result-strings: what `Result` says about how a unit failed
- fstab-nofail-and-device-timeout-against-emergency-mode: a failed mount unit such as `data.mount`
- systemd-boot-targets-and-required-versus-wanted-units: why one failure holds back others

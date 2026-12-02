---
id: systemd-analyze-blame-critical-chain-time-and-verify
title: Reading systemd-analyze reports
topic: system-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [systemd-analyze]
artifacts: [kernel-log]
symptoms: [boot is slow, which service delayed boot, systemd-analyze blame, critical-chain timeout]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Reading systemd-analyze reports

## Summary
`systemd-analyze` reports boot duration, the slowest units and the time-critical chain. Each report has a documented blind spot, so a missing entry is not proof.

## Details
- `time` prints the time in the kernel, the initrd and userspace, measured to the point where all services have been spawned, not until they finish starting (host systemd-analyze(1)).
- `blame` orders units by time to initialize but can mislead: one unit's slow start may be it waiting for another (host systemd-analyze(1)).
- `blame` omits `Type=simple` services and shows start time, not queue time (host systemd-analyze(1)).
- `critical-chain` prints the time a unit became active after `@` and its start time after `+`; it does not show jobs, in particular not jobs that timed out (host systemd-analyze(1)), so read the journal for a timed-out mount.
- `verify <FILE>` loads unit files and warns on detected errors; `<FILE>` is the path of a unit file such as `./a.socket`, and units it references are loaded too, so a warning may name another file (host systemd-analyze(1)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `systemd-analyze time` | unverified |
| all | `systemd-analyze blame` | unverified |
| all | `systemd-analyze critical-chain` | unverified |
| all | `systemd-analyze verify <FILE>` | unverified |

## Pitfalls
- which subcommands exist and how they read per family and release is not checked; the evidence is one host (systemd 262.2).
- a duration is not a pass or fail line; this card sets no threshold.

## Related
- log-start-limit-and-watchdog: a start that ended in a timeout
- systemd-boot-targets-and-required-versus-wanted-units: the dependency lines behind the chain
- fstab-nofail-and-device-timeout-against-emergency-mode: a timed-out mount, which critical-chain omits

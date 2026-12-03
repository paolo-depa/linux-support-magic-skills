---
id: sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations
title: SBD timeouts - watchdog, msgwait and stonith-timeout
topic: ha-cluster
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [sbd, crm, pcs]
artifacts: [live]
symptoms: [SBD msgwait, stonith-timeout too low]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# SBD timeouts - watchdog, msgwait and stonith-timeout

## Summary
Sources disagree on `stonith-timeout`: both rules given, neither chosen. 30, 40, 60, 120 are page examples, not defaults.

## Details
- `<DEVICE>`: SBD device path.
- SLE HA 16 and 15 SP6, disk-based: `msgwait-timeout >= (watchdog-timeout * 2)`, `stonith-timeout >= msgwait-timeout + 20%`; 15 SP6: 40 for msgwait 30.
- Upstream sbd page: STONITH timeout at least twice msgwait; msgwait 60 gives 120. Upstream: sbd may extend a low one.
- SLE HA 16 diskless: `stonith-watchdog-timeout >= (watchdog-timeout * 2)`, `stonith-timeout >= stonith-watchdog-timeout + 20%`. RHEL 9: `stonith-watchdog-timeout` recommended twice the hardware watchdog timeout.
- Property: `stonith-timeout` in SBD pages, `fencing-timeout` in upstream main text.
- Watchdog timeout: mostly storage latency; most devices must be read within it, else self-fence. Multipath/iSCSI: path-failure detection time; SLE HA 15 SP6: `max_polling_interval` in multipath.conf below it.
- SLE HA 15 SP6: adjust other timeouts when watchdog changes; equal values on all devices.
- `SBD_DELAY_START`: upstream default `no`; delays sbd after boot by msgwait seconds, for fast-rebooting nodes. A number means seconds; `1` means yes. SLE HA 15 SP6: sbd `TimeoutStartSec` must exceed it.
- Not checked: per-family `SBD_WATCHDOG_TIMEOUT` default; Red Hat disk-based rule.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sbd -d <DEVICE> dump` | unverified |
| all | `crm sbd configure show` | unverified |
| all | `pcs stonith sbd config` | unverified |

## Related
- sbd-watchdog-and-storage-based-fencing-evidence: reading the device header
- stonith-fencing-loop-evidence-and-delay-options: a low timeout as fencing loop

---
id: stonith-fencing-loop-evidence-and-delay-options
title: STONITH fencing loop and delay options
topic: ha-cluster
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [stonith_admin, crm_mon, pcs, sbd]
artifacts: [log, live]
symptoms: [both nodes fenced at once, fencing loop]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# STONITH fencing loop and delay options

## Summary
Two nodes can fence each other at once; delays curb this; history shows what ran. `<NODE>` is a node name.

## Details
- RHEL 9: each node may fence the other; a static delay makes that node likelier to be fenced.
- `pcmk_delay_base` static, `pcmk_delay_max` random: device attributes, not properties; host map per node.
- `priority-fencing-delay` cluster property, default 0; well above max `pcmk_delay_*`, twice is always safe; delays add.
- only Pacemaker fencing uses delays; `dlm_controld`/`pcs stonith fence` skip them.
- fencing needs quorum and fencing enabled; `stonith_admin`/DLM or `no-quorum-policy ignore` exempt.
- `stonith-timeout` too low for `msgwait` plus overhead -> sbd never completes a fence request: loop.
- names: upstream `fencing-enabled`/`fencing-timeout`; RHEL 9/SLE HA 15 SP6 `stonith-enabled`/`stonith-timeout`; boundary unchecked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `stonith_admin -L` | unverified |
| all | `stonith_admin -H <NODE>` | unverified |
| all | `stonith_admin -h <NODE>` | unverified |
| all | `crm_mon -m` | unverified |

## Pitfalls
- Human-only, node verified off: `stonith_admin --confirm`, `--cleanup`, `pcs stonith confirm`, `crm node clearstate`; misuse corrupts data or double-starts resources.
- start-on-boot cause/cure not checked; `pcs cluster disable` is a state change.
- log line "peer process is no longer available": old crmsh example (Corosync 2.3.3); 2.1/3.0 wording not checked.

## Related
- pacemaker-quorum-loss-and-split-brain-evidence: quorum
- sbd-watchdog-and-storage-based-fencing-evidence: the SBD device behind the request
- sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations: timeouts that break a fence

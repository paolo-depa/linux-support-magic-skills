---
id: dlm-lock-stall-and-cluster-filesystem-recovery-evidence
title: DLM lock stall and cluster filesystem recovery
topic: ha-cluster
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dlm_tool]
artifacts: [live, kernel-log]
symptoms: [cluster fs hangs, dlm waiting fencing]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# DLM lock stall and cluster filesystem recovery

## Summary
DLM lockspace recovery stops locking after membership change.

## Details
- `dlm_controld` turns membership changes into recovery events; kernel (7 tags, v4.18-v6.12) bars lockspace use, queues peer messages
- if `dlm_tool status` shows waiting fencing operations -> fence pending; recovery waits on it: not checked
- DLM-requested fencing skips Pacemaker's quorum rule (upstream) and delays (RHEL 9); `dlm_controld` has `enable_fencing`, `enable_quorum_fencing`: defaults not checked
- SLE HA 16: Corosync stops, DLM runs -> DLM requests fencing
- v6.12 lockspace lines in `dmesg` prefix `dlm: <LOCKSPACE>:` (name from `dlm_tool ls`); info lines need a log switch, default not checked
- `dlm_recover %llu generation %u done: %u ms`: recovery done; `remove member %d`, `add member %d`: membership change
- `no userland control daemon, stopping lockspace`, `dlm user daemon not available`: no `dlm_controld`

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `dlm_tool ls` | unverified |
| all | `dlm_tool ls -n` | unverified |
| all | `dlm_tool status` | unverified |
| all | `dlm_tool lockdebug <LOCKSPACE>` | unverified |
| all | `dlm_tool dump` | unverified |
| all | `dlm_tool dump_config` | unverified |

## Pitfalls
- Human only, host verified off: `stonith_admin --confirm`, `dlm_tool fence_ack`, `pcs stonith confirm`, `crm node clearstate`; a live node risks corruption
- `dlm_controld -K` enables kernel debug lines; no real log; GFS2, OCFS2, RHEL, SLES: not checked
- Debian: dlm-controld 4.2.0-2 (12), 4.3.0-3 (13)

## Related
- stonith-fencing-loop-evidence-and-delay-options: fencing the recovery waits on
- hung-task-blocked-report-lines-decode: reading the blocked-task lines

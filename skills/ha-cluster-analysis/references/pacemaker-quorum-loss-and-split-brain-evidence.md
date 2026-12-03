---
id: pacemaker-quorum-loss-and-split-brain-evidence
title: Pacemaker quorum loss - no-quorum-policy and fencing
topic: ha-cluster
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [pcs, crm, crm_mon]
artifacts: [live]
symptoms: [cluster lost quorum, have-quorum false, resources stopped after quorum loss]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Pacemaker quorum loss - no-quorum-policy and fencing

## Summary
Without quorum, `no-quorum-policy` decides what a Pacemaker partition does with resources; quorum also gates fencing. Read both first; override nothing.

## Details
- `have-quorum` is set by the cluster; if false, `no-quorum-policy` applies (upstream main text).
- Default `stop` stops all resources in the partition (RHEL 10 text agrees); `ignore` continues all resource management.
- `fence` is "since 2.1.9" upstream. Debian 12 ships pacemaker 2.1.5-1+deb12u1, so by version no `fence` unless backported (unchecked); Debian 13 ships 3.0.0-2.
- Upstream main text: Pacemaker-started fencing generally needs quorum; a partition without quorum may fence its own members; with `ignore` no node needs quorum to be fenced.
- RHEL 9 text: `pcs quorum status`. SLE HA 16 text: `crm corosync status`. Debian 12 ships pcs 0.11.5-1+deb12u1 and crmsh 4.4.1-1+deb12u1, Debian 13 pcs 0.12.0.2-1 and crmsh 5.0.0~rc1-1; no text says which Debian prefers.
- Not checked: quorum wording in `crm_mon` or `pcs status`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `pcs quorum status` | unverified |
| all | `crm corosync status` | unverified |
| all | `crm status` | unverified |
| all | `crm_mon -1` | unverified |

## Pitfalls
- Overrides are for the human. Upstream pcs text: `pcs quorum unblock` only for nodes confirmed powered off and cut from shared resources, else corruption; `pcs quorum expected-votes` changes the live cluster only.
- `ignore` and corruption risk: not checked.

## Related
- corosync-votequorum-two-node-wait-for-all-and-quorum-status: votes that decide have-quorum
- stonith-fencing-loop-evidence-and-delay-options: fencing that quorum gates

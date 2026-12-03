---
id: corosync-votequorum-two-node-wait-for-all-and-quorum-status
title: Corosync votequorum two-node and quorum status
topic: ha-cluster
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [corosync-quorumtool]
artifacts: [live]
symptoms: [Waiting for all cluster members, loses quorum, not quorate]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Corosync votequorum two-node and quorum status

## Summary
Votequorum allows work only while a majority of votes is present; `two_node` and `wait_for_all` change two-node quorum, and the status shows which rule is active.

## Details
- Majority of votes is required; `two_node: 1` sets two-node quorum artificially to 1 (default 0) and enables `wait_for_all`; more than two nodes disable `two_node`.
- `wait_for_all`: quorate first only after all nodes were seen at once.
- notice `Waiting for all cluster members. Current votes: N expected_votes: N` -> `wait_for_all` keeps the cluster inquorate.
- If `auto_tie_breaker` or `last_man_standing` is set in corosync.conf, the quorum device is disabled.
- `-s` shows status, `-l` lists nodes, `-p` with either is machine parsable; `-s` exits 2 when not quorate and 0 when quorate.
- Status fields: Expected votes, Highest expected, Total votes, Quorum, Flags; membership flags V and NV.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `corosync-quorumtool -s` | unverified |
| all | `corosync-quorumtool -l` | unverified |
| all | `corosync-quorumtool -s -p` | unverified |

## Pitfalls
- `-e`, `-v` and `-f` change the cluster; keep them out.
- Field names and V/NV are from the SLE HA 16 sample; its values are not copied and target output is not checked.
- QDevice setup is out of scope; `corosync-qdevice(8)` is not local.
- Without `two_node` two single-vote nodes make quorum 2: both must be alive; `two_node: 1` makes it 1.

## Related
- support-state-facts-to-record-before-escalation: state to record
- corosync-token-loss-and-node-eviction-evidence: token loss before the reform
- pacemaker-quorum-loss-and-split-brain-evidence: what resources do without quorum

---
id: numa-layout-numastat-and-numactl-views
title: NUMA node layout and per-node memory counters
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [numactl, numastat]
artifacts: [kernel-log]
symptoms: [numa_miss high, other_node, how many NUMA nodes]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# NUMA node layout and per-node memory counters

## Summary
`numactl --hardware` gives the node inventory, `numastat` the per-node allocation counters; together they show whether memory came from the node where the task ran.

## Details
- `numactl --hardware`: node count, each node's CPUs, size, free memory and a `node distances:` table of relative numbers (meaning not checked); `numactl --show`: policy name, preferred node, `physcpubind`, `cpubind`, `nodebind`, `membind`.
- plain `numastat` counts pages per node as `numa_hit`, `numa_miss`, `numa_foreign`, `interleave_hit`, `local_node` and `other_node`; the first three mean allocated here as intended, allocated here though another node was preferred, and intended here but placed elsewhere; `other_node` is allocated here while the process ran on another node (host numastat(8)). Any option switches the units to megabytes.
- `-m` shows per-node memory usage like `/proc/meminfo`; `<PID>` is a process ID, and `-p <PID>` shows that process's memory per node; `-p` also takes a command pattern.
- if `other_node` grows between two reads -> pages land on a node other than the one the task ran on; look at a suspect task with `numastat -p <PID>`.
- one host (openSUSE Tumbleweed, numactl 2.0.19) has a single node and its cross-node counters stay 0; other families, releases and multi-node output are not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `numactl --hardware` | unverified |
| all | `numactl --show` | unverified |
| all | `numastat` | unverified |
| all | `numastat -m` | unverified |
| all | `numastat -p <PID>` | unverified |

## Pitfalls
- no latency figure here: a per-hop cost needs a source.
- `numactl --cpunodebind` and `--membind` start a process under a policy: a launch, not a diagnostic, no remedy.

## Related
- psi-some-and-full-pressure-files: pressure after a bad placement
- perf-c2c-record-and-report-shared-cache-lines: cache-line contention, not placement

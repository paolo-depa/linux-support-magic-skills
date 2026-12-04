---
id: roce-pfc-pause-and-rdma-statistics-with-dcb-ethtool-and-rdma
title: RoCE pause and PFC counters with dcb, ethtool and rdma
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [dcb, ethtool, rdma]
artifacts: [live]
symptoms: [PFC pause frames rising, RoCE traffic stalls, pfc-cap]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# RoCE pause and PFC counters with dcb, ethtool and rdma

## Summary
PFC marks traffic priorities as lossless. `dcb` shows PFC settings and counters, `ethtool` the link pause settings, `rdma` the RDMA links and their counters. Ask the human before any change.

## Details
- `<DEV>` the interface; `<RDMA_DEV>` an RDMA device and `<PORT>` its port from `rdma link show`.
- PFC marks flows of a priority as lossless (host dcb-pfc(8)); `requests` counts PFC frames sent per class, `indications` those received, shown only with `-s` or by name.
- `pfc-cap` is the number of classes that support PFC; `ethtool -a <DEV>` queries pause; `ethtool -S <DEV>` prints NIC- and driver-specific statistics, whose names differ across vendors.
- `ethtool --get-tunable <DEV> pfc-prevention-tout` gets the PFC storm prevention timeout in ms (in the host ethtool 7.2 page; older releases not checked).
- `rdma statistic show` shows default hardware counters; optional counters are driver-specific; `rdma statistic mode supported link <RDMA_DEV>/<PORT>` lists a link's.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `dcb -s pfc show dev <DEV>` | unverified |
| all | `ethtool -a <DEV>` | unverified |
| all | `rdma link show` | unverified |
| all | `rdma statistic show` | unverified |

## Pitfalls
- State changes for the human: `ethtool -A`, `--set-tunable`, `dcb pfc set`, `rdma link add` or `delete`, `rdma statistic set` or `unset`.
- No page calls these reads non-invasive; counter meaning, ECN, CNP, PFC deadlock, vendor names: not checked.
- Evidence: host pages (ethtool 7.2, iproute2 7.3), no output here; family coverage not checked.

## Related
- nic-drops-ip-link-ethtool-statistics-and-ring-size: NIC drop counters
- infiniband-port-counters-with-perfquery-and-ibqueryerrors: InfiniBand port counters
- softnet-stat-per-cpu-drops-and-time-squeeze: CPU drops

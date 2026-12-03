---
id: softnet-stat-per-cpu-drops-and-time-squeeze
title: Decode softnet_stat per-CPU drops and time_squeeze
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [mpstat]
artifacts: [live]
symptoms: [softnet_stat columns, time_squeeze growing, dropped packets per CPU]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Decode softnet_stat per-CPU drops and time_squeeze

## Summary
`/proc/net/softnet_stat` has one hexadecimal row per CPU for network softirq; `dropped` and `time_squeeze` separate input-queue loss from an exhausted polling budget.

## Details
- `/proc/net/softnet_stat` had 15 words a line on one host (openSUSE Tumbleweed, kernel 7.3.5); other kernels not checked.
- Column order is in no local page: `man proc` omits it and `net/core/net-procfs.c` is not cached. A research note puts `dropped` in word 2 and `time_squeeze` in word 3: a lead, not checked; confirm a column first.
- In the cached `net/core/dev.c`, `sd->dropped` counts packets the CPU input queue refused, and `time_squeeze` counts poll loops stopped by an exhausted budget or time limit; both at all 7 tags.
- if `time_squeeze` climbs with `%soft` high -> softirq ran out of budget; `mpstat -P ALL` prints `%soft` (host mpstat(1)).
- `netdev_budget`, `netdev_max_backlog` and `netdev_budget_usecs` under `/proc/sys/net/core` hold current limits.

## Commands
The loop prints words 1 to 3 as decimal.

| Family | Command | Verified |
| - | - | - |
| all | `while read -r a b c _; do echo $((16#$a)) $((16#$b)) $((16#$c)); done < /proc/net/softnet_stat` | unverified |
| all | `mpstat -P ALL 1 5` | unverified |
| all | `cat /proc/sys/net/core/netdev_budget /proc/sys/net/core/netdev_max_backlog /proc/sys/net/core/netdev_budget_usecs` | unverified |

## Pitfalls
- Evidence: one host (openSUSE Tumbleweed, kernel 7.3.5, bash); other kernels and shells not checked.
- Sysctl values and tuning numbers are not checked, left out.

## Related
- nic-drops-ip-link-ethtool-statistics-and-ring-size: check NIC counters and the ring for the same loss
- perf-kfree-skb-tracing-drop-reasons-and-dropwatch: trace where packets drop when counters give no location

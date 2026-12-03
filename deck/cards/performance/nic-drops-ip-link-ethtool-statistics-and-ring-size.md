---
id: nic-drops-ip-link-ethtool-statistics-and-ring-size
title: NIC drop counters with ip and ethtool ring read
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ip, ethtool]
artifacts: [live]
symptoms: [rx drops with no socket error, ethtool -S no buffer, ring buffer full]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# NIC drop counters with ip and ethtool ring read

## Summary
`ip -s -s link` shows kernel interface counters, `ethtool -S` NIC and driver counters; read the ring with `ethtool -g` before changing it.

## Details
- `<DEV>` is the interface, e.g. `eth0`; each repeated `s` adds output (host ip(8)).
- One host (openSUSE Tumbleweed, kernel 7.3.5) printed `RX:`, `RX errors:`, `TX:` and `TX errors:` blocks of counters; other kernels not checked, and `ip(8)` names no column.
- `ethtool -S <DEV>` prints NIC- and driver-specific statistics; names differ between vendors (host ethtool(8)).
- if a driver counter for lost packets rises while `ip -s link` stays flat -> the loss may sit in the NIC or driver, not proven; confirm the counter name in the driver documentation first.
- `ethtool -g <DEV>` queries the rx and tx ring parameters; `ethtool -G <DEV>` changes them via `rx`, `rx-mini`, `rx-jumbo`, `tx` (host ethtool(8)).

## Commands
CONFIRM WITH HUMAN: `ethtool -G` changes ring entries on a live interface; confirm the change and the window.

`<N>` is the new ring entry count.

| Family | Command | Verified |
| - | - | - |
| all | `ip -s -s link show <DEV>` | unverified |
| all | `ethtool -S <DEV>` | unverified |
| all | `ethtool -g <DEV>` | unverified |
| all | `ethtool -G <DEV> rx <N>` | unverified |

## Pitfalls
- Evidence: one host (openSUSE Tumbleweed, kernel 7.3.5); ethtool absent there, so those rows rest on the page.
- Which family ships ethtool, and its package name, are not checked.
- Driver counter names and per-family persistence: not checked, left out.

## Related
- softnet-stat-per-cpu-drops-and-time-squeeze: separate CPU input queue drops from NIC counters
- perf-kfree-skb-tracing-drop-reasons-and-dropwatch: trace where packets drop when counters do not say

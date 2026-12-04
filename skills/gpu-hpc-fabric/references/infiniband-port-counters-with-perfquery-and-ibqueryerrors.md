---
id: infiniband-port-counters-with-perfquery-and-ibqueryerrors
title: InfiniBand port counters with perfquery and ibqueryerrors
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [perfquery, ibqueryerrors]
artifacts: [live]
symptoms: [PortXmitWait keeps rising, ibqueryerrors reports a counter]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# InfiniBand port counters with perfquery and ibqueryerrors

## Summary
`perfquery` reads one InfiniBand port's counters; `ibqueryerrors` prints fabric counters above a threshold. Ask the human before a reset or clear.

## Details
- `<LID>` (a port's local id, a number) and `<PORT>` (port number) are the positional numbers of `perfquery`, which reads their PortCounters from the PMA (host perfquery(8)).
- `-x` shows the extended counters instead of the basic ones; that attribute is optional. In PortCounters, PortExtendedCounters and the SL variants, the data components (PortXmitData, PortRcvData) count octets divided by 4.
- `ibqueryerrors` reports per port the error counters above a threshold, default zero; the default threshold file is `/etc/infiniband-diags/error_thresholds`, `--threshold-file` names another; `-c` hides common side-effect counters, `--data` adds the optional data counters, `-r` adds port information.
- if `ibqueryerrors` exits 1 -> a counter is beyond its threshold (or, in check mode, an inconsistency was found); 0 means none beyond; -1 means the scan failed. PortXmitWait meaning: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `perfquery -x <LID> <PORT>` | unverified |
| all | `ibqueryerrors` | unverified |

## Pitfalls
- `perfquery -r` resets counters after the read, `-R` resets only, port 255 means all ports; `ibqueryerrors -k` clears error counters after the read even when not printed and `-K` clears data counters. State changes, never a read-only check; for the human.
- `ibqueryerrors -R` is obsolete and does nothing, unlike `perfquery -R`.
- Evidence: host pages of infiniband-diags 66.0 (page date 2017-08-21); no binary or output here; family coverage not checked.

## Related
- nic-drops-ip-link-ethtool-statistics-and-ring-size: drop counters of an Ethernet NIC
- roce-pfc-pause-and-rdma-statistics-with-dcb-ethtool-and-rdma: pause and PFC counters on the RoCE side
- gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci: find the adapter first

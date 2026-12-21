---
id: sar-block-device-paging-and-network-reports
title: sar paging, block device and network report columns
topic: performance
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [sar]
artifacts: [live]
symptoms: [sar disk await, sar network throughput, which sar option shows major faults, sar %util high on SSD]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# sar paging, block device and network report columns

## Summary
`-B`, `-b`, `-d` and `-n` read paging, whole-system I/O, per-device and network activity from the same data file. Each option shows only the activities that the file recorded.

## Details
- `<FILE>` is a saved sysstat data file.
- `-B` begins with `pgpgin/s pgpgout/s fault/s majflt/s`; `fault/s` counts major plus minor faults, `majflt/s` those that had to load a page from disk (host sar(1)).
- `-b` (whole system): `tps rtps wtps dtps bread/s bwrtn/s bdscd/s`; blocks are 512-byte sectors (host page).
- `-d` (per device): `tps rkB/s wkB/s dkB/s areq-sz aqu-sz await %util`; `await` includes queue time, and `%util` is the share of time requests were issued.
- if `%util` is high on a RAID array or an SSD -> not saturation; the page says it does not reflect their limits.
- `-d -p` (`--pretty`) printed the device name last in a run; `--dev=` limits the device list (host page).
- `-n` keywords include `DEV`, `EDEV`, `SOCK`, `TCP` and `NFS`; `DEV` prints packets and kibibytes per second plus `%ifutil`, and `EDEV` the error and drop counters (host page).
- sar(1): disk reports depend on sadc `-S DISK` or `-S XDISK`, `-n IP` on `-S SNMP`, `-n IP6` on `-S IPV6`. A file lacking the activity answers `Requested activities not available in file <FILE>`. `sar -o` files hold all.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `sar -f <FILE> -B` | unverified |
| all | `sar -f <FILE> -b` | unverified |
| all | `sar -f <FILE> -d` | unverified |
| all | `sar -f <FILE> -d -p` | unverified |
| all | `sar -f <FILE> -n DEV` | unverified |
| all | `sar -f <FILE> -n EDEV` | unverified |

## Pitfalls
- Evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); column names, other families and versions not checked.

## Related
- iostat-extended-columns-and-first-report: the same device columns live
- use-method-run-queue-and-saturation: queue, latency and busy time
- sar-read-a-saved-sysstat-data-file: opening the file and the clock zone

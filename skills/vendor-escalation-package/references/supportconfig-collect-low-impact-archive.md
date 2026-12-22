---
id: supportconfig-collect-low-impact-archive
title: Collect a supportconfig archive with low impact
topic: support-bundles
type: howto
families: [sles]
releases: [all]
arch: [x86_64]
tools: [supportconfig, rpm, df]
artifacts: [supportconfig]
symptoms: [collect supportconfig, supportconfig hangs, SLES support archive, supportutils]
verified: unverified
risk: intrusive
updated: 2026-12-02
sources: [https://raw.githubusercontent.com/openSUSE/supportutils/master/man/supportconfig.8, https://documentation.suse.com/sles/16.0/html/SLES-supportconfig/]
---

# Collect a supportconfig archive with low impact

## Summary
`supportconfig` (a SLES tool per `sources`) builds a support archive but runs many root commands and can load an impaired host. The flags in the `man` rows below are checked for syntax only; paths and behaviour are from `sources` and not checked.

## Details
- The `-r`, `-m`, `-i`, `-T` and `-l` flags are documented in the man page and help of package `supportutils` 3.2.10 (SLE BCI 15.6); other releases are not checked.
- `<CASE>` is the case or SR number; `<KEY>` is a feature key from `supportconfig -F`; `<SECONDS>` a timeout.
- Collection runs many root commands and writes a compressed archive; it can load a host under pressure.
- if under pressure -> `-m` (minimum), `-i <KEY>` (features), `-T <SECONDS>` (cap slow commands); `-l` adds rotated logs.
- `-j` (scrub) is not covered: its package and behaviour are not checked. Treat the archive as holding secrets and keep it access-controlled.

## Commands
CONFIRM WITH HUMAN: `supportconfig` runs many root commands and writes a compressed archive; it can deepen a stall.

| Family | Command | Verified |
| - | - | - |
| all | `df -h /var/log /var/tmp` | unverified |
| sles | `rpm -q supportutils` | man |
| rhel | n/a: not checked | none |
| debian | n/a: not checked | none |
| sles | `supportconfig -r <CASE> -m` | man |
| sles | `supportconfig -i <KEY>` | man |
| sles | `supportconfig -T <SECONDS>` | man |
| sles | `supportconfig -l` | man |

## Pitfalls
- The default output paths and archive name are not checked; the two `df` paths are only candidates.

## Related
- sosreport-collect-low-impact-archive: the RHEL and Debian tool
- kdump-capture-chain: where a vmcore lives
- log-rotated-and-compressed-text-logs: rotated text logs on the host

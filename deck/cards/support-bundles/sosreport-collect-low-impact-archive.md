---
id: sosreport-collect-low-impact-archive
title: Collect a sos support archive with low impact
topic: support-bundles
type: howto
families: [rhel, debian]
releases: [all]
arch: [x86_64]
tools: [sos, rpm, dpkg, df]
artifacts: [sosreport]
symptoms: [collect sosreport, sos report hangs, support archive for escalation]
verified: unverified
risk: intrusive
updated: 2026-12-02
sources: [https://raw.githubusercontent.com/sosreport/sos/main/man/en/sos-report.1, https://raw.githubusercontent.com/sosreport/sos/main/man/en/sos-clean.1]
---

# Collect a sos support archive with low impact

## Summary
`sos report` writes a support archive but runs many root commands and can load an impaired host. Check presence and space, then collect the smallest set.

## Details
- The `man` rows are checked for flag syntax in the `sos report` and `sos clean` help (sos 4.11.2 on AlmaLinux 10, 4.9.1 on Debian 13). Paths and behaviour are from `sources`, not checked.
- <CASE> is the case or SR number; <ARCHIVE> is the archive path; profile names come from `sos report --list-profiles`.
- The package is `sos` on RHEL and `sosreport` on Debian; other releases are not checked.
- if the host is already loaded -> run only the `sos report` row below, which sets low priority and one thread; stop and ask a human if the stall persists.
- Plugin options and output paths are not covered here; the `df` paths are candidates.
- `sos clean` writes a second archive and a mapping file and keeps the original (upstream, not checked); treat the original archive and the mapping file as holding secrets and keep them access-controlled.

## Commands
CONFIRM WITH HUMAN: `sos report` runs many root commands and writes a large archive; it can deepen a stall on a loaded host (its load is not checked).
CONFIRM WITH HUMAN: `sos clean` writes a second archive and a mapping file that is itself sensitive.

| Family | Command | Verified |
| - | - | - |
| all | `df -h /var/tmp /var/log` | unverified |
| rhel | `rpm -q sos` | man |
| debian | `dpkg -s sosreport` | man |
| rhel | `sos report --batch --case-id <CASE> --low-priority --threads=1` | man |
| debian | `sos report --batch --case-id <CASE> --low-priority --threads=1` | man |
| rhel | `sos clean <ARCHIVE>` | man |
| debian | `sos clean <ARCHIVE>` | man |

## Related
- supportconfig-collect-low-impact-archive: the SLES tool
- kdump-capture-chain: where a vmcore lives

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
- No sos tool, man page or cache entry is local; every flag, path and behaviour here is from the upstream pages in `sources`, not checked.
- `<CASE>` is the case or SR number; `<ARCHIVE>` is the archive path; profile names come from `sos report --list-profiles`.
- Which family ships `sos`, its package names and per-release presence are not checked.
- if loaded -> `--estimate-only` first, then the minimum set or one profile with `--low-priority` and `--threads=1`.
- Plugin skip `-n`, log options and output paths are upstream, not checked; the `df` paths are candidates.
- `sos clean` writes a second archive and a mapping file and keeps the original (upstream, not checked); treat the original archive and the mapping file as holding secrets and keep them access-controlled.

## Commands
CONFIRM WITH HUMAN: `sos report` runs many root commands and writes a large archive; it can deepen a stall, also with `--estimate-only` (its load is not checked).
CONFIRM WITH HUMAN: `sos clean` writes a second archive and a mapping file that is itself sensitive.

| Family | Command | Verified |
| - | - | - |
| all | `df -h /var/tmp /var/log` | unverified |
| rhel | `rpm -q sos` | unverified |
| debian | `dpkg -s sosreport` | unverified |
| sles | n/a: not checked | none |
| rhel | `sos report --batch --case-id <CASE> --low-priority --threads=1` | unverified |
| debian | `sos report --batch --case-id <CASE> --low-priority --threads=1` | unverified |
| rhel | `sos clean <ARCHIVE>` | unverified |
| debian | `sos clean <ARCHIVE>` | unverified |

## Related
- supportconfig-collect-low-impact-archive: the SLES tool
- kdump-capture-chain: where a vmcore lives

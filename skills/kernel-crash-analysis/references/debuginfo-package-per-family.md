---
id: debuginfo-package-per-family
title: Get the debuginfo package for an exact kernel release
topic: debug-artifacts
type: howto
families: [rhel, sles, debian]
releases: [rhel9, sles15sp6, debian12, debian13]
arch: [x86_64]
tools: [dnf, zypper, apt, dpkg, rpm]
artifacts: [debuginfo, vmlinux]
symptoms: [kernel-debuginfo not found, no debug symbols, debug repo not enabled, vmlinux file not found]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# Get the debuginfo package for an exact kernel release

## Summary
The kernel's DWARF comes as a separate package whose version must equal the dump's release; it is absent by default. Query rows cover rhel, sles and debian; enable and install rows exist only for rhel9, sles15sp6 and debian.

## Details
- `<KVER>` is the crashed kernel's release string, not the analysis host's.
- `<VERSION>` is the SLES package version from the search output, not the release string.
- `rpm -q` and `dpkg -s` see installed packages only, not what a repository offers.
- only rhel9, sles15sp6, debian12, debian13 were checked; others were not.

## Commands

| Family | Command | Verified |
| - | - | - |
| rhel | `rpm -q kernel-debuginfo-<KVER>` | man |
| rhel | `dnf repoquery kernel-debuginfo-<KVER>` | unverified |
| sles | `zypper search -s kernel-default-debuginfo` | unverified |
| debian | `dpkg -s linux-image-<KVER>-dbg` | man |
| debian | `apt-cache policy linux-image-<KVER>-dbg` | unverified |
CONFIRM WITH HUMAN: enables a RHEL 9 debug repository (entitlement or network needed).
| rhel9 | `subscription-manager repos --enable=rhel-9-for-$(uname -m)-baseos-debug-rpms` | unverified |
CONFIRM WITH HUMAN: installs a multi-gigabyte debuginfo package.
| rhel9 | `dnf install kernel-debuginfo-<KVER>` | unverified |
| sles15sp6 | `zypper install kernel-default-debuginfo-<VERSION>` | unverified |
| debian | `apt install linux-image-<KVER>-dbg` | unverified |
| ubuntu | n/a: not checked (ddebs unverified) | none |

## Pitfalls
- On RHEL, kernel-debuginfo needs kernel-debuginfo-common-x86_64 of the same version (checked on AlmaLinux).
- SLES may need a Debuginfo repository enabled before the install row works (not checked for SP6, SP7 or SLES 16); see SCC or the repository manager.
- Debian ships `-dbg` in the main archive (bookworm, trixie); Ubuntu uses `-dbgsym` from the ddebs repository, unverified.

## Related
- symbols-must-match-the-dump: why the exact build matters

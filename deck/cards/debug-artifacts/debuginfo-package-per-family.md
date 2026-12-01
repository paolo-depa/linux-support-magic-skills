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
symptoms: [kernel-debuginfo not found, no debug symbols, debug repo not enabled, install vmlinux]
verified: unverified
risk: intrusive
updated: 2026-12-01
---

# Get the debuginfo package for an exact kernel release

## Summary
The kernel's DWARF comes as a separate package whose version must equal the dump's release. It is large and absent by default; RHEL needs a debug repository first.

## Details
- `<KVER>` is the crashed kernel's release string, not the analysis host's.
- `<VERSION>` is the SLES package version, not the release string; copy it from the search output.
- `rpm -q` and `dpkg -s` see installed packages only, not what a repository offers.
- only rhel9, sles15sp6, debian12, debian13 were checked; others were not.

CONFIRM WITH HUMAN: the rhel9 repository-enable row and the rhel9, sles15sp6 and debian install rows enable a repository and install a multi-gigabyte package; needs entitlement or network access.

## Commands

| Family | Command | Verified |
| - | - | - |
| rhel | `rpm -q kernel-debuginfo-<KVER>` | man |
| rhel | `dnf repoquery kernel-debuginfo-<KVER>` | unverified |
| sles | `zypper search -s kernel-default-debuginfo` | unverified |
| debian | `dpkg -s linux-image-<KVER>-dbg` | man |
| debian | `apt-cache policy linux-image-<KVER>-dbg` | unverified |
| rhel9 | `subscription-manager repos --enable=rhel-9-for-$(uname -m)-baseos-debug-rpms` | unverified |
| rhel9 | `dnf install kernel-debuginfo-<KVER>` | unverified |
| sles15sp6 | `zypper install kernel-default-debuginfo-<VERSION>` | unverified |
| debian | `apt install linux-image-<KVER>-dbg` | unverified |
| ubuntu | n/a: not checked (ddebs unverified) | none |

## Pitfalls
- On RHEL, kernel-debuginfo needs kernel-debuginfo-common-x86_64 of the same version (checked on AlmaLinux).
- SLES 15 SP7 and SLES 16 debuginfo enablement was not checked; check SCC or the repository manager.
- Debian ships `-dbg` in the main archive (bookworm, trixie); Ubuntu puts `-dbgsym` in the ddebs repository instead, which must be enabled, and those steps are unverified.

## Related
- symbols-must-match-the-dump: why the exact build matters

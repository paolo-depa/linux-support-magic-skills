---
id: debuginfo-package-per-family
title: Get the debuginfo package for an exact kernel release
topic: debug-artifacts
type: howto
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
arch: [x86_64]
tools: [dnf, zypper, apt, dpkg]
artifacts: [debuginfo, vmlinux]
symptoms: [kernel-debuginfo not found, no debug symbols for this kernel, install vmlinux, debug repo not enabled]
verified: unverified
risk: intrusive
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Get the debuginfo package for an exact kernel release

## Summary
Every family ships the kernel's DWARF in a separate package whose version must equal the dump's release. The package is large, so it is absent by default, and RHEL needs a debug repository enabled first.

## Details
- `<KVER>` is the release string of the crashed kernel, not of the analysis host.
- if the analysis host runs a different kernel -> still install the package for `<KVER>`.
- if the repository does not offer `<KVER>` -> the kernel is old or from a channel that is not enabled; fetch the package from the vendor archive.
- `<VERSION>` on SLES is the full package version, not the release string; copy it from the search output.

CONFIRM WITH HUMAN: rows 4 to 7 enable a repository and install a multi-gigabyte package; this changes the host and needs entitlement or network access.

## Commands

| Family | Command | Verified |
| - | - | - |
| rhel | `rpm -q kernel-debuginfo-<KVER>` | man |
| sles | `zypper search -s kernel-default-debuginfo` | man |
| debian | `dpkg -s linux-image-<KVER>-dbg` | man |
| rhel9 | `subscription-manager repos --enable=rhel-9-for-$(uname -m)-baseos-debug-rpms` | unverified |
| rhel9 | `dnf install kernel-debuginfo-<KVER>` | unverified |
| sles15sp6 | `zypper install kernel-default-debuginfo-<VERSION>` | unverified |
| debian | `apt install linux-image-<KVER>-dbg` | unverified |

## Pitfalls
- SLES 16 debuginfo repository enablement is not documented here; check SCC or the repository manager before promising it.
- Debian and Ubuntu publish `-dbg` packages in the normal archive, so no extra repository is needed.

## Related
- symbols-must-match-the-dump: why the exact build matters
- read-kernel-release-from-vmcore: getting `<KVER>` from the dump

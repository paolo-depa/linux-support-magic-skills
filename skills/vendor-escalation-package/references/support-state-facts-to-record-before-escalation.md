---
id: support-state-facts-to-record-before-escalation
title: Record support-state facts before escalating to a vendor
topic: support-bundles
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [uname, lsmod, modinfo, rpm, dpkg]
artifacts: [kernel-log]
symptoms: [record before a vendor case, is my kernel supported]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Record support-state facts before escalating to a vendor

## Summary
The vendor decides what counts as supported. Record these read-only facts and ask the vendor which affect support. No verdict or vendor term is checked.

## Details
- `<MODULE>` is a name from `lsmod`; `<PACKAGE>` is the package in question.
- `modinfo -F <field>` prints a field only if the module carries it.
- `/proc/cmdline` may hold device ids; copy what is needed.
- if `rpm -V` or `dpkg -V` prints lines -> record them as data.
- `zypper lifecycle` has a man page (zypper-lifecycle(8): products and packages lifecycle overview); it was not run.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `cat /etc/os-release` | unverified |
| all | `uname -r` | unverified |
| all | `cat /proc/sys/kernel/tainted` | unverified |
| all | `cat /proc/cmdline` | unverified |
| all | `lsmod` | unverified |
| all | `modinfo -F license <MODULE>` | unverified |
| all | `mokutil --sb-state` | unverified |
| rhel | `rpm -qi <PACKAGE>` | unverified |
| sles | `rpm -qi <PACKAGE>` | unverified |
| rhel | `rpm -V <PACKAGE>` | unverified |
| sles | `rpm -V <PACKAGE>` | unverified |
| sles | `zypper lifecycle` | unverified |
| debian | `dpkg -s <PACKAGE>` | unverified |
| debian | `dpkg -V <PACKAGE>` | unverified |

## Pitfalls
- On one host (openSUSE Tumbleweed) `modinfo` was off the non-root PATH; the binary was `/usr/sbin/modinfo` there. Other families: not checked.
- Tool presence per family: not checked.

## Related
- kernel-taint-flags-decode: taint mask
- livepatch-state-sysfs-directory-modules-and-taint: live patch signs in modules and taint
- evidence-archive-check-size-and-checksum-before-upload: check a bundle before upload
- sosreport-collect-low-impact-archive: RHEL or Debian bundle
- supportconfig-collect-low-impact-archive: SLES bundle

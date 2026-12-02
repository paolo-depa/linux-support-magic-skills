---
id: livepatch-state-sysfs-directory-modules-and-taint
title: Read livepatch state from sysfs modules and the taint mask
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [lsmod, ls, cat]
artifacts: [kernel-log]
symptoms: [is a livepatch loaded, /sys/kernel/livepatch empty, Tainted K, livepatch status]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read livepatch state from sysfs modules and the taint mask

## Summary
Three local signals can show whether a live patch is active: a sysfs directory, the module list and the taint mask. No local page describes the sysfs entries, so read them as evidence to record, not as a verdict.

## Details
- `/sys/kernel/livepatch` existed on one host (kernel 7.3.5) and was empty; what its entries mean is not checked.
- `lsmod` shows the loaded modules with size and use count (man lsmod); whether a live patch shows up there, and its name, is not checked.
- Taint letter `K` is bit 15 and marks a live patch; see Related for the full mask.
- `cat /proc/sys/kernel/tainted` prints the numeric mask; it printed 0 on that host.
- `zypper lifecycle` reports product and package support end dates (man zypper-lifecycle), not livepatch state.
- if the directory lists entries -> record their names and the taint mask; the entries are not decoded here.
- if the directory is empty and `K` is clear -> neither signal shows a live patch on that host; other kernels are not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `ls -la /sys/kernel/livepatch` | unverified |
| all | `lsmod` | unverified |
| all | `cat /proc/sys/kernel/tainted` | unverified |
| rhel | n/a: kpatch not checked | none |
| debian | n/a: canonical-livepatch not checked | none |

## Pitfalls
- Vendor livepatch tools have no local page; all are not checked.
- One host only; other kernels are not checked.

## Related
- kernel-taint-flags-decode: bit 15 `K` and the full mask

---
id: kdump-failure-modes
title: Why a configured host still produced no vmcore
topic: vmcore
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [kdumpctl, journalctl]
artifacts: [vmcore]
symptoms: [no vmcore after panic, dump-incomplete, kdump service failed, crashkernel not reserved, kdump status not operational]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Why a configured host still produced no vmcore

## Summary
A missing dump has a short list of causes, and each leaves a different trace: no memory reserved, the service not armed, a target that does not exist, the capture kernel dying, or the save being cut short.

## Details
- if `/proc/cmdline` has no `crashkernel=` -> nothing was reserved at boot; the capture kernel never existed.
- if the service is not operational -> the capture kernel image was not loaded, usually because the dump path is missing or the package is incomplete.
- if the dump directory exists but is empty -> read the previous boot's log for a kdump error and check free space on the target.
- if the file is named `dump-incomplete` -> the save started and was cut off: full disk, a slow target, or a reset during the save.
- if the host hangs instead of rebooting -> suspect firmware or a driver missing from the capture initramfs; use the BMC or serial console.
- if the capture kernel reports out of memory -> the reservation is too small for this machine; raise it and test with a deliberate crash on an idle host.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/cmdline` | unverified |
| rhel | `kdumpctl status` | unverified |
| sles | `systemctl status kdump` | unverified |
| debian | `kdump-config show` | unverified |
| all | `df -h /var/crash` | man |

## Pitfalls
- `kdumpctl status` says operational while the dump path is a mount that is not present at crash time; check the target, not only the service.
- On RHEL 8 and 9 the dump path is not created for you; a missing directory fails the save silently at crash time.

## Related
- kdump-capture-chain: the pieces that must all be in place
- debuginfo-package-per-family: the next step once a dump exists

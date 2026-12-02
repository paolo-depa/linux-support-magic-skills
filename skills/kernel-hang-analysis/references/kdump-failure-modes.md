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
symptoms: [no vmcore after panic, vmcore-incomplete, kdump service failed, crashkernel not reserved, kdump status not operational]
verified: unverified
risk: read-only
updated: 2026-12-02
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Why a configured host still produced no vmcore

## Summary
A missing dump has a short list of causes, each leaving a different trace: no memory reserved, the service not armed, an absent target, the capture kernel dying, or a save cut short.

## Details
- if `/proc/cmdline` has no `crashkernel=` -> nothing was reserved at boot; the capture kernel never existed.
- if the service is not operational -> the capture kernel image was not loaded; check the crashkernel reservation and that the package is complete.
- if the dump directory exists but is empty -> read the previous boot's log for a kdump error and check free space on the target.
- if RHEL leaves `vmcore-incomplete`, or SLES leaves a `README.txt` saying the dump is likely incomplete -> the save started and was cut off: full disk, a slow target, or a reset during the save. The Debian marker was not checked.
- if the host hangs instead of rebooting -> suspect firmware or a driver missing from the capture initramfs; use the BMC or serial console.
- if the capture kernel reports out of memory -> the reservation is too small; raise it and test with a deliberate crash on an idle host.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/cmdline` | unverified |
| rhel | `kdumpctl status` | unverified |
| sles | `systemctl status kdump` | unverified |
| debian | `kdump-config show` | unverified |
| all | `df -h /var/crash` | unverified |

## Pitfalls
- `kdumpctl status` only reads `/sys/kernel/kexec_crash_loaded`, so a dump target on a mount absent at crash time still passes status.
- On RHEL 8, 9 and 10 and on SLES the capture kernel runs `mkdir -p` for the save path; the mount point of a separate dump filesystem must exist and be mountable, and SLES NFS, CIFS, ftp and sftp targets must exist first.

## Related
- kdump-capture-chain: the pieces that must all be in place
- debuginfo-package-per-family: the next step once a dump exists

---
id: kdump-capture-chain
title: How kdump turns a panic into a vmcore on disk
topic: vmcore
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [kexec-tools, makedumpfile]
artifacts: [vmcore]
symptoms: [kernel panic left no dump, crashkernel reserved memory, how does kdump work, dump target full]
verified: unverified
risk: read-only
updated: 2026-12-02
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# How kdump turns a panic into a vmcore on disk

## Summary
kdump reserves a small region of memory at boot and keeps a second kernel image there. When the main kernel panics, kexec boots that capture kernel, which still sees the dead kernel's memory and writes it out with makedumpfile.

## Details
- `<SIZE>` is the reservation written as `crashkernel=<SIZE>` on the kernel command line; it is taken at boot, so a change needs a reboot.
- The capture kernel exposes the dead kernel's memory as `/proc/vmcore`; it is not visible on a running system.
- makedumpfile filters and compresses `/proc/vmcore` into the file on disk, so the dump can be far smaller than RAM.
- if the dump target is a separate filesystem -> its mount point must exist and be mountable before the crash.
- if the target is NFS, CIFS, ftp or sftp on SLES -> that directory must exist already; a local path below the mount point is created with `mkdir -p`.
- if the capture kernel itself runs out of memory -> the reservation is too small; raise it and test again.
- Companions beside the vmcore: `dmesg` and `README.txt` on SLES 15 SP6, `vmcore-dmesg.txt` on RHEL; Debian and SLES 16 were not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/cmdline` | unverified |
| all | `journalctl -k -g crashkernel` | unverified |
| rhel | `grep -v "^#" /etc/kdump.conf` | unverified |
| sles | `grep KDUMP_SAVEDIR /etc/sysconfig/kdump` | unverified |
| debian | `grep KDUMP_COREDIR /etc/default/kdump-tools` | unverified |

## Pitfalls
- A panic with no reservation writes no dump and leaves almost no trace; check `crashkernel=` first when a dump is missing.
- `crashkernel=auto` is RHEL 8 only; RHEL 9 and 10 size it with `kdumpctl reset-crashkernel`, and RHEL 10 keeps `kdumpctl` in package kdump-utils.

## Related
- kdump-failure-modes: why a configured host still produced no dump
- read-kernel-release-from-vmcore: identifying the dump before opening it

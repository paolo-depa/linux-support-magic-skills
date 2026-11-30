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
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# How kdump turns a panic into a vmcore on disk

## Summary
kdump reserves a small region of memory at boot and keeps a second kernel image there. When the main kernel panics, kexec boots that capture kernel, which still sees the dead kernel's memory and writes it out with makedumpfile. The result is a vmcore file plus the tail of the kernel log.

## Details
- `<SIZE>` is the reservation written as `crashkernel=<SIZE>` on the kernel command line.
- The reservation is taken at boot; a change needs a reboot.
- The capture kernel exposes the dead kernel's memory as `/proc/vmcore`; it is not visible on a running system.
- makedumpfile filters and compresses `/proc/vmcore` into the file on disk, so the dump can be far smaller than RAM.
- if the dump target is a filesystem or an ssh target -> it must exist and have room before the crash; the capture kernel does not create a missing directory on every family.
- if the capture kernel itself runs out of memory -> the reservation is too small for the machine; raise it and test again.
- Useful companions next to the vmcore: `vmcore-dmesg.txt` on RHEL, `dmesg` on SLES 16, `dmesg.<TS>` on Debian; all hold the kernel log tail.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/cmdline` | unverified |
| all | `journalctl -k -g crashkernel` | unverified |
| rhel | `grep -v "^#" /etc/kdump.conf` | man |
| sles | `grep KDUMP_SAVEDIR /etc/sysconfig/kdump` | unverified |
| debian | `grep KDUMP_COREDIR /etc/default/kdump-tools` | unverified |

## Pitfalls
- A panic with no reservation writes no dump and leaves almost no trace; check `crashkernel=` first when a dump is missing.
- `crashkernel=auto` is valid on RHEL 8 only; RHEL 9 and 10 size the reservation with `kdumpctl reset-crashkernel`.

## Related
- kdump-failure-modes: why a configured host still produced no dump
- read-kernel-release-from-vmcore: identifying the dump before opening it

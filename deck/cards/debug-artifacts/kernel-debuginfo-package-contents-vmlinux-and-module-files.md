---
id: kernel-debuginfo-package-contents-vmlinux-and-module-files
title: What a kernel debuginfo package installs
topic: debug-artifacts
type: reference
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13]
arch: [x86_64]
tools: [crash, dnf]
artifacts: [debuginfo, vmlinux]
symptoms: [where is vmlinux in debuginfo, module debug files, kernel-debuginfo-common, crash cannot find vmlinux]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# What a kernel debuginfo package installs

## Summary
A kernel debuginfo package installs a vmlinux with DWARF, and per family module debug files and a common or source package. List files; crash needs the vmlinux or its search directory.

## Details
- `<VMLINUX>` is the debug file; `<VMCORE>` the dump; `<KVER>` the release; `<KO>` a module file; `<kernelrelease>` the release before `-<flavor>`; `<arch>` the CPU architecture; `<variant>` and `<flavor>` the build-variant name.
- rhel9: `kernel-debuginfo` installs `/usr/lib/debug/lib/modules/<KVER>/vmlinux`; rhel8 and rhel10 not checked. rhel: variant packages `kernel-<variant>-debuginfo` need `kernel-debuginfo-common-<arch>` same version and release.
- sles15sp6: `kernel-default-debuginfo` comes from `*-Debuginfo-Updates`; sles: the file is `vmlinux-<kernelrelease>-<flavor>.debug`, not the `.gz`; debugsource/module paths not checked.
- debian: `linux-image-<KVER>-dbg` installs `/usr/lib/debug/boot/vmlinux-<KVER>` and `/usr/lib/debug/lib/modules/<KVER>/vmlinux`, plus `<KO>` files without `.debug`.
- crash without a NAMELIST on a live system looks in `/usr/lib/debug/lib/modules/<kernel-version>`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash <VMLINUX> <VMCORE>` | unverified |
| rhel | `dnf repoquery -l kernel-debuginfo-<KVER>` | unverified |

## Pitfalls
- The sles `.gz` is not the DWARF file.
- The no-NAMELIST search is the live-system form; a dumpfile needs NAMELIST (`<VMLINUX>`) and MEMORY-IMAGE (`<VMCORE>`).

## Related
- symbols-must-match-the-dump: vmlinux matching
- debuginfo-package-per-family: packages
- dwarf-sections-and-split-debug-files: split debug
- kernel-flavor-suffix-and-debuginfo-package-names-per-family: package names
- debug-kernel-flavor-is-not-the-debuginfo-package: debug kernel vs symbols

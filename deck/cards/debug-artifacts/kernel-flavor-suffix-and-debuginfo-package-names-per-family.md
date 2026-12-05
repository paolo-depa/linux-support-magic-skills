---
id: kernel-flavor-suffix-and-debuginfo-package-names-per-family
title: Kernel flavor suffix and debuginfo package names
topic: debug-artifacts
type: reference
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13]
arch: [x86_64]
tools: [uname]
artifacts: [debuginfo]
symptoms: [which kernel flavor, release ends -default, debuginfo package name, flavor suffix]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Kernel flavor suffix and debuginfo package names

## Summary
A flavor is a kernel build variant named in the package. RHEL adds `+<variant>`, SLES ends the release `-<flavor>`, Debian puts it last in `uname -r`; read these from the crashed kernel's release, `<KVER>`.

## Details
- `<variant>` and `<flavor>` are one build-variant name (Debian writes flavour); `<arch>` is the CPU architecture; `<kernelrelease>` is the release before `-<flavor>`.
- rhel: `kernel` is a meta package without files; rhel8 builds `debug` and `zfcpdump` (s390x), rhel9 x86_64 `debug`, `rt`, `rt-debug`, rhel10 more; shipping not checked.
- rhel9: each variant has `kernel-<variant>-debuginfo` (base `kernel-debuginfo`) and needs `kernel-debuginfo-common-<arch>` same version and release.
- sles: `kernel-<flavor>` with `CONFIG_LOCALVERSION` ends the release `-<flavor>`; the debug file is `vmlinux-<kernelrelease>-<flavor>.debug`, the package `kernel-<flavor>-debuginfo` (inferred).
- sles x86_64 configs: sles15sp6 has `default`, `debug`, `kvmsmall`; sles15sp7 and sles16 omit `debug`; sles16 adds `rt`.
- debian: the flavor is the text after the version numbers of `uname -r` and may hold a dash; the package is `linux-image-<KVER>-dbg`, since `<KVER>` already ends in the flavour; `-dbg` is detached symbols, not a debug kernel.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `uname -r` | unverified |

## Pitfalls
- rhel: base `kernel-debuginfo` does not describe a `+debug` or `+rt` build; `kernel-debuginfo-common-<arch>` must match its version and release.
- `uname -r` is the running kernel; for a dump take `<KVER>` from the vmcore.

## Related
- debuginfo-package-per-family: base packages
- symbols-must-match-the-dump: release match
- debug-kernel-flavor-is-not-the-debuginfo-package: debug kernel vs symbols
- kernel-debuginfo-package-contents-vmlinux-and-module-files: what the package installs

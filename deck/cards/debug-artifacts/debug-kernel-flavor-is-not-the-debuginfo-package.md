---
id: debug-kernel-flavor-is-not-the-debuginfo-package
title: A debug kernel flavor is not the debuginfo package
topic: debug-artifacts
type: pitfall
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13]
arch: [x86_64]
tools: [uname]
artifacts: [debuginfo]
symptoms: [kernel-debug no symbols, debug kernel vs debuginfo, flavor suffix in dump, which debuginfo package]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# A debug kernel flavor is not the debuginfo package

## Summary
A debug kernel is a separate build with debugging options; a debuginfo or dbg package holds symbols for an existing build. They are different downloads; one does not replace the other.

## Details
- `<flavor>` is the build-variant name in the release; `<kernelrelease>` is the release before `-<flavor>`; `<KVER>` is the dump's release; `+debug` (RHEL) or `-debug` (SLES) marks a debug build, not a debuginfo package.
- rhel9: `kernel-debug` is an optional kernel with many debugging options, at a performance cost; it owns `kernel-debug-debuginfo` and its own modules.
- sles: `CONFIG_LOCALVERSION` puts the flavor in the release; sles15sp6 config has `debug`, sles15sp7 and sles16 do not.
- sles spec: the debug file is `vmlinux-<kernelrelease>-<flavor>.debug`; the package is `kernel-<flavor>-debuginfo` (inferred).
- debian: no debug kernel flavor here; `-dbg` and ubuntu `-dbgsym` are detached symbols.
- if the release has a flavor suffix -> ask for that flavor's debuginfo.
- if the debug kernel is installed without its debuginfo -> symbols are still missing.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `uname -r` | unverified |

## Pitfalls
- rhel: `kernel-debug` is the debug kernel; its symbols are `kernel-debug-debuginfo`, not `kernel-debuginfo`; `zfcpdump` is s390x.
- `uname -r` is the running kernel; for a dump take `<KVER>` from the vmcore.
- Debian `-dbg` and Ubuntu `-dbgsym` are symbols, not debug kernels.

## Related
- debuginfo-package-per-family: base packages
- symbols-must-match-the-dump: release match
- read-kernel-release-from-vmcore: read the release
- kernel-flavor-suffix-and-debuginfo-package-names-per-family: flavor and package names
- kernel-debuginfo-package-contents-vmlinux-and-module-files: what the debuginfo holds

---
id: rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module
title: Build environment for a crashed kernel's out-of-tree module
topic: debug-artifacts
type: howto
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [crash, make]
artifacts: [vmcore, build]
symptoms: [module for crashed kernel, mod -s]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Build environment for a crashed kernel's out-of-tree module

## Summary
To build a module for a crashed kernel, take release, build-id and compiler from the dump. Use a build tree of that release and flavor, not the host's `uname -r`.

## Details
- `<VMCORE>` is the dump, `<KVER>` its release, `<KREL>` it without the flavor suffix, `<FLAVOR>` the flavor, `<KDIR>` the build tree, `<SRC>` the module source, `<MOD>` a module, `<KO>` its file.
- `--build-id` needs kernel v5.9 or newer; crash 8.0.6 and 8.0.4 do not list it.
- `linux_banner` has the compiler text.
- `<KDIR>` holds `.config` and `Module.symvers`. rhel: `/lib/modules/<KVER>/build` (kernel-devel; CentOS Stream spec, upstream of RHEL). sles: `/usr/src/linux-<KREL>-obj/x86_64/<FLAVOR>` (SUSE spec; SLES not checked). debian: `/usr/src/linux-headers-<KVER>`.
- if make warns that the compiler differs from the kernel's -> use the banner's compiler. Enterprise kernels: not checked.
- crash master source does not check a `.ko` against the dump; compare `srcversion`.

## Commands
CONFIRM WITH HUMAN: make runs the module's Makefile with your rights.

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | unverified |
| all | `crash --build-id <VMCORE>` | unverified |
| all | `crash> p linux_banner` | unverified |
| all | `crash> mod -s <MOD> <KO>` | unverified |
| all | `modinfo -F srcversion <KO>` | unverified |
| all | `make -C <KDIR> M=<SRC> modules` | unverified |

## Related
- symbols-must-match-the-dump: vmlinux
- debuginfo-package-per-family: debuginfo
- kernel-module-identity-vermagic-modinfo-and-module-symvers: srcversion and symvers
- kernel-flavor-suffix-and-debuginfo-package-names-per-family: release and flavor

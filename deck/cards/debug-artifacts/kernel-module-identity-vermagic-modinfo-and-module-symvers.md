---
id: kernel-module-identity-vermagic-modinfo-and-module-symvers
title: Kernel module identity: vermagic, srcversion, Module.symvers
topic: debug-artifacts
type: reference
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [modinfo, modprobe]
artifacts: [build]
symptoms: [version magic should be, disagrees about version of symbol]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Kernel module identity: vermagic, srcversion, Module.symvers

## Summary
A module build is identified by its `.modinfo` fields (`vermagic`, `srcversion`) and its imported symbol CRCs. The loader checks vermagic and CRCs.

## Details
- `<KO>` is a module file, `<KVER>` the crashed kernel's release, `<mod>` a module name, `<sym>` a symbol name.
- Source 7.3.5: with CRCs (`__versions`) the loader skips the release word of vermagic; without CRCs it compares all.
- if a log shows `version magic '...' should be '...'` -> vermagic mismatch.
- if a log shows `<mod>: disagrees about version of symbol <sym>` -> CRC mismatch; `module_layout` is checked too.
- `srcversion` is added for MODULE_VERSION modules, or all with CONFIG_MODULE_SRCVERSION_ALL.
- if `intree` is absent -> loading taints (TAINT_OOT_MODULE).
- Module.symvers: tab separated CRC, symbol, module, export type, namespace; the CRC reads 0x00000000 without CONFIG_MODVERSIONS.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `modinfo -F vermagic <KO>` | unverified |
| all | `modinfo -F srcversion <KO>` | unverified |
| all | `modprobe --dump-modversions <KO>` | unverified |
| rhel | `less /lib/modules/<KVER>/build/Module.symvers` | unverified |
| sles | `zcat /boot/symvers-<KVER>.gz` | unverified |
| debian | `less /usr/src/linux-headers-<KVER>/Module.symvers` | unverified |

## Pitfalls
- rhel path: CentOS Stream spec, upstream of RHEL; sles and debian paths not checked.
- The loader rules are read from the 7.3.5 source; RHEL, SLES and Debian kernels not checked.

## Related
- symbols-must-match-the-dump: vmlinux match
- build-id-links-binary-core-and-debug-file: build-id of binaries
- kernel-taint-flags-decode: taint
- rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module: building the module

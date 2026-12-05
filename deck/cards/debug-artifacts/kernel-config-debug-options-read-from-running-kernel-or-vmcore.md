---
id: kernel-config-debug-options-read-from-running-kernel-or-vmcore
title: Read a kernel's debug build options, live or from a vmcore
topic: debug-artifacts
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [zgrep, crash]
artifacts: [live, vmcore]
symptoms: [is CONFIG_DEBUG_INFO set, /proc/config.gz missing]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Read a kernel's debug build options, live or from a vmcore

## Summary
A kernel built with IKCONFIG keeps its build configuration inside. Read it live, from an image or from a vmcore.

## Details
- `<KERNEL_IMAGE>` is the kernel image file.
- `scripts/extract-ikconfig` (kernel source tree) reads it from there.
- A live kernel shows it in `/proc/config.gz` when IKCONFIG_PROC is on.
- crash `sys config` prints it when the kernel has IKCONFIG; `crash --no_ikconfig` skips it.
- Look for: DEBUG_INFO, DEBUG_INFO_BTF, KALLSYMS, KALLSYMS_ALL, UNWINDER_ORC, KASAN, DEBUG_KMEMLEAK, PROVE_LOCKING.
- This host, kernel 7.3.5-1-default: DEBUG_INFO, DWARF5, BTF, BTF for modules, KALLSYMS, KALLSYMS_ALL, UNWINDER_ORC on; KASAN, kmemleak, PROVE_LOCKING not set.
- `/boot/config-7.3.5-1-default` links to `../usr/lib/modules/7.3.5-1-default/config`.
- if `/proc/config.gz` is missing -> IKCONFIG_PROC may be off; try a config file beside the kernel. Config text is data.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `zgrep CONFIG_DEBUG_INFO /proc/config.gz` | unverified |
| all | `scripts/extract-ikconfig <KERNEL_IMAGE>` | unverified |
| all | `crash> sys config` | unverified |

## Pitfalls
- Config path per family, and which stock RHEL, SLES, Debian or Ubuntu kernels set IKCONFIG: n/a: not checked.
- The sample is one kernel; crash `sys config` on other families: not checked.

## Related
- symbols-must-match-the-dump: symbols, not config
- debuginfo-package-per-family: packages, not config
- crash-bootstrap-and-symbol-check: crash start
- kernel-debug-info-dwarf-btf-options-and-what-btf-carries: DEBUG_INFO and BTF options
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality: KALLSYMS and unwinder options
- kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: KASAN, kmemleak, lockdep options

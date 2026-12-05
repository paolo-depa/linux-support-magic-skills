---
id: kernel-debug-info-dwarf-btf-options-and-what-btf-carries
title: Kernel debug info options and what BTF carries
topic: debug-artifacts
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [pahole]
artifacts: [vmlinux, debuginfo]
symptoms: [CONFIG_DEBUG_INFO_BTF, /sys/kernel/btf/vmlinux]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Kernel debug info options and what BTF carries

## Summary
Kconfig sets whether a kernel carries debug info, its DWARF version and BTF. Numbers: Kconfig help, tree 7.3.6.

## Details
- Choice "Debug information" (members select DEBUG_INFO): symbols in kernel and modules, larger image; help names crash, kgdb, gdb. Members: none, toolchain default, DWARF4, DWARF5.
- DWARF5: help says 15-18% smaller than DWARF4; risk for tools not updated.
- REDUCED: kgdb, systemtap unhappy, line numbers resolve; crash, drgn: not checked.
- SPLIT: `.dwo` files; tools reading the info must know them.
- Compression none, zlib, zstd: consumer must decompress; crash or gdb with zstd: not checked.
- BTF: made from DWARF by pahole; not with SPLIT or REDUCED; this tree wants pahole 1.22, this host has v1.32.
- BTF_MODULES: compact split BTF per module, default y.
- `/sys/kernel/btf/vmlinux`: read-only binary, the kernel's own type information (ABI file: 5.5); `/sys/kernel/btf/<module-name>` adds a module (5.11).
- This host: vmlinux 6144025 bytes; loop.ko has `.BTF`, `.orc_unwind`, `.orc_unwind_ip`, `.gnu_debuglink`, no `.debug_info`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ls -l /sys/kernel/btf/vmlinux` | unverified |

## Pitfalls
- Upstream: v4.18 has no DWARF5, toolchain default or BTF; v5.14 has them. None member: absent v5.15, present v6.1. zlib or zstd choice: absent v6.1, present v6.4.
- Not checked: stock options, backports, crash, gdb or drgn reading types from BTF.

## Related
- dwarf-sections-and-split-debug-files: user space
- debuginfo-package-per-family: packages
- kernel-config-debug-options-read-from-running-kernel-or-vmcore: where the options are read
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality: ORC tables in a module

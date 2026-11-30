---
id: vmcoreinfo-note-contents
title: What the vmcoreinfo note tells you before you open the dump
topic: vmcore
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [readelf, crash]
artifacts: [vmcore]
symptoms: [which kernel made this dump, vmcoreinfo note, readelf shows VMCOREINFO, dump metadata]
verified: man
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# What the vmcoreinfo note tells you before you open the dump

## Summary
A kernel vmcore is an ELF file with an extra note, `VMCOREINFO`, written by the crashed kernel. It records the release string, page size and the values of the symbols and structure offsets that a reader needs, so a tool does not have to guess them from the debuginfo.

## Details
- `<VMCORE>` is the dump file. It may be named `vmcore` or `dump.<TS>` depending on the family.
- The note holds the release string, the page size, symbol values and offsets such as `task_struct` field positions.
- if a tool reports a field offset that does not exist in your debuginfo -> the dump and the debuginfo disagree; compare the release in the note with the installed debug package.
- if `readelf -n` prints the note as hex bytes -> that is a display choice of your binutils, not a damaged dump; read the release with `crash --osrelease` instead.
- The note describes the kernel that crashed. Symbols it lists are addresses in that kernel, not addresses to use after a reboot.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -n <VMCORE>` | man |
| all | `crash --osrelease <VMCORE>` | man |

## Pitfalls
- `readelf` needs to know the note's owner; an old binutils prints it raw.
- Do not edit or re-pack a vmcore to make a note readable; keep the original and work on a copy.

## Related
- read-kernel-release-from-vmcore: the same release and build-id, read with crash
- kdump-capture-chain: how the note gets into the file

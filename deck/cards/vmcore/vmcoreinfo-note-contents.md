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
symptoms: [which kernel made this dump, vmcoreinfo note, readelf note unreadable, dump metadata]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# What the vmcoreinfo note tells you before you open the dump

## Summary
A kernel vmcore is an ELF file with an extra note, `VMCOREINFO`, written by the crashed kernel. It records the release string, page size and the values of the symbols and structure offsets that a reader needs, so a tool does not have to guess them from the debuginfo.

## Details
- `<VMCORE>` is the dump file; its name depends on the distro family.
- The note holds the release string, the page size, symbol values and offsets such as `task_struct` field positions.
- if a tool reports a field offset that does not exist in your debuginfo -> the dump and the debuginfo disagree; compare the release in the note with the installed debug package.
- Read the release with `crash --osrelease <VMCORE>`; whether `readelf -n` prints the note readably was not checked.
- The note describes the kernel that crashed. Symbols it lists are addresses in that kernel, not addresses to use after a reboot.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -n <VMCORE>` | unverified |
| all | `crash --osrelease <VMCORE>` | man |

## Pitfalls
- Do not edit or re-pack a vmcore to make a note readable; keep the original and work on a copy.

## Related
- read-kernel-release-from-vmcore: the same release and build-id, read with crash
- kdump-capture-chain: how the note gets into the file

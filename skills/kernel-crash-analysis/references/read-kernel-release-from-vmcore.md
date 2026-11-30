---
id: read-kernel-release-from-vmcore
title: Read the kernel release and build-id from a vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [which kernel produced this vmcore, crash says namelist mismatch, need the release string of a dump]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read the kernel release and build-id from a vmcore

## Summary
Before opening a vmcore, find which kernel produced it. The debug symbols must match that exact kernel, and crash can print the release and the build-id from the dump header without starting a session.

## Details
- `<VMCORE>` is the path of the dump file.
- if the release string equals the debuginfo package version -> the symbols match.
- if `--build-id` fails -> the crash build is older than 9.0.2 or the kernel is older than 5.9; compare release strings instead.
- Use this release as `<KVER>` when installing packages or naming a vmlinux.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | man |
| all | `crash --build-id <VMCORE>` | unverified |

## Pitfalls
- A dump from another host carries that host's release, which may not exist in the local repositories.

## Related
- symbols-must-match-the-dump: why the release alone is not enough
- debuginfo-package-per-family: installing the package for this release

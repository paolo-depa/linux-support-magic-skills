---
id: read-kernel-release-from-vmcore
title: Read the kernel release and build-id from a vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash, readelf]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [which kernel produced this vmcore, crash says namelist mismatch, need the release string of a dump, crash --build-id invalid option]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Read the kernel release and build-id from a vmcore

## Summary
Before opening a vmcore, find which kernel produced it. The debug symbols must match that exact kernel, and crash can print the release and the build-id from the dump header without starting a session.

## Details
- `<VMCORE>` is the path of the dump file.
- `--osrelease` works on kdump-format dumps; a file without vmcoreinfo prints `unknown` and exits non-zero.
- compare release and build-id of the dump with those of its vmlinux; an equal release alone is not proof of the same build.
- `<VMLINUX>` is the vmlinux file with debug data; `readelf -n <VMLINUX>` prints its `Build ID:`, which the dump's build-id must equal.
- `--build-id` needs crash 9.0.2 or newer and kernel 5.9 or newer; of the images checked, only AlmaLinux 10 accepted the option.
- if `--build-id` answers `invalid option` -> the crash build is older than 9.0.2.
- if `--build-id` prints `unknown` and exits non-zero -> the dump has no BUILD-ID field, as on the RHEL 8 kernel.
- use the release as `<KVER>` when installing packages or naming a vmlinux.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | man |
| all | `crash --build-id <VMCORE>` | unverified |
| all | `readelf -n <VMLINUX>` | unverified |

## Pitfalls
- A dump from another host carries that host's release, which may not exist in the local repositories.
- The SLES kernel package adds a build counter that the release string omits, so a package version cannot equal a release.

## Related
- symbols-must-match-the-dump: why the release alone is not enough
- debuginfo-package-per-family: installing the package for this release

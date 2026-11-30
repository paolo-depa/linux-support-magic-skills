---
id: symbols-must-match-the-dump
title: The debug symbols must match the dump exactly, release and build
topic: debug-artifacts
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash, drgn]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [namelist mismatch, symbols do not match the dump, crash opens then prints garbage, drgn missing debugging symbols]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# The debug symbols must match the dump exactly, release and build

## Summary
A vmcore is only readable with the vmlinux of the kernel that produced it: the same release and the same build. A near miss, such as the same version rebuilt by the distributor, produces wrong structure offsets and quietly wrong answers, not always an error.

## Details
- `<VMCORE>` is the dump. `<KVER>` is the release string printed by the crashed kernel.
- Read the release and build-id from the dump, then compare with the debug package version and build-id.
- if the release string differs by any character -> the symbols are wrong.
- if the release matches but the build-id differs -> the distributor rebuilt the kernel; the symbols are wrong.
- if the tool starts and then prints impossible values, such as a negative uptime -> suspect a symbol mismatch before suspecting the dump.
- if the dump came from another host -> install the exact package on the analysis host, or copy the vmlinux and modules beside the dump.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | man |
| all | `crash --build-id <VMCORE>` | unverified |
| rhel | `ls -l /usr/lib/debug/lib/modules/<KVER>/vmlinux` | man |
| sles | `ls -l /boot/vmlinux-<KVER>.gz` | man |
| debian | `ls -l /usr/lib/debug/boot/vmlinux-<KVER>` | man |

## Pitfalls
- A vmlinux of the same version but a different build opens without complaint and answers wrongly; always compare the build-id when it is available.
- `crash --build-id` needs a recent crash and a recent kernel; if the option is unknown, compare release strings and package versions instead.

## Related
- read-kernel-release-from-vmcore: reading release and build-id without a session
- debuginfo-package-per-family: getting the matching package
- crash-bootstrap-and-symbol-check: what a good session looks like

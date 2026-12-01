---
id: symbols-must-match-the-dump
title: The debug symbols must match the dump, release and build
topic: debug-artifacts
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash, drgn, readelf]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [namelist mismatch, symbols do not match the dump, kernel version inconsistency, drgn missing debugging symbols]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# The debug symbols must match the dump, release and build

## Summary
A vmcore needs the vmlinux of the kernel that produced it: same release, same build. crash compares the build banner at startup, but that check is text only, so compare build-ids too.

## Details
- `<VMCORE>` is the dump; `<KVER>` the kernel release; `<VMLINUX>` the debug kernel file.
- Compare the dump's release and build-id with the package and with `readelf -n <VMLINUX>`.
- if the release string differs by any character -> wrong symbols.
- if the release matches but the build-id differs -> a distributor rebuild; wrong symbols.
- if crash warns `kernel version inconsistency` or stops with `do not match` -> wrong symbols; do not continue.
- if the session shows an absurd uptime or a zero task count -> suspect the symbols (unverified; drgn not checked).
- if the dump came from another host -> install the exact package or copy the vmlinux and modules beside it.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | man |
| all | `crash --build-id <VMCORE>` | unverified |
| all | `readelf -n <VMLINUX>` | unverified |
| rhel | `ls -l /usr/lib/debug/lib/modules/<KVER>/vmlinux` | unverified |
| sles | `ls -l /usr/lib/debug/boot/vmlinux-<KVER>.debug` | unverified |
| debian | `ls -l /usr/lib/debug/boot/vmlinux-<KVER>` | unverified |

## Pitfalls
- On SLES the `/boot/vmlinux-<KVER>.gz` file has no DWARF; the symbols are in the `.debug` file from kernel-default-debuginfo.
- `crash --build-id` needs crash 9.0.2 or newer; RHEL 8 does not export the field.
- On Ubuntu the file is at the Debian path but its package comes from ddebs, not the main archive (repository steps not checked).

## Related
- read-kernel-release-from-vmcore: reading release and build-id without a session
- debuginfo-package-per-family: getting the matching package
- crash-bootstrap-and-symbol-check: what a good session looks like

---
id: crash-bootstrap-and-symbol-check
title: Open a vmcore in crash and confirm the symbols loaded
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [crash cannot open the dump, crash prompt, wrong kernel version in crash, namelist mismatch]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Open a vmcore in crash and confirm the symbols loaded

## Summary
crash reads the dump through a matching vmlinux and compares their build banners before printing a prompt. Read that banner before trusting any result.

## Details
- `<VMLINUX>` is the kernel file built with debug data (DWARF); crash also accepts it gzip or bzip2 compressed. `<VMCORE>` is the dump file.
- on SLES the file in `/boot` has no DWARF: install the kernel debuginfo package so crash finds the `.debug` file by debuglink, or pass that file as `<VMLINUX>`.
- crash compares the whole build banner at startup: release, builder, compiler, build number, build date.
- if only the banner text differs -> `WARNING: kernel version inconsistency between vmlinux and dumpfile`, and the session continues.
- if the banner is unreadable -> crash stops with `<VMLINUX> and <VMCORE> do not match!` and no prompt appears.
- if the path is wrong -> crash exits with a message, no prompt.
- if the session starts but commands fail with structure errors -> the symbols do not match the dump.
- `log` reads the kernel ring buffer from the dump, usually the reason for the crash; save it and read the tail.
- `sys` prints the panic string, the uptime and the version.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash <VMLINUX> <VMCORE>` | man |
| all | `crash> sys` | unverified |
| all | `crash> log` | unverified |
| all | `crash> quit` | unverified |

## Pitfalls
- `--build-id` needs crash 9.0.2 or newer and kernel 5.9 or newer; the RHEL 8 kernel exports no BUILD-ID field.
- A wrong build is usually flagged at startup; do not continue past the warning, because stacks from such a session cannot be trusted.

## Related
- symbols-must-match-the-dump: what a mismatch looks like
- crash-triage-first-commands: the order to run after the session opens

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
symptoms: [crash cannot open the dump, crash prompt, wrong kernel version in crash, crash says cannot determine kernel version]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Open a vmcore in crash and confirm the symbols loaded

## Summary
crash is a shell over the dump: it needs the dump and the matching vmlinux, and it proves it found both by printing a banner and a prompt. Read the banner before trusting a single result.

## Details
- `<VMLINUX>` is the uncompressed kernel image with DWARF; `<VMCORE>` is the dump file.
- if the path is wrong -> crash exits with a message and no prompt.
- if the banner shows a different release than `crash --osrelease` reported -> the vmlinux is the wrong build; stop.
- if the session starts but commands fail with structure errors -> the symbols do not match the dump.
- `log` reads the kernel ring buffer stored in the dump, usually the reason for the crash; save the output and read its tail.
- `sys` prints system and panic information, which is where the panic string and the uptime live.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash <VMLINUX> <VMCORE>` | man |
| all | `crash> sys` | unverified |
| all | `crash> log` | unverified |
| all | `crash> quit` | unverified |

## Pitfalls
- crash below 9.0.2 has no `--build-id`; on those versions compare the release string and the package version.
- `bt` on the wrong vmlinux can still print a plausible stack; the banner and the panic string are the cheap cross-checks.

## Related
- symbols-must-match-the-dump: what a mismatch looks like
- crash-triage-first-commands: the order to run after the session opens

---
id: vmcore-read-kernel-log
title: Read the kernel log stored inside a vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash, vmcore-dmesg]
artifacts: [vmcore, kernel-log]
symptoms: [dmesg from a vmcore, kernel log in the dump, last messages before the panic, crash log command]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the kernel log stored inside a vmcore

## Summary
A vmcore normally holds the kernel ring buffer as it was at the crash, including last lines that never reached disk. Print it first: it names the panic and what led up to it.

## Details
- `<VMCORE>` is the dump file; `<VMLINUX>` is the matching debug kernel file.
- `crash> log` prints the buffer in order. `log -T` converts stamps to dates and may be wrong; `log -t` drops stamps (newer record format only); `log -m` adds levels.
- `crash> log -s` prints text still in per-CPU safe buffers that was not flushed to the main buffer, and `log -a` prints unsent audit text. Whether a kernel has those buffers is not checked.
- `vmcore-dmesg <VMCORE>` writes the log to standard output, no session.
- `crash --log` is deprecated and does not work on kernel 5.10 or newer.
- if the dump is damaged -> `crash --minimal <VMLINUX> <VMCORE>` limits the session to a few commands including `log`.
- if `log` starts mid-boot -> the ring buffer may have wrapped before the crash.
- if the tail shows a panic then a stack -> read the lines before it with the first-error method.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> log` | unverified |
| all | `crash> log -t` | unverified |
| all | `crash> log -s` | unverified |
| all | `crash --minimal <VMLINUX> <VMCORE>` | man |
| all | `vmcore-dmesg <VMCORE>` | unverified |

## Pitfalls
- A stale `<VMLINUX>` gives a warning or no prompt; check that first.
- `vmcore-dmesg` availability per family is not checked.

## Related
- crash-bootstrap-and-symbol-check: open the session and confirm symbols
- kdump-capture-chain: how the dump and its companion files are written
- log-first-error-versus-cascade: reading the log once printed

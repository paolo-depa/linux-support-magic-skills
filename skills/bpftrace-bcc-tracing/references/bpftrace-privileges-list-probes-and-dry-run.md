---
id: bpftrace-privileges-list-probes-and-dry-run
title: bpftrace privileges, probe listing and the dry-run check
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [bpftrace]
artifacts: [kernel-log]
symptoms: [Missing CAP_DAC_READ_SEARCH capability, bpftrace will not run as a normal user, list probes before writing a program]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# bpftrace privileges, probe listing and the dry-run check

## Summary
An unprivileged `bpftrace` refuses to start and here also refused to list probes. List probe names first, then dry-run the program.

## Details
Evidence: one host, openSUSE Tumbleweed, kernel 7.3.5-1-default, bpftrace 0.27.0, uid 1000; not checked elsewhere.
- `<PROGRAM>`, `<COMMAND>`, `<PID>`: program text, child command, process ID.
- if the tool prints `ERROR: Missing CAP_DAC_READ_SEARCH capability, please run bpftrace as the root user.` -> it stopped before parsing; start it with that privilege.
- `-l '<SEARCH>'` lists probes; `-v` with `-l` adds argument names (host bpftrace(8)).
- `--dry-run` ends right after attaching all probes; it tests parse, load and attach, and needs the privilege.
- `-c '<COMMAND>'` runs a child with bpftrace's privileges, usually root.
- `--unsafe` allows calls such as `system()` with dangerous side effects; no example here uses it.

## Commands
CONFIRM WITH HUMAN: the `-e`, `-c`, `-p` and `--dry-run` rows attach probes and add event cost; whether `--info` loads a program is not checked.

| Family | Command | Verified |
| - | - | - |
| all | `bpftrace --info` | unverified |
| all | `bpftrace -l 'tracepoint:syscalls:sys_enter_openat'` | unverified |
| all | `bpftrace --dry-run -e '<PROGRAM>'` | unverified |
| all | `bpftrace -e '<PROGRAM>'` | unverified |
| all | `bpftrace -c '<COMMAND>' -e '<PROGRAM>'` | unverified |
| all | `bpftrace -p <PID> -e '<PROGRAM>'` | unverified |

## Pitfalls
- `-l` failed for uid 1000 with the same line; flags are bpftrace 0.27.0, packaging per family not checked.
- `--dry-run` is not syntax-only: it attaches probes.

## Related
- ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities: refused as root
- bpftrace-one-liners-vfs-read-openat-and-run-queue-wait: programs to dry-run
- ebpf-tracing-overhead-and-measure-before-use: probe cost
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: BCC tools also need root

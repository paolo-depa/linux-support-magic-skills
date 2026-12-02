---
id: bpftrace-one-liners-vfs-read-openat-and-run-queue-wait
title: bpftrace one-liners for vfs_read, openat and run-queue wait
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [bpftrace]
artifacts: [kernel-log]
symptoms: [histogram vfs_read latency with bpftrace, trace which files a process opens, run queue wait time one-liner]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# bpftrace one-liners for vfs_read, openat and run-queue wait

## Summary
Three program shapes for vfs_read latency, file opens and scheduler wait. None was run on a lab host: all rows are unverified, so test each with `--dry-run` first.

## Details
- Evidence: bpftrace 0.27.0 from one host (openSUSE Tumbleweed, kernel 7.3.5-1-default); the host bpftrace(8) does not document `hist()`, `delete()`, map syntax or `args->`.
- `<PID>` is the process ID to filter on.
- if `--dry-run` reports a parse or probe-name error (not the privilege line) -> the program or the name does not fit that kernel; list the name with `-l`.

## Commands
CONFIRM WITH HUMAN: every row, and a `--dry-run` of it, attaches probes to a live kernel and adds event cost.

| Family | Command | Verified |
| - | - | - |
| all | `bpftrace -e 'kprobe:vfs_read { @start[tid] = nsecs; } kretprobe:vfs_read /@start[tid]/ { @latency_us = hist((nsecs - @start[tid]) / 1000); delete(@start[tid]); }'` | unverified |
| all | `bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%-16s %s\n", comm, str(args->filename)); }'` | unverified |
| all | `bpftrace -e 'tracepoint:syscalls:sys_enter_openat /pid == <PID>/ { printf("%-16s %s\n", comm, str(args->filename)); }'` | unverified |
| all | `bpftrace -e 'tracepoint:sched:sched_wakeup { @ts[args->pid] = nsecs; } tracepoint:sched:sched_switch { if (@ts[args->next_pid]) { @wait_us = hist((nsecs - @ts[args->next_pid]) / 1000); delete(@ts[args->next_pid]); } }'` | unverified |

## Pitfalls
- The language reference is not on this host, so `hist()`, `args->`, map syntax and printf widths are unverified.
- Probe names differ by kernel; whether `vfs_read` and these tracepoints exist on a release is not checked, and the pid filter was not run.

## Related
- ebpf-tracing-overhead-and-measure-before-use: cost of these programs
- bpftrace-privileges-list-probes-and-dry-run: who may start them
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: ready-made tools with documented flags

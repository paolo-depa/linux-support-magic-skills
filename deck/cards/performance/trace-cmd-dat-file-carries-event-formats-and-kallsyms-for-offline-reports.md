---
id: trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports
title: A trace.dat carries its own formats for offline reports
topic: performance
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [trace-cmd]
artifacts: [live]
symptoms: [trace.dat from another host, events undecoded, file version 7]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# A trace.dat carries its own formats for offline reports

## Summary
A trace.dat stores event formats, the function map, `trace_printk()` strings and process names, so another host decodes it with a compatible trace-cmd.

## Details
- Version 7: magic `0x17 0x08 0x44`, an endianness byte, a compression header, options UNAME, VERSION, PROCMAPS, sections for formats, kallsyms, printk, cmdlines.
- `-o <FILE>` names the file; `--file-version 6` or `7` at every tag 3.0 to 3.4 (record man page); `extract` builds one from the buffer after `start` and `stop`.
- `dump` shows metadata: `--all`, `--events`, `--kallsyms`, `--printk`, `--cmd-lines`.
- `report -i <FILE>` reads it; plugins register handlers that print events and `-N` loads none.
- The file holds a `uname()` system string, PID-to-process-name pairs and, with PROCMAPS, mapped library paths: keep it private.
- if events show raw numbers where a decoded line is expected -> a plugin handler may be missing on the reader; compare with `-N`.

## Commands
CONFIRM WITH HUMAN: `record` starts tracing and writes a file; with no command it records until Ctrl-C.

| Family | Command | Verified |
| - | - | - |
| all | `trace-cmd record -e sched_switch -o <FILE>` | unverified |
| all | `trace-cmd dump --all <FILE>` | unverified |
| all | `trace-cmd report -i <FILE>` | unverified |
| all | `trace-cmd report -N -i <FILE>` | unverified |

## Pitfalls
- `--file-version`, `--compression` absent at tag 2.9.5; Debian: 3.1.6-1 bookworm, 3.3.1-1 trixie; others not checked.
- The v7 format page lists no user-symbol section; whether report uses PROCMAPS to resolve user addresses is not checked.

## Related
- blktrace-blkparse-btt-queue-versus-device-latency: another tracer
- bpftrace-privileges-list-probes-and-dry-run: live probes
- perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources: offline file from another host
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality: the stored kallsyms

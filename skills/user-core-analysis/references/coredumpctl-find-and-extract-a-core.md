---
id: coredumpctl-find-and-extract-a-core
title: Find, inspect and extract a core with coredumpctl
topic: process-core
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [coredumpctl, systemd-coredump]
artifacts: [core]
symptoms: [coredumpctl list empty, find core by pid, extract core to a file, core file already deleted]
verified: unverified
risk: intrusive
updated: 2026-12-01
lab_record: [20261211-4079bf65, 20261211-8d376dde, 20261211-e7c1aa4e]
---

# Find, inspect and extract a core with coredumpctl

## Summary
Where systemd-coredump handles crashes, `coredumpctl` lists, describes and extracts its recorded cores. `list` is the default; `info`, `dump` and `debug` take matches. `list` and `info` work without the core file; `dump` and `debug` need it.

## Details
- `list` header on systemd 262: TIME PID UID GID SIG COREFILE EXE SIZE.
- COREFILE: `none` (not stored), `-` (not available), `present`, `journal`, `truncated`, `error` (access), `missing` (removed: nothing to extract).
- Match by `<PID>` from `list`: COMM (no slash), EXE (has a slash) or `NAME=value`; no match exits non-zero.
- `dump` writes the core to stdout or to `-o <FILE>`: the path; `debug` starts gdb by default.
- With several matches the man page says `dump` and `debug` take the last, `--help` the first (systemd 262): unsettled; use a unique `<PID>`.
- Default: file under `/var/lib/systemd/coredump/`, compressed, plus a journal entry.
- `coredump.conf` `[Coredump]`: `Storage=` (none/external/journal), `Compress=` (default yes), size caps `ProcessSizeMax=`, `ExternalSizeMax=`.
- tmpfiles removes files after a few days; `MaxUse=`/`KeepFree=` cap disk; journal entries expire separately.
- if `list` is empty after a crash -> check core_pattern and the handler (per-family handlers unchecked).

## Commands

CONFIRM WITH HUMAN: the `dump -o` row writes a full core, an image of process memory that may hold secrets, to `<FILE>`; confirm space and location.

| Family | Command | Verified |
| - | - | - |
| all | `coredumpctl list` | lab |
| all | `coredumpctl info <PID>` | unverified |
| all | `coredumpctl debug <PID>` | unverified |
| all | `coredumpctl dump -o <FILE> <PID>` | unverified |

## Pitfalls
- Defaults from systemd 262; releases not checked.
- A plain file pattern leaves a file, not an entry.

## Related
- core-dump-gates-rlimit-and-core-pattern: pattern routing
- core-file-not-written-checklist: the handler got nothing

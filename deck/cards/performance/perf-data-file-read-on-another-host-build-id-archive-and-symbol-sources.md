---
id: perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources
title: Read a perf.data on another host
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [perf]
artifacts: [live, binary, debuginfo]
symptoms: [perf.data elsewhere, raw addresses, build-id missing]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Read a perf.data on another host

## Summary
A perf.data holds samples, a header with host name and os release, and build-ids. Names need a file of that build-id or a kernel source.

## Details
- `perf record` keeps each program in `$HOME/.debug` unless `-N`; `--buildid-dir <DIR>`: cache folder, beats the config key (perf 7.3.6). `perf archive` packs from that cache.
- `perf archive <DATA>`, where `<DATA>` is the perf.data file, packs the files named by `perf buildid-list -i <DATA> --with-hits` into `<DATA>.tar.bz2`; `--unpack` fills `~/.debug`, or unpack by hand with `--buildid-dir <DIR>`.
- `buildid-cache -a <FILE>`, where `<FILE>` is a binary or library, adds the file to the cache; use a copy with symbols and the same build-id. `--symfs`, `-k <vmlinux>` and `--kallsyms` name symbols; `-f` skips the ownership check.
- if report prints `[.] 0x...` -> no cached copy and no binary of that build-id; a stripped copy may give no names either (not checked).

## Commands
CONFIRM WITH HUMAN: `perf archive` and `buildid-cache -a` write files with host and process data.

| Family | Command | Verified |
| - | - | - |
| all | `perf archive <DATA>` | unverified |
| all | `perf --buildid-dir <DIR> report -i <DATA> --stdio` | unverified |
| all | `perf buildid-cache -a <FILE>` | unverified |

## Pitfalls
- Docs read at v4.18 to v6.12: `--buildid-mmap` absent at v4.18; from v5.14 it puts build-ids in mmap2 events and disables the cache; `--buildid-all`, `--symfs`, `--header-only` at all. 7.3.6 doc: `--buildid-mmap` is the default. 7.3.6 source: default on, header build-id table off, cache still updated (read, not run).
- `perf-archive`: `--all`, `--unpack` v6.8, v6.12; `--exclude-buildids` 7.3.6. Debian: `linux-perf`; others unchecked.

## Related
- build-id-links-binary-core-and-debug-file: the concept
- perf-c2c-record-and-report-shared-cache-lines: c2c sampling
- trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports: offline file from another host
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality: --kallsyms names

---
id: conntrack-count-max-and-stat-counters-live-read
title: Read conntrack count, max and stat counters live
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [conntrack]
artifacts: [live]
symptoms: [nf_conntrack_count near max, conntrack drop counter, search_restart high]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Read conntrack count, max and stat counters live

## Summary
Compare the table count with its maximum and read the per-CPU statistics before sizing it.

## Details
- `nf_conntrack_count`, `nf_conntrack_max` and `nf_conntrack_buckets` sit under `/proc/sys/net/netfilter`; all read as integers on one host (openSUSE Tumbleweed, kernel 7.3.5), other kernels not checked.
- if count reaches max -> the table-full line and sizing of another card apply.
- `/proc/net/stat/nf_conntrack` prints a header and one hexadecimal row per CPU; header names `entries`, `drop`, `early_drop`, `insert_failed`, `search_restart` (one host).
- `drop` is incremented at 3 to 6 places in the conntrack core per cached tag, so `drop > 0` alone does not prove a full table.
- `search_restart` counts a walk that ended on the wrong end marker; reading it as too few buckets is not supported by the cached code.
- `conntrack -S` is said to print these counters per CPU; no page or binary here, so `unverified`.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/net/netfilter/nf_conntrack_count /proc/sys/net/netfilter/nf_conntrack_max` | unverified |
| all | `head -2 /proc/net/stat/nf_conntrack` | unverified |
| all | `conntrack -S` | unverified |

## Pitfalls
- Evidence: one host (openSUSE Tumbleweed, kernel 7.3.5); header words and column order are its own; other kernels not checked.
- A write to `nf_conntrack_buckets` and `conntrack -S` output are not checked.

## Related
- nf-conntrack-table-full-and-tcp-memory-lines: the table-full line and sizing

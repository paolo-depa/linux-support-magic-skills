---
id: nf-conntrack-table-full-and-tcp-memory-lines
title: Read a connection tracking table full line and TCP memory pressure
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, ss]
artifacts: [kernel-log]
symptoms: [nf_conntrack: table full dropping packet, TCP: out of memory, table full dropping packet]
verified: unverified
risk: read-only
updated: 2026-12-15
---

# Read a connection tracking table full line and TCP memory pressure

## Summary
`nf_conntrack: table full, dropping packet` means a new flow arrived while the table held its maximum entries and a short eviction pass freed nothing, so the packet was dropped. TCP socket memory limits are a separate event; their line is formatted in `tcp_check_oom` in `net/ipv4/tcp.c`.

## Details
- the allocator counts the entry, compares the count with the table maximum and, if over, tries the eviction pass; the line prints when it frees nothing (`nf_conntrack_core.c`, same text at all seven tags).
- the eviction pass looks at 8 neighbouring hash buckets (`NF_CT_EVICTION_RANGE`, read at v4.18, v5.14, v5.15, v6.12).
- if the line appears in bursts at a high new-flow rate -> the table is full for that traffic; established connections keep their entries and only new flows fail.
- the line is rate limited, so missing repeats do not mean the drops stopped.
- `tcp_out_of_memory()` in `include/net/tcp.h` tests write memory above `SOCK_MIN_SNDBUF` and charged memory above the protocol limit (index 2); present at v4.18 to v6.8, absent at v6.12; the line it feeds is formatted in `net/ipv4/tcp.c`.
- `TCP: out of memory -- consider tuning tcp_mem` is formatted in `tcp_check_oom` in `net/ipv4/tcp.c`; read socket memory with `ss -m -t` (`-m` shows socket memory usage).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "nf_conntrack"` | unverified |
| all | `ss -m -t` | unverified |
| all | `ss -s` | unverified |

## Pitfalls
- With no bucket count given at load, the table size follows RAM. At v4.18 and v5.14 (RHEL 8, RHEL 9) buckets are set to 16384 above 1 GiB and 65536 above 4 GiB, maximum 4 times the buckets; at v5.15 to v6.12 they are 65536 and 262144 (the 262144 only on 64-bit), maximum 1 times. A bucket count given at load keeps the factor at 8.

## Related
- log-gaps-from-rate-limits-and-ring-wrap: a rate-limited line missing
- log-counting-and-deduplicating-messages: counting repeats

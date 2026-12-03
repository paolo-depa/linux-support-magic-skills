---
id: rp-filter-values-and-reverse-path-counter-live-read
title: Read rp_filter and the reverse-path counter on a live host
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [cat, nstat, ip]
artifacts: [live]
symptoms: [rp_filter value, TcpExtIPReversePathFilter]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Read rp_filter and the reverse-path counter on a live host

## Summary
A reverse-path refusal can drop a packet. This card reads the live `rp_filter` files and an `nstat` counter; nothing is changed.

## Details
- `/proc/sys/net/ipv4/conf` has a folder per scope: `all`, `default`, each interface; each has an `rp_filter` file with one integer (one host: openSUSE Tumbleweed, kernel 7.3.5).
- there `all` and `default` differed; family defaults are not checked, the target host's value counts.
- which of `all` and the interface value wins is not checked: read all three and report them.
- `<DEV>` is an interface; `<SRC>`, `<DST>` are the flow's addresses.
- `nstat` lists `TcpExtIPReversePathFilter` on that host. No cached kernel file shows its increment site (7 tags): a rise is a hint.
- `nstat` prints increments since its previous use; `-a` prints absolute values, `-s` leaves the history unchanged, `-z` adds zero counters.
- if the counter rises while the flow fails -> read the Related card; loose mode is a policy change: ask the owner.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/net/ipv4/conf/all/rp_filter /proc/sys/net/ipv4/conf/default/rp_filter /proc/sys/net/ipv4/conf/<DEV>/rp_filter` | unverified |
| all | `nstat -asz TcpExtIPReversePathFilter` | unverified |
| all | `ip route get <DST> from <SRC> iif <DEV>` | unverified |

## Pitfalls
- one test of `from` with `iif lo` returned `Invalid argument`; no output is shown.

## Related
- martian-source-and-reverse-path-drops: kernel logic, strict and loose modes, the log line

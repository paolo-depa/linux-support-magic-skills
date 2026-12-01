---
id: martian-source-and-reverse-path-drops
title: Martian source lines and reverse-path filter drops
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, cat]
artifacts: [kernel-log]
symptoms: [martian source, rp_filter, reverse path filter drop]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Martian source lines and reverse-path filter drops

## Summary
A martian source line reports a packet whose source address failed the kernel's source validation, so the packet is dropped. The validation is in `net/ipv4/fib_frontend.c`; the message text, its logging switch and the caller that logs it are not in the cached tree.

## Details
- fast path (same at all seven tags): with the filter off, no custom local routes or rules, and no route-classid users, no route lookup is done. Only a source that is one of this host's own addresses is refused, unless `accept_local` is set.
- full check, when the filter is on or the fast path does not apply: the arriving source is looked up as a destination. No route -> refused if a filter is set, accepted if not.
- `rp_filter` 1 also refuses when the reverse route leaves through a different interface than the packet arrived on.
- `rp_filter` 2 accepts as long as a route to the source exists, even through another interface.
- on the full check a non-unicast reverse route is refused whatever the filter value, unless it is a local route and `accept_local` is set.
- a packet carrying an IPsec secpath is validated with the filter value forced to 0, so strict and loose filtering do not apply to it.
- which of `conf/all` and the per-interface setting wins is not in the cached tree; read both, do not infer the rule.
- `<DEV>` is an interface name.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "martian source"` | unverified |
| all | `cat /proc/sys/net/ipv4/conf/all/rp_filter /proc/sys/net/ipv4/conf/<DEV>/rp_filter` | unverified |

## Pitfalls
- no cached file formats the `martian source` line; the words appear only in a comment of `fib_frontend.c` at v6.1 and later, so the text is unverified.
- a filter refusal and a non-unicast or local-address refusal return different codes (`-EXDEV`, `-EINVAL`); what the caller does with each is not cached.

## Related
- nf-conntrack-table-full-and-tcp-memory-lines: another drop line
- log-line-triage-by-context: whether a repeat matters

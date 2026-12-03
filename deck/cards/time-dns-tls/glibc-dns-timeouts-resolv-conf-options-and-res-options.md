---
id: glibc-dns-timeouts-resolv-conf-options-and-res-options
title: glibc DNS timeouts, resolv.conf options and RES_OPTIONS
topic: time-dns-tls
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [dig, getent]
artifacts: [kernel-log]
symptoms: [DNS lookup pauses about 5 seconds, A and AAAA time out, single-request-reopen]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# glibc DNS timeouts, resolv.conf options and RES_OPTIONS

## Summary
The resolver waits `timeout` seconds for a server and sends a query up to `attempts` times; `single-request` and `single-request-reopen` change the A and AAAA queries.

## Details
- resolv.conf(5): `timeout` defaults to 5 seconds and is capped at 30; `attempts` defaults to 2 and is capped at 5.
- glibc performs IPv4 and IPv6 lookups in parallel since glibc 2.9; `single-request` makes them sequential at some cost in speed (resolv.conf(5)).
- `single-request-reopen`: the resolver uses one socket for A and AAAA; some hardware sends only one reply, and the option then closes the socket and opens a new one before the second request (resolv.conf(5)).
- Up to 3 servers (MAXNS) are tried in order; a timeout moves to the next (resolv.conf(5)).
- `RES_OPTIONS` amends the options for one process without editing the file (resolv.conf(5)).
- `<NAME>` is the name to resolve.
- On this host the file is generated and warns against manual edits; per family not checked.

## Commands

CONFIRM WITH HUMAN: an `options` line in `/etc/resolv.conf` changes resolution for every process on the host, and a generated file may be overwritten.

| Family | Command | Verified |
| - | - | - |
| all | `dig +timeout=2 <NAME>` | unverified |
| all | `RES_OPTIONS="single-request-reopen" getent ahosts <NAME>` | unverified |
| all | `printf '%s\n' 'options single-request-reopen' >> /etc/resolv.conf` | unverified |

## Pitfalls
- `timeout` is per server, not the total for a call (resolv.conf(5)).
- `dig` has its own query timeout, 5 seconds by default.
- Resolver values are silently capped.

## Related
- dns-lookup-path-nsswitch-hosts-getent-versus-dig: which file decides the lookup path
- slow-user-lookup-nss-order-getent-and-pam-leg: a slow lookup that is a user name

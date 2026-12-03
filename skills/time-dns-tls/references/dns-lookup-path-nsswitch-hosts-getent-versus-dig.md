---
id: dns-lookup-path-nsswitch-hosts-getent-versus-dig
title: nsswitch hosts line and getent versus dig
topic: time-dns-tls
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [getent, dig]
artifacts: [kernel-log]
symptoms: [getent finds a name but dig does not, /etc/hosts ignored, nsswitch hosts order]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# nsswitch hosts line and getent versus dig

## Summary
`getent` asks the services on the `hosts:` line of `/etc/nsswitch.conf`; `dig` asks the DNS servers in `/etc/resolv.conf`, so a name can resolve in one and not the other.

## Details
- nsswitch.conf(5): the `hosts` line lists services, queried in the order written until a result is found; `dns` is an extra service allowed for `hosts`.
- `getent ahosts <NAME>` passes the name to `getaddrinfo(3)` with `AF_UNSPEC` and prints every returned socket address; `getent` exits 2 when a key is not found (getent(1)).
- if `getent ahosts` prints rows but `dig` prints nothing -> the answer may come from another `hosts` source (`files` reads `/etc/hosts`, nsswitch.conf(5)) or from the search list; retry `dig +search <NAME>`.
- `dig` tries the servers in `/etc/resolv.conf` unless a server is given; its page does not mention `nsswitch.conf` (dig(1)).
- `search` tries a name with fewer than `ndots` dots (default 1) against each component in turn until a match (resolv.conf(5)); `dig +search` uses that list, plain `dig` does not (dig(1)).
- A local stub may sit in between; whether one does is not checked.
- `<NAME>` is the name to look up.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `getent ahosts <NAME>` | unverified |
| all | `getent hosts <NAME>` | unverified |
| all | `dig <NAME>` | unverified |
| all | `dig +search <NAME>` | unverified |

## Pitfalls
- `getent hosts` uses `gethostbyname2` or `gethostbyaddr`; `ahosts` uses `getaddrinfo`, so the rows can differ (getent(1)).
- The `dig` page names only `/etc/resolv.conf`, not `/etc/hosts`.
- An action such as `[NOTFOUND=return]` can change what is asked next (nsswitch.conf(5)).

## Related
- glibc-dns-timeouts-resolv-conf-options-and-res-options: resolver options and timeouts
- slow-user-lookup-nss-order-getent-and-pam-leg: the same order for `passwd`

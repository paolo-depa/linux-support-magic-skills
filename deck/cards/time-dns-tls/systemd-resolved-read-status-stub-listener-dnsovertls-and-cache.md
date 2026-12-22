---
id: systemd-resolved-read-status-stub-listener-dnsovertls-and-cache
title: systemd-resolved - status, stub listener, DNSOverTLS and cache
topic: time-dns-tls
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [resolvectl, systemctl, systemd-analyze, journalctl, ss]
tool: resolvectl
artifacts: [live]
symptoms: [resolvectl status, 127.0.0.53, DNSOverTLS, Using degraded feature set]
verified: unverified
risk: read-only
updated: 2026-12-22
---

# systemd-resolved - status, stub listener, DNSOverTLS and cache

## Summary
systemd-resolved is a local resolver with a stub listener and a cache; whether `getent` and `dig` reach it depends on the `/etc/resolv.conf` mode and the `hosts:` line. This card reads state only.

## Details
- Access: D-Bus, Varlink, glibc `nss-resolve`; stub on `127.0.0.53` and `127.0.0.54`, port 53, `.54` a proxy only.
- `resolv.conf mode` in `resolvectl status`: `stub` -> the file lists `127.0.0.53` only, `uplink` -> all upstream servers, stub bypassed; also `static`, `foreign`, `missing`.
- `Protocols`: `-DNSOverTLS` plain, `opportunistic` may fall back to plain, `+DNSOverTLS` fails on a server without it.
- Defaults (252, 257): `Cache=yes`; `CacheFromLocalhost=no`, so a `127.0.0.1` answer is not cached.
- Journal `Using degraded feature set` -> a server's feature level was lowered after failed probes.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `systemctl is-active systemd-resolved` | unverified |
| all | `readlink -f /etc/resolv.conf` | unverified |
| all | `resolvectl status` | unverified |
| all | `resolvectl statistics` | unverified |
| all | `systemd-analyze cat-config systemd/resolved.conf` | unverified |
| all | `ss -lntu` | unverified |
| all | `journalctl -u systemd-resolved -b --no-pager` | unverified |

## Pitfalls
- `resolvectl monitor` from systemd 252, `show-cache` 254, `show-server-state` 255; 249: `status`, `statistics`.
- The `127.0.0.54` stub is documented from the 250 page; 249 names `127.0.0.53` only.
- 252 status fields end with a colon, 257 without.
- No `ndots`, no `$RES_OPTIONS`; `SIGUSR1` dumps the caches to the journal.
- Package and shipped default per family not checked.

## Related
- dns-lookup-path-nsswitch-hosts-getent-versus-dig: hosts line
- glibc-dns-timeouts-resolv-conf-options-and-res-options: options
- crypto-policy-show-check-and-openssl-handshake-probe: TLS probe
- log-journalctl-filter-flags: `-u` and `-b`

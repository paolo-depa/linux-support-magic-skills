---
id: link-state-lines-from-bonding-and-ipv6-core
title: Link state change lines from bonding and from IPv6 core
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, ip]
artifacts: [kernel-log]
symptoms: [link status definitely down, now running without any active interface, link becomes ready, NIC Link is Down]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Link state change lines from bonding and from IPv6 core

## Summary
The bonding driver reports each slave's link; IPv6 core reports when an interface becomes usable. NIC driver text such as `NIC Link is Down` is not in the cached tree.

## Details
- `link status definitely up` with speed and duplex -> bonding marked a slave usable; the ARP monitor prints it without speed.
- `link status definitely down, disabling slave` -> bonding disabled a slave whose link check failed.
- `link status down for` ... `disabling it in` N ms -> a down delay started; printed only when the delay is non-zero, and `link status up again after` ends it, so a shorter flap is not marked down.
- `now running without any active interface!` -> no slave is usable; the bond has no carrier.
- `<DEV>: link becomes ready` -> a not-yet-ready device became ready on a link change (`<DEV>` is the interface name); a bring-up with carrier already present prints nothing; enslaved devices are skipped.
- driver text such as `eth0: NIC Link is Up` -> read the state: `ip -s -s link show <DEV>` shows flags, state and a `carrier` column in the TX row (meaning unchecked).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "<DEV>"` | unverified |
| all | `ip -s -s link show <DEV>` | unverified |

## Pitfalls
- v4.18 (RHEL 8 base) keeps the slave name in the text: `link status definitely up for interface %s, %u Mbps %s duplex` and `link status definitely down for interface %s, disabling it`. From v5.14 (RHEL 9 base) the name is in an uncached prefix helper: `link status definitely up, %u Mbps %s duplex` and `link status definitely down, disabling slave`.
- `ADDRCONF(NETDEV_CHANGE): %s: link becomes ready` is pr_info up to v6.4 and pr_debug at v6.8 and v6.12, so it is absent by default there; `ADDRCONF(NETDEV_UP): %s: link is not ready` is pr_info only at v4.18.

## Related
- netdev-watchdog-tx-queue-timeout: queue stalls that a link event can cause
- log-line-triage-by-context: whether a line matters

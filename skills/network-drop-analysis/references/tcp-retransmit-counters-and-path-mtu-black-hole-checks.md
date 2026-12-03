---
id: tcp-retransmit-counters-and-path-mtu-black-hole-checks
title: TCP retransmit counters and path-MTU checks, live
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nstat, ss, ping, tracepath, cat]
artifacts: [live]
symptoms: [tcp retransmits, TcpRetransSegs, path mtu black hole]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# TCP retransmit counters and path-MTU checks, live

## Summary
Resent TCP segments and a path-MTU fault both show as stalls. This card reads counters, socket fields and probing settings. `<TARGET>` is a host you may probe; `ping` and `tracepath` send packets to it.

## Details
- one host (openSUSE Tumbleweed, kernel 7.3.5) lists `TcpRetransSegs` and `TcpExtTCPTimeouts` in `nstat`. It prints increments since its previous use; `-a` prints absolute values, `-z` adds zero counters.
- `ss -i` shows internal TCP information per socket, `-t` limits to TCP. There `ss -tin` printed `rto:`, `rtt:`, `cwnd:`, `mss:`, `pmtu:`, `retrans:`.
- `ss -o` timer is `timer:(<timer_name>,<expire_time>,<retrans>)`; `<retrans>` is how many retransmissions occurred.
- `ping -M do` sets the DF flag, subject to kernel PMTU checks; `-s <SIZE>` sets data bytes (page default 56). The page gives no IP header size: no size rule.
- `tracepath` traces the path and discovers the MTU along it.
- `tcp(7)`: `tcp_mtu_probing` 0 disabled, 1 enabled on a detected ICMP black hole, 2 always, starting at `tcp_base_mss`. Page defaults 0 and 512; that host read 0 and 1024: read the target. Setting either is not done here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nstat -az TcpRetransSegs TcpExtTCPTimeouts` | unverified |
| all | `ss -tino` | unverified |
| all | `ping -M do -s <SIZE> -c 3 <TARGET>` | unverified |
| all | `tracepath <TARGET>` | unverified |
| all | `cat /proc/sys/net/ipv4/tcp_mtu_probing /proc/sys/net/ipv4/tcp_base_mss` | unverified |

## Related
- nic-drops-ip-link-ethtool-statistics-and-ring-size: rule out local NIC drops before blaming the path
- perf-kfree-skb-tracing-drop-reasons-and-dropwatch: trace where this host drops packets, if drops are suspected

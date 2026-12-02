---
id: iperf3-server-and-client-throughput-run
title: Run an iperf3 server and client throughput test
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [iperf3]
artifacts: [kernel-log]
symptoms: [network throughput between two hosts, iperf3 port 5201 refused, which flag reverses direction]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Run an iperf3 server and client throughput test

## Summary
iperf3 measures throughput between two hosts: one runs a server, another a client, and both print the rate they saw. The client sends by default.

## Details
- `<SERVER>` server host, `<PORT>` TCP port, `<N>` a number: seconds for `-t` `-O` `-i`, a stream count for `-P`, a bit rate for `-b`.
- the server listens on TCP 5201 by default; `-p <PORT>` must match on both ends, `-1` handles one client then exits, `-D` backgrounds the server (host iperf3(1), 3.22).
- client: `-t <N>` duration (default 10 s), `-P <N>` streams, `-R` server sends, `-u` UDP, `-b <N>` bitrate (default 1 Mbit/s UDP, unlimited TCP), `-O <N>` runs a pre-test of N s and omits its statistics (same page).
- general: `-i <N>` report interval (default 1 s), `-J` JSON output.
- each end prints at least one line per interval from its own view; the closing summaries are tagged by sender and receiver (same page).
- usual practice: test both directions with `-R` before judging a link.
- evidence: iperf3(1) only, iperf 3.22, not run; other families, releases and versions not checked.

## Commands
CONFIRM WITH HUMAN: `iperf3 -s` opens a listening TCP port on this host that accepts iperf3 clients.
CONFIRM WITH HUMAN: `iperf3 -c` sends test traffic to another host and loads its network for the whole test.

| Family | Command | Verified |
| - | - | - |
| all | `iperf3 -s -1` | unverified |
| all | `iperf3 -c <SERVER> -t <N>` | unverified |
| all | `iperf3 -c <SERVER> -R -P <N> -t <N> -J` | unverified |

## Pitfalls
- `-t`, `-n` and `-k` are mutually exclusive (host page).
- `-F` reads or writes a file, is unavailable with `--udp` (host page) and is left out because it touches storage.
- loopback is not checked here.

## Related
- benchmark-method-baseline-repeat-and-tool-limits: repeated runs and warm-up
- sar-block-device-paging-and-network-reports: network counters during a run

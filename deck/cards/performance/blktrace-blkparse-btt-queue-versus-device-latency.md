---
id: blktrace-blkparse-btt-queue-versus-device-latency
title: Split block I/O latency into Q2D and D2C with blktrace and btt
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [blktrace, blkparse, btt]
artifacts: [live]
symptoms: [high await in iostat, btt Q2D D2C]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Split block I/O latency into Q2D and D2C with blktrace and btt

## Summary
`blktrace` records block-layer events, `blkparse` writes a binary file, `btt` analyses it. Q2D and D2C are spans between event letters; reading them as queue time and device time is this card's inference.

## Details
- `blkparse(1)` actions: Q queued (intent to queue), D issued (sent to the driver), C complete (issued request finished).
- `btt -z` writes per-I/O Q2D latencies, `-l` per-I/O D2C latencies; the argument is an output name base. btt(1) gives no threshold or cause.
- `<DEV>` is the block device, `<SEC>` the run time, `<BASE>` the trace base name (default `<device>.blktrace.<cpu>`), `<BIN>` and `<QP>` and `<DP>` names you choose.
- `blktrace` runs until stopped unless `-w` is given; it reads debugfs (default `/sys/kernel/debug`). `blkparse -d` writes binary, `-O` drops text.

## Commands
CONFIRM WITH HUMAN: `blktrace` needs debugfs (root-only on the checked host), loads the device (cost not documented) and writes files; `blkparse` and `btt` write files too.

| Family | Command | Verified |
| - | - | - |
| all | `blktrace -d <DEV> -w <SEC>` | unverified |
| all | `blkparse -i <BASE> -d <BIN> -O` | unverified |
| all | `btt -i <BIN> -z <QP> -l <DP>` | unverified |

## Pitfalls
- btt(1) names two inputs: the description says binary data from `blkparse`, the `-i` text a trace file produced by `blktrace`. Which one btt accepts: not checked.
- Evidence is man pages and one host; other families: not checked.

## Related
- iostat-extended-columns-and-first-report: the `await` to explain
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: latency histograms per block device without a trace file
- block-io-error-line-fields: failed-request lines to check beside the slow requests

---
id: benchmark-method-baseline-repeat-and-tool-limits
title: Benchmark a change with a baseline, repeats and the tool's own limits
topic: performance
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [iperf3, stress-ng, sysbench, fio]
artifacts: [kernel-log]
symptoms: [benchmark before and after a change, is stress-ng a benchmark, results from two hosts]
verified: none
risk: read-only
updated: 2026-12-02
---

# Benchmark a change with a baseline, repeats and the tool's own limits

## Summary
Usual practice: a benchmark answers a question only when the same test runs the same way before and after a change. stress-ng's own page says it is not a precise benchmark.

## Details
- `iperf3` moves data between two hosts; `sysbench` runs CPU, memory or file I/O tests; `stress-ng` applies load; `fio` is the storage tool of this group and is not installed here, so no fio flag appears.
- usual practice, from no page: take a baseline, repeat it unchanged, change one setting at a time; repeat each test and compare the spread; record tool version, kernel and host.
- `iperf3 -O` takes a number of seconds for a pre-test whose statistics are left out, which host iperf3(1) ties to TCP slow start; it is the only warm-up the local pages name.
- host stress-ng(1) 0.22.01: it was never intended as a precise benchmark suite, and bogo operations are not a reliable metric of performance or throughput.
- usual practice: a load test changes the system under test, so read each tool card's risk and confirm lines.
- evidence: one host (openSUSE Tumbleweed, iperf 3.22, stress-ng 0.22.01, sysbench 1.0.20); other families, releases and versions are not checked.

## Pitfalls
- usual practice: a number without tool version, kernel and host cannot be compared.
- bogo operations are a count of stressor iterations; host stress-ng(1) says do not use them as a reliable throughput measure.
- usual practice: a run that changed another setting too answers no question.

## Related
- iperf3-server-and-client-throughput-run: the network test
- stress-ng-load-generation-and-safety-limits: the load tool's risks
- sysbench-cpu-memory-and-fileio-runs: the CPU and file tests
- use-method-run-queue-and-saturation: live counters while load runs
- vmstat-columns-and-first-sample: its first report is an average since boot

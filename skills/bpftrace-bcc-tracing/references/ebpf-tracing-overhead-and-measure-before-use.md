---
id: ebpf-tracing-overhead-and-measure-before-use
title: eBPF tracing overhead and why to measure before use
topic: performance
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [bpftrace, biolatency, ext4slower, runqlat, strace]
artifacts: [kernel-log]
symptoms: [tracing overhead on a production server, zero overhead tracing claim, tracing slows the host, which trace tool gets expensive at high event rates]
verified: none
risk: read-only
updated: 2026-12-02
---

# eBPF tracing overhead and why to measure before use

## Summary
A probe runs once per event, so its cost grows with the event rate. The BCC pages say to quantify that cost before use, and none promises zero overhead.

## Details
Evidence: bcc-tools 0.37.0 pages, perf_event_open(2), strace(1); one host, kernel 7.3.5-1-default; families, releases and package names not checked.
- if a tool traces scheduler functions (runqlat) or ext4 file operations including cached reads and writes (ext4slower) -> event frequency can make the overhead significant, for ext4slower even when it prints no slow event (bcc 0.37.0 pages).
- the runqlat and ext4slower pages also call their instrumentation low-overhead per event, and still ask for a measurement.
- biolatency says the overhead should be negligible for most storage rates below 10k IOPS and asks for a test above; the page's statement, not a figure measured here.
- `perf_event_max_sample_rate` too high can impact the machine and potentially lock it up; the documented default is 100000 samples per second (host perf_event_open(2)).
- `strace` says a traced process runs more slowly and names `--seccomp-bpf` as a mitigation, which does not apply to `-p` (host strace(1)).
- "zero overhead" has no source here: the host bpftrace(8) page has no overhead statement, so bpftrace's own cost is not checked.
- usual practice, not measured here, and only after a human approves attaching a probe: compare a short window with and without it on a comparable workload.

## Pitfalls
- A quiet host says little: an idle test does not bound the cost at peak.
- No percentage and no load limit is checked here, so neither is given.

## Related
- bpftrace-one-liners-vfs-read-openat-and-run-queue-wait: programs this covers
- bpftrace-privileges-list-probes-and-dry-run: starting bpftrace and its dry-run
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: the tools whose pages are quoted

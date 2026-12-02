---
id: use-method-run-queue-and-saturation
title: Separate CPU saturation from high utilization with load and run queue
topic: performance
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [vmstat]
artifacts: [kernel-log]
symptoms: [load average high but CPU idle, CPU busy and still slow, is the box saturated]
verified: none
risk: read-only
updated: 2026-12-02
---

# Separate CPU saturation from high utilization with load and run queue

## Summary
A busy CPU is working; a saturated CPU has work waiting that it cannot start. Load average and the vmstat process columns separate the two without changing the host.

## Details
- The USE Method (Brendan Gregg) walks utilization, saturation and errors per resource; no local text defines these words.
- In that frame, utilization is the share of time a resource is busy and saturation is work queued for it that it cannot yet serve.
- `/proc/loadavg` counts tasks in state R (run queue) and state D (waiting for disk I/O), averaged over one, five and fifteen minutes (host proc_loadavg(5)); rising load is not CPU demand alone.
- vmstat `r` counts runnable tasks, running or waiting for run time; `b` counts tasks blocked waiting for I/O to complete (host vmstat(8)).
- if `id` is low -> the CPUs are busy; that alone does not show that tasks wait for one.
- if `pidstat -u` shows task `%wait` (time waiting to run, pidstat(1)) or `runqlat` shows long waits (runqlat(8)) -> tasks queue for a CPU: saturation.
- if `b` is high while `us` and `sy` are low -> tasks wait on I/O, not on a CPU. `wa` alone is no proof: the kernel `iowait` is called not reliable in proc_stat(5).
- errors are the third item: see the lockup and RCU stall cards.

## Pitfalls
- Evidence is one host (openSUSE Tumbleweed, procps 4.0.7); other families and releases: not checked.
- Load is a one, five and fifteen minute average, so it lags a short spike.

## Related
- vmstat-columns-and-first-sample: the process columns and the since-boot row
- mpstat-and-pidstat-per-cpu-and-per-task: which CPU or task holds the run queue
- bcc-tools-biolatency-runqlat-and-fs-slower-flags: runqlat times the wait on the run queue
- soft-and-hard-lockup-report-lines-decode: a CPU stuck rather than busy
- rcu-stall-report-lines-decode: stalls that look like load

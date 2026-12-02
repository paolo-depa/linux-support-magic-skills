---
id: sysstat-collection-restart-marks-and-retention
title: How sysstat daily files are collected, marked and kept
topic: performance
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [sar, sadc, sa1, sa2]
artifacts: [kernel-log]
symptoms: [LINUX RESTART line in sar output, how many days of sar data are kept, no sar data for one day]
verified: none
risk: read-only
updated: 2026-12-02
---

# How sysstat daily files are collected, marked and kept

## Summary
`sa1` writes binary records into one daily file through `sadc`. A `LINUX RESTART` line marks a counter restart; `HISTORY` sets how long files are kept.

## Details
- `sa1` writes `saDD`, or `saYYYYMMDD` with sadc's `-D`, in `/var/log/sa` by default (host sa1(8), sadc(8)).
- `sa1` is designed for cron (host sa1(8)); this host uses systemd units such as `sysstat-collect` (one host; other schedulers not checked).
- `sa1 --boot` inserts a dummy record at the time the counters restart from 0; `--rotate` writes into the previous day's file; `--sleep` marks suspend or hibernation (host sa1(8)).
- if sar prints `LINUX RESTART` -> the kernel counters were re-initialised at that point (FAQ; not run).
- `sa2` builds `sarDD`/`sarYYYYMMDD` and removes reports older than one week by default; `HISTORY` sets the days data files and reports are kept (host sa2(8), sysstat(5)).
- `COMPRESSAFTER` gives the days before data files are compressed by the program in `ZIP`; `SA_DIR` sets the directory (default `/var/log/sa`); the page gives no default for `HISTORY` or `COMPRESSAFTER` and the config file was not read (host sysstat(5)).
- if a day has no records -> only that no records were written; the cause is not checked (a `--boot` record or `--sleep` comment may mark a restart or suspend).
- Evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); other families, releases and kernels not checked.

## Pitfalls
- Whether the config path differs by family is not checked; this build's sysstat(5) names `/etc/sysstat/sysstat`.

## Related
- log-gaps-from-rate-limits-and-ring-wrap: a gap is missing records
- log-boot-ids-and-merging-timelines: a restart splits a timeline
- sosreport-collect-low-impact-archive: bundle contents not checked

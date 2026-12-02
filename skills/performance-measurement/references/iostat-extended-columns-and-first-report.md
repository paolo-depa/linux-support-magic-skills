---
id: iostat-extended-columns-and-first-report
title: Read iostat extended device columns and the since-boot report
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [iostat]
artifacts: [kernel-log]
symptoms: [iostat util 100 percent but disk fine, what does await include, aqu-sz growing]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read iostat extended device columns and the since-boot report

## Summary
`iostat -x` adds latency, queue and utilization columns to device throughput. The first report is a lifetime average; later reports cover one interval each.

## Details
- The first report holds statistics since boot and `-y` omits it; each later report covers the time since the previous one (host iostat(1), sysstat 12.8.1).
- `r/s` and `w/s` count completed read and write requests per second; `rareq-sz` and `wareq-sz` are average request sizes.
- `r_await` and `w_await` are average times in milliseconds to serve requests, queue time plus service time.
- `aqu-sz` is the average queue length of requests issued to the device; older versions printed it as `avgqu-sz` (host iostat(1)).
- `%util` is the share of elapsed time during which requests were issued; the host page warns that on devices serving requests in parallel, such as RAID arrays and modern SSDs, it does not reflect their limits.
- if `%util` is high on a RAID array or an SSD -> do not read that as saturation (host iostat(1)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `iostat -x 1 5` | unverified |
| all | `iostat -x -y 1 5` | unverified |
| all | `iostat -x -z 1 5` | unverified |
| all | `iostat -d -x 1 5` | unverified |

## Pitfalls
- `-z` drops devices with no activity in the interval, so a quiet disk disappears (host iostat(1)).
- Without `-d`, `iostat -x` also prints a CPU report with `%iowait`; the kernel value behind it is called not reliable in proc_stat(5), so do not read it as a slow disk.
- Evidence is one host (openSUSE Tumbleweed, sysstat 12.8.1); other families and releases are not checked.

## Related
- use-method-run-queue-and-saturation: queue versus CPU load
- vmstat-columns-and-first-sample: the blocked and wait columns
- block-io-error-line-fields: device errors

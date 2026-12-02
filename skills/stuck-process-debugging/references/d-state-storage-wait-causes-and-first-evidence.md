---
id: d-state-storage-wait-causes-and-first-evidence
title: Why a D-state task waits on storage and what to read first
topic: live-system
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [ps, iostat]
artifacts: [kernel-log]
symptoms: [process in D state no hung task report, long disk wait, tasks blocked on block I/O]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Why a D-state task waits on storage and what to read first

## Summary
The kernel helper `blk_io_schedule()` sleeps in chunks of half the hung-task timeout, by its own comment to keep that timer quiet, so a long storage stall can leave no hung-task report.

## Details
- `<SECONDS>` is the sample interval.
- cached `block/blk-core.c` (v6.1, lines 1167-1177): `blk_io_schedule()` sleeps with `io_schedule_timeout(sysctl_hung_task_timeout_secs * HZ / 2)`, or plain `io_schedule()` when the timeout value is 0, under the comment "Prevent hang_check timer from firing at us during very long I/O".
- base-tag evidence only: in `blk-core.c` at the cached tags v5.14 to v6.12; v4.18 has plain `io_schedule()` there. No tag boundary is provable; the helper's callers are not cached, so which waits use it is not checked.
- a missing report does not prove nothing waits.
- `iostat -x <SECONDS> 2`: `aqu-sz` queue length, `await` time per request including queue and service, `%util` share of time with requests issued (host iostat(1)), which also says `%util` does not reflect the performance limit of RAID arrays and modern SSDs.
- `ps -eo pid,stat,comm` finds the `D` tasks; the state-split card explains the letters.
- then read the device log: block-layer error lines, NVMe timeouts or SCSI sense lines.
- evidence: one host (openSUSE Tumbleweed, sysstat 12.8.1); other families and releases not checked.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `ps -eo pid,stat,comm` | unverified |
| all | `iostat -x <SECONDS> 2` | unverified |

## Pitfalls
- the first iostat report averages since boot (host iostat(1)); no `%util`, `await` or queue threshold is given.

## Related
- stuck-process-first-split-by-state-letter-and-syscall: state and syscall
- iostat-extended-columns-and-first-report: the iostat columns
- block-io-error-line-fields: block errors
- nvme-timeout-and-reset-lines: NVMe timeouts
- scsi-command-failure-and-sense-lines: SCSI results
- nfs-hang-d-state-and-killable-waits: NFS waits

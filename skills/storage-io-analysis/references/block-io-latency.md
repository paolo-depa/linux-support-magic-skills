---
id: block-io-latency
title: Measure block device latency and queue behavior
area: storage
symptoms: [high disk latency, iostat await high, slow storage, device queue saturated, need blktrace]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://manpages.debian.org/trixie/sysstat/iostat.1.en.html, https://www.kernel.org/doc/html/latest/block/stat.html, https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/plain/Documentation/ABI/stable/sysfs-block, https://manpages.debian.org/trixie/blktrace/blktrace.8.en.html, https://manpages.debian.org/trixie/blktrace/btt.1.en.html, https://documentation.suse.com/sles/15-SP7/html/SLES-all/cha-tuning-io.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/optimize-available_disk_schedulers]
updated: 2026-11-27
---

# Measure block device latency and queue behavior

## When to use
Applications wait on disk or SAN. Goal: tell device latency from queueing and see whether one device stands out. `<DEV>` is the block device name such as `sda`; multipath maps need `multipath-path-failure`. Tools come from `sysstat` and `blktrace`; package names on RHEL and Ubuntu are unconfirmed.

## Check first

### S1 Sample extended device statistics
The first report is the average since boot; read the later ones. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `iostat -x 5 3` | man |

### S2 Read the scheduler and queue settings
The active scheduler is in square brackets. Sources [S3] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/block/<DEV>/queue/scheduler` | man |
| all | `cat /sys/block/<DEV>/queue/nr_requests` | man |
| all | `cat /sys/block/<DEV>/queue/io_timeout` | man |

### S3 Read the raw counters
Sectors are 512 bytes; time is in ms. Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/block/<DEV>/stat` | man |

## Act

### S4 Record a 30 second block trace and summarize it
CONFIRM WITH HUMAN: adds tracing load and writes files to the current directory; write them to a different filesystem than the traced device (overhead is unconfirmed in the docs).
Sources [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `blktrace -d /dev/<DEV> -w 30 -o <PREFIX>` | man |
| all | `blkparse -i <PREFIX> -d <PREFIX>.bin` | man |
| all | `btt -i <PREFIX>.bin -l <PREFIX>.d2c` | man |

## Interpret
- if `await` is high and `aqu-sz` is high -> requests queue; compare with `r_await` and `w_await` to see which direction.
- if `await` is high and `aqu-sz` is low -> the device is slow per request; suspect the device or path.
- if `%util` is near 100 -> it means saturation only for devices that serve requests serially; it is not a limit for RAID or SSDs.
- if one device differs from its siblings -> compare its paths (`multipath-path-failure`) before tuning.
- if the scheduler is `none` on NVMe -> that is the default and RHEL advises leaving it.
- if the host is sles15 -> the default scheduler follows whether the disk is rotational (BFQ for rotational); defaults on other families are unconfirmed.
- if `btt` D2C time is high -> time is spent after dispatch to the device; if Q2C is high but D2C is low -> time is spent queued in the host.

## Next
- multipath-path-failure: SAN paths are involved
- filesystem-errors-xfs-ext4: errors appear in the kernel log
- hung-task-analysis: tasks are blocked rather than slow

## Guardrails
- Keep scheduler and queue changes out of this runbook; they do not persist and need a human decision.
- Keep trace files off the device under test and delete them when done.

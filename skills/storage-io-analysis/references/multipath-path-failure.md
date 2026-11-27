---
id: multipath-path-failure
title: Diagnose multipath path failures and queued I/O hangs
area: storage
symptoms: [multipath paths failed, all paths down, I/O hangs with queue_if_no_path, D state on SAN LUN, faulty paths flapping]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: disruptive
requires_root: true
vendor: none
verified: man
sources: [https://manpages.debian.org/bookworm/multipath-tools/multipath.8.en.html, https://manpages.debian.org/bookworm/multipath-tools/multipathd.8.en.html, https://manpages.debian.org/bookworm/multipath-tools/multipath.conf.5.en.html, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-multipath.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-troubleshooting_issues_with_queueifnopath_feature, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-path_status, https://documentation.ubuntu.com/server/explanation/multipath/common-multipath-tasks-and-procedures/, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_storage_devices/Red_Hat_Enterprise_Linux-9-Managing_storage_devices-en-US.pdf]
updated: 2026-11-27
---

# Diagnose multipath path failures and queued I/O hangs

## When to use
SAN storage is slow or stuck, processes sit in D state, or `multipath -ll` shows failed paths. The most common hang: all paths are down and the map queues I/O forever. Kernel message text differs by version; verify on the host.

## Check first

### S1 Show topology and path states
Sources [S1] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `multipath -ll` | man |
| all | `multipathd show paths` | man |

### S2 Show the active configuration
Look for `no_path_retry`, `features` and timers. Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `multipath -t` | man |

### S3 Find block errors in the kernel log
`error, dev` matches the block-layer error line on vanilla kernels; distro text can differ. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "error, dev"` | man |

### S4 Check the daemon
Sources [S7].

| Family | Command | Verified |
| - | - | - |
| rhel | `systemctl status multipathd.service` | man |
| sles | `systemctl status multipathd.service` | man |
| debian | `systemctl status multipathd.service` | man |
| ubuntu | `systemctl status multipath-tools.service` | man |

### S5 Read an FC remote port state
`<H>:<B>-<R>` is the rport id. Sources [S8].

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/class/fc_remote_ports/rport-<H>:<B>-<R>/port_state` | man |

## Act

### S6 Unblock queued I/O with errors
CONFIRM WITH HUMAN: queued I/O fails with errors and filesystems may switch to read-only; queueing stays off until multipathd restarts or reloads.
`<MAP>` is the map name from S1. Sources [S2] [S5] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `multipathd disablequeueing map <MAP>` | man |
| all | `multipathd restorequeueing map <MAP>` | man |

### S7 Re-read a LUN
CONFIRM WITH HUMAN: touches one SCSI device; low risk, but never mass-rescan a multipath host.
Sources [S7] [S8].

| Family | Command | Verified |
| - | - | - |
| all | `echo 1 > /sys/block/<SD>/device/rescan` | man |

## Interpret
- if a path shows `ready` or `ghost` -> it is up; `faulty` is down; `shaky` is down on RHEL but an EMC-only state on SUSE.
- if the header has `features='1 queue_if_no_path'` or `no_path_retry queue` with all paths down -> I/O waits forever and tasks hang in D state; the fix is a finite `no_path_retry <N>` (N times `polling_interval` seconds of queueing), decided by a human.
- if the host is a cluster node -> a finite `no_path_retry` lets the node see an I/O error in time.
- if `port_state` is `Blocked` -> the FC port is waiting; devices go away after `dev_loss_tmo`, and `fast_io_fail_tmo` must be smaller.
- if `/etc/multipath.conf` changed -> apply with `multipathd reconfigure`, not the `multipath` command; rebuild the initramfs afterwards (`initramfs-inspect-rebuild`).
- if a rescan tool is suggested -> `rescan-scsi-bus.sh -r` removes devices and an FC `issue_lip` has unconfirmed I/O impact; treat both as disruptive and ask the storage vendor.
- if the host is rhel10 -> DM multipath for NVMe is not supported; native NVMe multipath is always on.
- if the host is sles16 -> multipath package and config paths are unconfirmed; sles15 docs name two `conf.d` directories, so check which exists.

## Next
- hung-task-analysis: tasks are stuck in D state
- block-io-latency: slow rather than stuck
- lvm-state-recovery: LVM sits on the multipath device
- initramfs-inspect-rebuild: boot from SAN or config change

## Guardrails
- Keep queueing changes to one named map and record the time you changed it.
- Keep vendor storage guidance ahead of any FC or SCSI bus action.

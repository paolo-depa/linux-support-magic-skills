---
id: live-triage-snapshot
title: Take a quick read-only triage snapshot of a live host
area: collection
symptoms: [first look at a misbehaving host, quick state capture, host slow or unresponsive]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: read-only
requires_root: true
vendor: none
verified: man
sources: [https://manpages.debian.org/trixie/procps/ps.1.en.html, https://manpages.debian.org/trixie/systemd/journalctl.1.en.html, https://manpages.debian.org/trixie/procps/vmstat.8.en.html, https://manpages.debian.org/trixie/coreutils/df.1.en.html, https://manpages.debian.org/trixie/util-linux/lsblk.8.en.html, https://manpages.debian.org/trixie/iproute2/ss.8.en.html]
updated: 2026-11-27
---

# Take a quick read-only triage snapshot of a live host

## When to use
A host misbehaves and you want state fast, without the cost of a full `sos report` or `supportconfig`. Run the steps and save the output off the host. Flags were checked on Debian 13 pages; on older releases an option may be missing, so test it.

## Check first

### S1 Load, uptime and failed units
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `uptime` | man |
| all | `systemctl --failed` | man |

### S2 Memory and CPU over time
The first `vmstat` line is the average since boot. Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `free -h` | man |
| all | `vmstat 5 3` | man |

### S3 Process states and wait functions
STAT beginning with `D` is uninterruptible sleep. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `ps -eo pid,ppid,stat,wchan:32,comm` | man |

### S4 Filesystems and block devices
`--local` avoids stuck network mounts. Sources [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `df -hT --local` | man |
| all | `lsblk -f` | man |

### S5 Sockets and kernel log
Sources [S2] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `ss -s` | man |
| all | `journalctl -k -b --no-pager` | man |

## Act
n/a

## Interpret
- if a stat `D` appears on several processes with the same wait function -> go to `hung-task-analysis`.
- if the kernel log has `Out of memory` or `Killed process` -> go to `oom-kill-analysis`.
- if `vmstat` shows swap activity or high wait -> go to `memory-pressure-psi`.
- if the kernel log has `soft lockup` or `rcu` stall lines -> go to `cpu-lockup-analysis` or `rcu-stall-analysis`.
- if `df` still hangs -> a network mount is stuck; note the mount and avoid commands that touch it.
- if `journalctl -k -b` is empty -> the journal is volatile or the host just booted; read `journalctl -k -b -1`.
- if nothing stands out -> take the full archive with `support-data-collect`.

## Next
- support-data-collect: take a full archive
- sysrq-capture-state: capture blocked tasks and backtraces

## Guardrails
- Keep outputs timestamped and saved off the host before any reboot.
- Keep commands to this list; add nothing that writes or restarts services.

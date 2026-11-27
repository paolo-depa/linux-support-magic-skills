---
id: support-data-read
title: Read an extracted sos or supportconfig archive
area: collection
symptoms: [where is dmesg in sosreport, supportconfig file layout, read escalated case archive, find logs in support archive]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: offline
risk: read-only
requires_root: false
vendor: none
verified: man
sources: [https://github.com/sosreport/sos/blob/main/sos/report/plugins/__init__.py, https://github.com/sosreport/sos/blob/main/sos/report/plugins/kernel.py, https://github.com/sosreport/sos/blob/main/sos/report/plugins/logs.py, https://documentation.suse.com/sles/16.0/html/SLES-supportconfig/, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-adm-support.html, https://raw.githubusercontent.com/openSUSE/supportutils/master/man/supportconfig.conf.5]
updated: 2026-11-27
---

# Read an extracted sos or supportconfig archive

## When to use
An escalation arrived as a sosreport (RHEL, Debian, Ubuntu) or a supportconfig (SLES) and you need the kernel log, storage, network or package data. `<DIR>` is the extracted top folder. The sos file names come from upstream plugin source; confirm each with `ls`. The authoritative record of what ran is `<DIR>/sos_logs/sos.log`.

## Check first

### S1 Unpack the archive
GNU tar detects the compression itself. Sources [S4].

| Family | Command | Verified |
| - | - | - |
| all | `tar -tf <ARCHIVE>` | man |
| all | `tar -xf <ARCHIVE>` | man |

### S2 Identify the host and read the kernel log
Sources [S2] [S3] [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| rhel | `ls <DIR>/uname <DIR>/uptime <DIR>/sos_commands/kernel <DIR>/sos_commands/logs` | man |
| sles | `cat <DIR>/basic-environment.txt <DIR>/basic-health-check.txt` | man |
| debian | `ls <DIR>/uname <DIR>/uptime <DIR>/sos_commands/kernel <DIR>/sos_commands/logs` | man |

### S3 Find storage data
Sources [S4] [S6].

| Family | Command | Verified |
| - | - | - |
| rhel | `ls <DIR>/sos_commands/block <DIR>/sos_commands/multipath <DIR>/sos_commands/lvm2` | man |
| sles | `ls <DIR>/fs-diskio.txt <DIR>/mpio.txt <DIR>/lvm.txt` | man |
| debian | `ls <DIR>/sos_commands/block <DIR>/sos_commands/multipath <DIR>/sos_commands/lvm2` | man |

### S4 Find network, services, packages and kdump data
Sources [S4] [S6].

| Family | Command | Verified |
| - | - | - |
| rhel | `ls <DIR>/sos_commands/networking <DIR>/sos_commands/systemd <DIR>/sos_commands/kdump <DIR>/installed-rpms` | man |
| sles | `ls <DIR>/network.txt <DIR>/systemd.txt <DIR>/crash.txt <DIR>/rpm.txt` | man |
| debian | `ls <DIR>/sos_commands/networking <DIR>/sos_commands/systemd <DIR>/sos_commands/kdump <DIR>/installed-debs` | man |

## Act
n/a

## Interpret
- if sos -> the kernel ring buffer is under `sos_commands/kernel/` as `dmesg` and `dmesg_-T`; the journal is under `sos_commands/logs/` in files starting `journalctl_--no-pager`; `var/log/messages*` is copied where it exists.
- if sos -> `sysctl_-a` sits in `sos_commands/kernel/`; `lsmod` and `uname` are symlinks at the top level.
- if sos -> `sos_logs/sos.log` shows which plugin ran which command and any that timed out.
- if sles -> kernel boot messages are in `hardware.txt` and `boot.txt`; `messages.txt` holds the system journal; `modules.txt` holds loaded modules; `env.txt` holds sysctl.
- if sles -> the network file may be `network.txt` or `network-*.txt` depending on release; list the folder instead of assuming.
- if sles15 and the SCA tool is installed -> `scatool -a <ARCHIVE>` analyses the archive; it is not confirmed for SLES 16.
- if a file you expect is missing -> the feature or plugin was skipped or timed out; read `sos.log` or `supportconfig.txt`.

## Next
- kernel-vmcore-open: a vmcore came with the case
- oom-kill-analysis: the logs show OOM kills
- hung-task-analysis: the logs show blocked tasks

## Guardrails
- Keep the archive read-only and work in a copy of the folder.
- Keep conclusions tied to a file path and line from the archive.

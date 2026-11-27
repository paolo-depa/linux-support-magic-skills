---
id: boot-log-analysis
title: Read the logs of a failed or slow boot
area: boot
symptoms: [boot failed, host rebooted unexpectedly, slow boot, need previous boot log, journal lost after reboot]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://www.freedesktop.org/software/systemd/man/latest/journalctl.html, https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html, https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html, https://documentation.suse.com/sles/15-SP6/single-html/SLES-administration/, https://sources.debian.org/data/main/s/systemd/252.39-1~deb12u2/debian/README.Debian, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_basic_system_settings/assembly_troubleshooting-problems-using-log-files_configuring-basic-system-settings]
updated: 2026-11-27
---

# Read the logs of a failed or slow boot

## When to use
A host failed to boot, rebooted on its own, or boots slowly, and it is running again so logs can be read. If it does not boot at all, use `boot-emergency-shell`.

## Check first

### S1 List the boots the journal knows
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | man |

### S2 Read errors and kernel messages of the previous boot
Offset `-1` is the boot before the current one. Sources [S1] [S4] [S6].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -b -1 -p err --no-pager` | man |
| all | `journalctl -k -b -1 --no-pager` | man |

### S3 Find failed and slow units
`critical-chain` describes the last successful boot, not a hang. Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `systemctl --failed` | man |
| all | `systemd-analyze critical-chain` | man |

### S4 Is the journal persistent?
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `ls -ld /var/log/journal` | man |

## Act

### S5 Make the journal persistent
CONFIRM WITH HUMAN: creates a directory and uses disk space; only boots after this are kept.
Sources [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `mkdir /var/log/journal` then `systemd-tmpfiles --create --prefix=/var/log/journal` then `journalctl --flush` | man |

## Interpret
- if `-b -1` reports no such boot -> the journal was volatile and the earlier boot is gone; run S5 so the next one is kept.
- if the host is rhel9, rhel10 or sles15 -> the journal is volatile by default; rhel8 and sles16 defaults are unconfirmed.
- if the host is debian13 or ubuntu2404 -> `/var/log/journal` was created only at fresh install; upgraded or cloned hosts can lack it.
- if the failure happened before the journal started -> use a serial or BMC console; for more detail append `systemd.log_level=debug systemd.log_target=kmsg` to the kernel line.
- if the failure is in the initramfs -> on dracut systems read `/run/initramfs/rdsosreport.txt` from the emergency shell; on debian read `/run/initramfs/initramfs.debug` after booting with `debug`.
- if a unit shows `failed` -> read `journalctl -b -u <UNIT>` and follow its dependencies.

## Next
- boot-emergency-shell: the host does not boot
- initramfs-inspect-rebuild: failure is inside the initramfs
- bootloader-repair: no kernel is reached
- support-data-collect: take a full archive

## Guardrails
- Keep a copy of the journal output off the host before any further reboot.
- Keep rhgb and quiet removal, console changes and boot edits in `boot-emergency-shell`.

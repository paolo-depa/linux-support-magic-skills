---
id: boot-emergency-shell
title: Reach a rescue, emergency or initramfs shell on a host that will not boot
area: boot
symptoms: [host drops to emergency mode, cannot boot to multi-user, root filesystem read-only at boot, dracut emergency shell, need root shell without password]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: disruptive
requires_root: true
vendor: none
verified: man
sources: [https://www.freedesktop.org/software/systemd/man/latest/systemd.special.html, https://www.freedesktop.org/software/systemd/man/latest/kernel-command-line.html, https://man7.org/linux/man-pages/man7/dracut.cmdline.7.html, https://manpages.debian.org/bookworm/initramfs-tools-core/initramfs-tools.7.en.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_basic_system_settings/managing-users-and-groups_configuring-basic-system-settings, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-grub2.html, https://documentation.suse.com/sles/16.0/html/SLE-comparison/index.html, https://www.gnu.org/software/grub/manual/grub/grub.html]
updated: 2026-11-27
---

# Reach a rescue, emergency or initramfs shell on a host that will not boot

## When to use
The host is stuck in emergency mode, loops, or has no usable login and you have a console (serial, BMC or hypervisor). Every step here is typed at the GRUB menu or a console and needs a reboot.

## Check first

### S1 Read the current command line and default target
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/cmdline` | man |
| all | `systemctl get-default` | man |

## Act

### S2 Boot once into rescue or emergency
CONFIRM WITH HUMAN: reboots the host; the change lasts one boot. `rescue.target` mounts local filesystems without network; `emergency.target` mounts only the root filesystem, read-only.
Sources [S1] [S2] [S8].

| Family | Command | Verified |
| - | - | - |
| all | At GRUB press `e`, append `systemd.unit=rescue.target` (or `emergency`) to the `linux` line, boot with `Ctrl-x` | man |

### S3 Stop inside the initramfs
CONFIRM WITH HUMAN: reboots the host and drops to a shell before the real root is mounted.
Sources [S3] [S4].

| Family | Command | Verified |
| - | - | - |
| rhel | append `rd.break` to the `linux` line | man |
| sles | append `rd.break` to the `linux` line | man |
| debian | append `break=premount` to the `linux` line | man |

### S4 Make the root filesystem writable
CONFIRM WITH HUMAN: allows changes to the root filesystem.
Sources [S1] [S5].

| Family | Command | Verified |
| - | - | - |
| rhel | `mount -o remount,rw /sysroot` then `chroot /sysroot` | man |
| sles | `mount -o remount,rw /` | man |
| debian | `mount -o remount,rw /` | man |

### S5 Request an SELinux relabel after editing files
CONFIRM WITH HUMAN: the next boot relabels every file and can take long on a large disk.
Sources [S5] [S7].

| Family | Command | Verified |
| - | - | - |
| rhel | `touch /.autorelabel` | man |
| sles | n/a: SLES 15 uses AppArmor; on SLES 16 the autorelabel path honored at boot is unconfirmed | man |
| debian | n/a: no relabel step is documented | man |

## Interpret
- if the root password is locked or unknown -> `rd.break` (rhel) or install media is the documented route; whether each distro's emergency shell uses `sulogin --force` is unconfirmed.
- if the host boots only on rescue media -> rhel: choose Troubleshooting then Rescue and use the mount path it prints (`/mnt/sysroot` or `/mnt/sysimage`; docs differ); sles15: choose Rescue System and log in as `root`; sles16: no rescue image exists, boot the Agama image shell.
- if the system hangs before any shell -> add `systemd.debug_shell` (RHEL 8 docs spell it `systemd.debug-shell`); the shell on tty9 has no authentication, so remove it afterwards.
- if you used `rd.break` and edited files on rhel with SELinux enforcing -> run S5 before exit.
- if the GRUB edit is lost -> it applies to one boot only; make it permanent in `bootloader-repair`.
- if the console keymap is wrong on sles -> only the US layout is available at the GRUB prompt.

## Next
- boot-log-analysis: read what failed
- initramfs-inspect-rebuild: the initramfs lacks a driver or module
- bootloader-repair: GRUB itself is damaged

## Guardrails
- Keep console access and a maintenance window before any reboot.
- Keep changes minimal and noted; each edit in a rescue shell is unlogged.

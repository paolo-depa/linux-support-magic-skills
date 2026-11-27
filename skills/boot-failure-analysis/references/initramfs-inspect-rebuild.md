---
id: initramfs-inspect-rebuild
title: Inspect and rebuild the initramfs
area: boot
symptoms: [initramfs missing driver, root device not found at boot, dracut emergency shell cannot find root, new storage controller not seen at boot]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: disruptive
requires_root: true
vendor: none
verified: unverified
sources: [https://man7.org/linux/man-pages/man8/dracut.8.html, https://man7.org/linux/man-pages/man1/lsinitrd.1.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_monitoring_and_updating_the_kernel/managing-kernel-modules_managing-monitoring-and-updating-the-kernel, https://documentation.suse.com/sles/15-SP6/single-html/SLES-administration/, https://manpages.debian.org/bookworm/initramfs-tools/update-initramfs.8.en.html, https://manpages.debian.org/bookworm/initramfs-tools-core/lsinitramfs.8.en.html, https://manpages.debian.org/bookworm/initramfs-tools-core/initramfs.conf.5.en.html]
updated: 2026-11-27
---

# Inspect and rebuild the initramfs

## When to use
Boot stops because the root device or a needed driver is missing from the initramfs. RHEL and SLES use dracut; Debian and Ubuntu use initramfs-tools. A wrong image can leave the host unbootable, so keep a backup. `<KVER>` is the kernel release; `<IMG>` is the image path.

## Check first

### S1 List the image contents
RHEL images are `/boot/initramfs-<KVER>.img`; Debian images are `/boot/initrd.img-<KVER>`. Sources [S2] [S4] [S6].

| Family | Command | Verified |
| - | - | - |
| rhel | `lsinitrd <IMG>` | man |
| sles | `lsinitrd <IMG>` | unverified |
| debian | `lsinitramfs <IMG>` | man |

## Act

### S2 Back up the current image
CONFIRM WITH HUMAN: copies a file under `/boot`; check free space first.
Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `cp -p <IMG> <IMG>.bak` | man |

### S3 Add a driver to the image
CONFIRM WITH HUMAN: changes what the initramfs loads at boot.
`<MODULE>` is the kernel module name. Sources [S1] [S4] [S7].

| Family | Command | Verified |
| - | - | - |
| rhel | add `add_drivers+=" <MODULE> "` to `/etc/dracut.conf.d/10-<MODULE>.conf` | man |
| sles | add `force_drivers+=" <MODULE> "` to `/etc/dracut.conf.d/10-<MODULE>.conf` | man |
| debian | append `<MODULE>` to `/etc/initramfs-tools/modules` | man |

### S4 Rebuild the image
CONFIRM WITH HUMAN: overwrites the image used at next boot; S2 backup must exist.
Sources [S1] [S3] [S4] [S5].

| Family | Command | Verified |
| - | - | - |
| rhel | `dracut -f -v` | man |
| sles | `dracut -f <IMG>` | man |
| debian | `update-initramfs -u -k <KVER>` | man |

## Interpret
- if a needed module is not listed in S1 -> add it with S3 and rebuild with S4; on debian `MODULES=dep` builds only for the running hardware, so rebuild after moving disks to another controller.
- if `update-initramfs -u` is run without `-k` -> it rebuilds the newest installed kernel, not the running one.
- if the rebuilt image does not boot -> restore the `.bak` file from rescue media and run `boot-emergency-shell`.
- if running from a chroot on a different root -> dracut needs `--fstab`; verify with `dracut --help` on the host.
- if the failure is in the kdump kernel -> it uses a separate initramfs; use the kdump runbooks.
- if the host is sles16 -> image path and `/etc/dracut.conf.d` are unconfirmed there; vendor defaults may sit under `/usr/etc`.
- if an option is rejected -> the dracut on RHEL 8, 9 and SLES may be older than the upstream man page; read `dracut --help`.

## Next
- boot-emergency-shell: reach a shell if the host does not boot
- bootloader-repair: the image is fine but nothing loads
- boot-log-analysis: read what failed

## Guardrails
- Keep the previous image as a `.bak` until a full reboot test passes.
- Keep multipath, LVM, iSCSI and NVMe module choices to what S1 shows; do not guess names.

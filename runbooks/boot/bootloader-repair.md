---
id: bootloader-repair
title: Regenerate GRUB configuration and reinstall the bootloader
area: boot
symptoms: [grub rescue prompt, no bootable device, grub.cfg missing, host boots wrong kernel, bootloader damaged after update]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: disruptive
requires_root: true
vendor: none
verified: man
sources: [https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/managing_monitoring_and_updating_the_kernel/reinstalling-grub, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/managing_monitoring_and_updating_the_kernel/assembly_reinstalling-grub_managing-monitoring-and-updating-the-kernel, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-grub2.html, https://documentation.suse.com/sles/15-SP6/html/SLES-all/cha-trouble.html, https://manpages.debian.org/bookworm/grub2-common/grub-install.8.en.html, https://manpages.debian.org/bookworm/grub2-common/update-grub.8.en.html, https://www.debian.org/doc/manuals/debian-reference/ch03.en.html, https://manpages.debian.org/bookworm/efibootmgr/efibootmgr.8.en.html]
updated: 2026-11-27
---

# Regenerate GRUB configuration and reinstall the bootloader

## When to use
The host stops at a GRUB prompt, finds no bootable device, or boots the wrong kernel. Decide BIOS or UEFI first; the repair differs. Vendor docs for RHEL and Ubuntu chroot and ESP details are incomplete; where they are, the table says so. `<DISK>` is the boot disk and `<ROOT>` the root partition.

## Check first

### S1 BIOS or UEFI?
The folder exists only on UEFI. Sources [S8].

| Family | Command | Verified |
| - | - | - |
| all | `ls /sys/firmware/efi` | man |

### S2 List UEFI boot entries (UEFI only)
Sources [S8].

| Family | Command | Verified |
| - | - | - |
| all | `efibootmgr -v` | man |

## Act

### S3 Enter the installed system from rescue media
CONFIRM WITH HUMAN: mounts the host's disks from rescue media.
Sources [S2] [S4] [S7].

| Family | Command | Verified |
| - | - | - |
| rhel | n/a: choose Rescue in the installer menu; it mounts the root and prints the chroot path | man |
| sles | `mount /dev/<ROOT> /mnt` then `mount -t proc none /mnt/proc` then `mount --rbind /dev /mnt/dev` then `mount --rbind /sys /mnt/sys` then `chroot /mnt /bin/bash` then `mount -a` | man |
| debian | `mount /dev/<ROOT> /mnt` then `chroot /mnt` | man |

### S4 Regenerate the GRUB configuration
CONFIRM WITH HUMAN: overwrites the generated boot menu.
Sources [S1] [S2] [S3] [S6].

| Family | Command | Verified |
| - | - | - |
| rhel8 | `grub2-mkconfig -o /boot/grub2/grub.cfg` on BIOS, `grub2-mkconfig -o /boot/efi/EFI/redhat/grub.cfg` on UEFI | man |
| rhel9 | `grub2-mkconfig -o /boot/grub2/grub.cfg` | man |
| rhel10 | `grub2-mkconfig -o /boot/grub2/grub.cfg` | man |
| sles15sp6 | `grub2-mkconfig -o /boot/grub2/grub.cfg` | man |
| sles15sp7 | `grub2-mkconfig -o /boot/grub2/grub.cfg` | man |
| sles16 | n/a: GRUB commands and paths are not documented for SLES 16 | man |
| debian | `update-grub` | man |

### S5 Reinstall the bootloader
CONFIRM WITH HUMAN: rewrites the boot code; a mistake leaves the host unbootable.
Sources [S1] [S2] [S3] [S5] [S7].

| Family | Command | Verified |
| - | - | - |
| rhel8 | BIOS `grub2-install /dev/<DISK>`; UEFI `yum reinstall grub2-efi shim` | man |
| rhel9 | BIOS `grub2-install /dev/<DISK>`; UEFI `yum reinstall grub2-efi shim` | man |
| rhel10 | BIOS `grub2-install /dev/<DISK>` after `dnf install grub2-pc`; UEFI `dnf reinstall grub2-efi-x64 shim` | man |
| sles15sp6 | BIOS `grub2-install /dev/<DISK>`; UEFI `shim-install --config-file=/boot/grub2/grub.cfg` | man |
| sles15sp7 | BIOS `grub2-install /dev/<DISK>`; UEFI `shim-install --config-file=/boot/grub2/grub.cfg` | man |
| sles16 | n/a: bootloader reinstall is not documented for SLES 16 | man |
| debian | BIOS `grub-install /dev/<DISK>`; UEFI `dpkg-reconfigure grub-efi-amd64` | man |

## Interpret
- if S1 shows UEFI on rhel -> do not edit or regenerate the stub `grub.cfg` under `/boot/efi/EFI/redhat` on rhel9 and rhel10; reinstall the packages instead.
- if rhel boot entries disagree with `/etc/default/grub` -> entries live in BLS files; `grub2-mkconfig -o /boot/grub2/grub.cfg --update-bls-cmdline` rewrites them from `GRUB_CMDLINE_LINUX`.
- if UEFI on sles15 with Secure Boot -> `grub2-mkconfig` cannot repair the boot table; use `shim-install`.
- if UEFI entries are missing on debian -> `efibootmgr` can create one, but the loader path `\EFI\debian\shimx64.efi` is unconfirmed; check the ESP first.
- if on ubuntu -> the same GRUB tools exist, but an official Ubuntu repair procedure and ESP path are unconfirmed.
- if disks use full-disk encryption on sles16 -> re-sealing after a bootloader change is undocumented; stop and ask.

## Next
- boot-emergency-shell: reach a shell without a working menu
- initramfs-inspect-rebuild: GRUB works but the kernel cannot find root
- boot-log-analysis: read the failure after a successful boot

## Guardrails
- Keep a record of `efibootmgr -v` and `/etc/default/grub` before any change.
- Keep UEFI Secure Boot packages unchanged unless the repair needs them.

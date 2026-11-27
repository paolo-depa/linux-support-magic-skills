---
id: lvm-state-recovery
title: Inspect and recover LVM state with missing devices or metadata
area: storage
symptoms: [volume group not found, missing physical volume, logical volume not active, thin pool full, LVM devices file hides disks]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: disruptive
requires_root: true
vendor: none
verified: man
sources: [https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-restoring_metadata_on_an_lvm_physical_volume, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-finding_the_metadata_of_a_missing_lvm_physical_volume, https://manpages.debian.org/trixie/lvm2/vgcfgrestore.8.en.html, https://manpages.debian.org/trixie/lvm2/vgchange.8.en.html, https://manpages.debian.org/trixie/lvm2/lvmthin.7.en.html, https://gitlab.com/lvmteam/lvm2/-/raw/v2_03_31/man/lvmdevices.8_pregen, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-the_lvm_devices_file, https://manpages.debian.org/trixie/lvm2/pvscan.8.en.html]
updated: 2026-11-27
---

# Inspect and recover LVM state with missing devices or metadata

## When to use
A volume group or logical volume is missing or inactive, a PV is reported missing, or a thin pool is filling up. Recovery commands write metadata; never run them on a working volume. `<VG>`, `<LV>`, `<POOL>` and `<DEVICE>` are the names you found in S1.

## Check first

### S1 Show physical volumes, groups and volumes with their devices
A missing device shows as `Couldn't find device with uuid`. Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `pvs` | man |
| all | `vgs` | man |
| all | `lvs -a -o +devices` | man |

### S2 Check the LVM devices file
When `/etc/lvm/devices/system.devices` exists, LVM ignores `filter` and uses only the listed devices. Sources [S6] [S7].

| Family | Command | Verified |
| - | - | - |
| all | `lvmdevices` | man |

### S3 List metadata backups
Sources [S3] [S2].

| Family | Command | Verified |
| - | - | - |
| all | `ls /etc/lvm/backup /etc/lvm/archive` | man |
| all | `vgcfgrestore -l <VG>` | man |

### S4 Check thin pool usage
Sources [S5].

| Family | Command | Verified |
| - | - | - |
| all | `lvs -o lv_name,seg_type,data_percent,metadata_percent <VG>` | man |

## Act

### S5 Refresh LVM's view of online devices
CONFIRM WITH HUMAN: rescans devices; it can autoactivate complete groups when `-aay` is added, so run it without that.
Sources [S8].

| Family | Command | Verified |
| - | - | - |
| all | `pvscan --cache` | man |

### S6 Test and restore metadata
CONFIRM WITH HUMAN: writes metadata; a wrong file loses data and thin-pool changes cannot be reverted. Run the test first.
Sources [S3] [S1].

| Family | Command | Verified |
| - | - | - |
| all | `vgcfgrestore -t <VG>` | man |
| all | `vgcfgrestore <VG>` | man |

### S7 Activate a group that has missing devices
CONFIRM WITH HUMAN: recovery only; missing extents read as errors and metadata cannot be changed while partial.
Sources [S4].

| Family | Command | Verified |
| - | - | - |
| all | `vgchange -a y --partial <VG>` | man |

## Interpret
- if a PV is missing but the disk is present -> it may be absent from the devices file or hidden by `filter`; compare S2 with the disk list before restoring anything.
- if the devices file is enabled by default -> RHEL 9 and 10; on RHEL 8, SLES and Ubuntu the default is unconfirmed, and Debian builds look off.
- if a replaced disk needs its old identity -> Red Hat describes `pvcreate --uuid <PV-UUID> --restorefile <ARCHIVE-FILE> <DEVICE>` then `vgcfgrestore <VG>`; follow that page and use the highest-numbered archive file as the last known good.
- if `vgreduce --removemissing` is considered -> preview with `--test` first; it removes volumes on lost PVs.
- if a thin pool is near 100 percent -> extend it with `lvextend -L +<SIZE> <VG>/<POOL>` before it fills; a full pool queues writes for 60 seconds then errors.
- if the thin pool metadata is damaged -> `lvconvert --repair <VG>/<POOL>`; keep `thin_check` enabled.
- if duplicate PV warnings appear on SAN disks -> the multipath device is also seen as its paths; see `multipath-path-failure`.

## Next
- multipath-path-failure: PVs sit on multipath devices
- filesystem-errors-xfs-ext4: volumes are active but the filesystem fails
- boot-emergency-shell: root is on LVM and the host does not boot

## Guardrails
- Keep a copy of `/etc/lvm/backup` and `/etc/lvm/archive` before any restore.
- Keep partial activation read-only in practice: mount filesystems read-only while a group is partial.

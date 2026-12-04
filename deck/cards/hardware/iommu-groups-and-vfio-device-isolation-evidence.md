---
id: iommu-groups-and-vfio-device-isolation-evidence
title: IOMMU groups and VFIO isolation evidence
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [readlink]
artifacts: [live]
symptoms: [IOMMU group not found, vfio group not viable]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# IOMMU groups and VFIO isolation evidence

## Summary
IOMMU groups live under `/sys/kernel/iommu_groups/`: each is a set of devices isolatable from all other devices, and VFIO uses a group as its ownership unit.

## Details
- Folders under `/sys/kernel/iommu_groups/` are named by `iommu_group_id()` (the integer `<GROUP>`) with `devices` links to their sysfs devices.
- A PCIe-to-PCI bridge masks devices behind it, so transactions look like its own.
- `<ADDR>` (`domain:bus:device.function`): `readlink /sys/bus/pci/devices/<ADDR>/iommu_group` finds the group; `ls -l` of its `devices` lists them.
- if a group lists several devices -> to use the VFIO group, each needs a VFIO driver; unbinding from host drivers alone makes the group available, not that device (human step, see Pitfalls).
- if the groups folder is empty -> no group is registered here; cause not checked.
- if `readlink` prints nothing -> no group link at that path: `<ADDR>` may not exist, or the device has no group here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ls /sys/kernel/iommu_groups` | unverified |
| all | `readlink /sys/bus/pci/devices/<ADDR>/iommu_group` | unverified |
| all | `ls -l /sys/bus/pci/devices/<ADDR>/iommu_group/devices` | unverified |

## Pitfalls
- Writing `<GROUP>/type` needs its devices unbound first; unbinding a driver of a device that hosts the root file system can have catastrophic effects.
- Moving a device to VFIO (unbind, load `vfio-pci`, `new_id`), changing a `/dev/vfio` node owner and enabling no-IOMMU mode are human steps, not read-only.
- Upstream master text; distro kernels and packages not checked.

## Related
- iommu-fault-lines-intel-dmar-and-amd-vi: DMA fault lines of the same IOMMU
- pcie-aer-error-report-lines: link errors of the same device
- gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci: find a device's PCI address and bound driver

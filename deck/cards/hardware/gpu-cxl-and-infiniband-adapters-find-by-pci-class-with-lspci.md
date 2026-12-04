---
id: gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci
title: Find GPU, CXL and InfiniBand adapters by PCI class
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [lspci, numactl]
artifacts: [live]
symptoms: [no GPU in lspci, CXL device not found]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# Find GPU, CXL and InfiniBand adapters by PCI class

## Summary
`lspci -d` finds a GPU, CXL memory device or InfiniBand adapter by its PCI class code; `-nn -k` add the IDs and the bound driver.

## Details
- `lspci -d` takes `[vendor]:[device][:class[:prog-if]]`, hexadecimal fields, each optional.
- pci.ids: 0300 VGA compatible controller, 0302 3D controller, 10de NVIDIA Corporation; 0207 Infiniband controller, 15b3 Mellanox Technologies.
- pci.ids: 0502 CXL, prog-if 10 CXL Memory Device (CXL 2.0 or later); 0500 is RAM memory, so `-d ::0500` misses CXL.
- if `-d ::0300` lists nothing -> try `::0302`; which class a GPU reports is not checked.
- if lspci prints `<access denied>` -> that part of config space is restricted to root on many systems; as a normal user here, `-nn -k` still printed IDs and driver.
- `cxl` and `/sys/bus/cxl` absent here; `numactl --hardware` lists NUMA nodes, CXL as a CPU-less node is not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `lspci -nn -d 10de:` | unverified |
| all | `lspci -nn -d 15b3:` | unverified |
| all | `lspci -nn -k -d ::0300` | unverified |
| all | `lspci -nn -d ::0207` | unverified |
| all | `lspci -nn -d ::0502` | unverified |
| all | `numactl --hardware` | unverified |

## Pitfalls
- Evidence is one host: openSUSE Tumbleweed, pciutils 3.15.0, pci.ids 2026.10.31; families not checked.
- Class names come from pci.ids, not the PCI specification; an empty `-d ::0502` means lspci shows no such device here.

## Related
- pcie-aer-error-report-lines: link errors on the adapter
- iommu-fault-lines-intel-dmar-and-amd-vi: DMA faults on the device
- numa-layout-numastat-and-numactl-views: NUMA node view
- infiniband-port-counters-with-perfquery-and-ibqueryerrors: counters of an InfiniBand port once found

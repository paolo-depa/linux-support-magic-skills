---
id: iommu-fault-lines-intel-dmar-and-amd-vi
title: Read Intel and AMD IOMMU fault lines and name the device
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [lspci, journalctl]
artifacts: [kernel-log]
symptoms: [DRHD handling fault status reg, IO_PAGE_FAULT]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read Intel and AMD IOMMU fault lines and name the device

## Summary
When a device's DMA misses the IOMMU page tables, the Intel or AMD driver logs the requester, the faulting address and a reason (Intel) or flags (AMD).

## Details
- Intel texts: cached `drivers/iommu/intel/dmar.c` at v5.14 to v6.12; no cached v4.18 file: rhel8 base not checked.
- `DRHD: handling fault status reg <HEX>`: the status register.
- `[DMA Read NO_PASID] Request device [<BUS>:<DEV>.<FN>] fault addr 0x<ADDR> [fault reason 0x<REASON>] <TEXT>`, also `DMA Write` and `PASID 0x<PASID>` forms; `<BUS>`, `<DEV>` and `<FN>` are bus, device and function.
- `[INTR-REMAP] Request device [...] fault index 0x<INDEX> [fault reason 0x<REASON>] <TEXT>`: interrupt remapping.
- `<TEXT>` is picked by code range (0x20 and up, 0x30 and up use other tables); in the main one 0 is `Software`, 1 is `Present bit in root entry is clear`.
- AMD texts: cached `drivers/iommu/amd/iommu.c` at v5.14 to v6.12; no cached v4.18 file either.
- `Event logged [IO_PAGE_FAULT domain=0x<DOMAIN> address=0x<ADDR> flags=0x<FLAGS>]` names the device only in the line prefix (source not cached); the fallback form has `device=<SEG>:<BUS>:<DEV>.<FN>` (`<SEG>`: PCI segment), its conditions differ at v5.14 and v5.15. Flags not decoded.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "DRHD"` | unverified |
| all | `journalctl -k -g "IO_PAGE_FAULT"` | unverified |
| all | `lspci -s <BUS>:<DEV>.<FN> -vvv` | unverified |

## Pitfalls
- Intel prints `[0x<BUS>:0x<DEV>.<FN>]` at v5.14 and `[<BUS>:<DEV>.<FN>]` at v5.15 to v6.12; AMD `device=` has no segment at v5.14, v5.15, one at v6.1 to v6.12. No boundary between those tags is provable.
- Both drivers rate-limit these lines (all cached tags): a missing line proves nothing.
- `/sys/kernel/iommu_groups` is unverified (source not cached); no isolation conclusion here.

## Related
- pcie-aer-error-report-lines: the PCIe error report that can come before a fault
- nvme-timeout-and-reset-lines: the device that vanished after faults

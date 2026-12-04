---
id: nvidia-gpu-ecc-and-page-retirement-nvidia-smi-evidence
title: NVIDIA GPU ECC and page retirement from nvidia-smi
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nvidia-smi]
artifacts: [live]
symptoms: [nvidia-smi ECC, volatile ECC, retired pages]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# NVIDIA GPU ECC and page retirement from nvidia-smi

## Summary
`nvidia-smi -q -d ECC,PAGE_RETIREMENT,ROW_REMAPPER` shows one GPU's ECC counters, retired pages and row remaps; not a replacement decision.

## Details
- `<GPU>`: index, UUID or PCI bus ID; UUID or PCI bus ID survives re-enumeration.
- `-q -d <TYPE>` limits the query; TYPE: `ECC`, `PAGE_RETIREMENT`, `ROW_REMAPPER`, combined with commas.
- Volatile counters count since the last driver load; aggregate counts are lifetime. On Linux the driver unloads with no client, so with no persistence mode and no other driver client, volatile counts reset per app run.
- The GPU retires pages after repeated single bit errors on a page or a double bit error; a retired page is hidden, but a page still pending blacklist on the next reboot may be allocated.
- Row remapping (Ampere and newer) replaces a faulty row after one uncorrectable or several correctable errors; a pending remap needs a GPU reset.
- Labels, layout and reset effect: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nvidia-smi -i <GPU> -q -d ECC,PAGE_RETIREMENT,ROW_REMAPPER` | unverified |

## Pitfalls
- Human step: `-r` or `--gpu-reset` resets the GPU, all GPUs without `-i`; root; no app using it; clears GPU state.
- Human step: `-p` or `--reset-ecc-errors` clears counters, all GPUs without `-i`; root; aggregate clearing unsupported on Ampere and newer; erases evidence.
- Human step: `-e` or `--ecc-config` sets ECC mode, all GPUs without `-i`; root; next reboot.
- NVIDIA man page only; package names and per-family availability: not checked.

## Related
- gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci: find the device and driver

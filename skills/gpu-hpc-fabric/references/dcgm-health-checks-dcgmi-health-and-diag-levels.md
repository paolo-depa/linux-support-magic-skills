---
id: dcgm-health-checks-dcgmi-health-and-diag-levels
title: "DCGM diagnostics: what each dcgmi diag level runs"
topic: hardware
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [dcgmi]
artifacts: [live]
symptoms: [dcgmi diag -r, DCGM diagnostics levels, dcgmi diag level 3]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# DCGM diagnostics: what each dcgmi diag level runs

## Summary
DCGM Diagnostics, formerly the NVIDIA Validation Suite, runs `dcgmi diag -r` at four levels; a higher one adds tests that load or stress the GPU.

## Details
- `-r` takes a level 1 to 4, or test names as a comma-separated list; higher levels include the lower ones.
- Level 1 runs `software`; the page does not say it runs no workload, so it is not called safe.
- Level 2 adds `pcie`, `memory`, `memory_bandwidth`; `pcie` stresses host-to-GPU and GPU-to-GPU traffic.
- Level 3 adds `diagnostic`, `targeted_stress`, `targeted_power`, `nvbandwidth` and `nccl_tests`; `diagnostic` stresses the GPU with heavy power draw.
- Level 4 adds `memtest` and `pulse`; `pulse` makes power fluctuate to create current spikes on the board.
- Running diagnostics, DCGM by default drops privileges to an unprivileged account; with the nvidia-dcgm service active, `-r 4` can fail writing logs; the page offers two workarounds, one stops and restarts nvidia-dcgm (human step).
- `dcgmi health` and `dcgmi nvlink` output: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `dcgmi diag -h` | unverified |

## Pitfalls
- No level is called non-invasive: `pcie` stresses links, `diagnostic` draws heavy power, `pulse` spikes power; run levels 2 to 4 only with consent.
- Human step: stopping or restarting nvidia-dcgm interrupts it.
- The page says nouveau must not run and should be blacklisted: human step.

## Related
- gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci: find the device and driver

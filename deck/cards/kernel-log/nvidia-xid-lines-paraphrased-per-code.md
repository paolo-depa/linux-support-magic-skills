---
id: nvidia-xid-lines-paraphrased-per-code
title: NVIDIA Xid lines paraphrased per code
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [grep, nvidia-smi]
artifacts: [kernel-log, log]
symptoms: [NVRM: Xid, Xid 79 GPU has fallen off the bus, Xid 63]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# NVIDIA Xid lines paraphrased per code

## Summary
The driver logs `NVRM: Xid` lines to the kernel log buffer; the number after the colon names the error, the rest is its data.

## Details
- The lines also reach the journal and files such as `/var/log/messages` or `/var/log/syslog` per distribution, not checked; `<LOGFILE>` is such a file.
- Search `NVRM: Xid`; the first Xid follows a line with the GPU GUID and device IDs.
- After `Xid` the parenthesis is the PCI bus, device and function (bare or `PCI:` prefix); the number after the colon is the id, rest id-specific.
- Read the id in NVIDIA's catalog (Ampere+; older GPUs: another page) and each action key; a rule needs the full combination. Keys below are the in-operation column; the investigatory column can differ.
- 13 graphics exception: application fault; key RESTART_APP.
- 31 page fault: an MMU fault, often an app bug; key RESTART_APP.
- 48 double bit ECC: an uncorrectable error; `nvidia-smi` shows an ECC summary.
- 63, 64 remap: 63 an ECC error handled, key RESET_GPU_DEFERRED; 64 a failure, key RESET_GPU.
- 79 off the bus: unreachable over PCI Express, often a link failure; key CONTACT_SUPPORT.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep "NVRM: Xid" <LOGFILE>` | unverified |

## Pitfalls
- NVIDIA text only; package names, per-family log paths and releases: not checked.
- Both line shapes are real; take neither as the sole form.
- `nvidia-bug-report.sh`: human step, run as root, writes a file.

## Related
- log-text-file-filtering-grep-awk: searching a log file
- log-journalctl-filter-flags: reading the journal
- pcie-aer-error-report-lines: the PCI log Xid 79 points at
- nvidia-gpu-ecc-and-page-retirement-nvidia-smi-evidence: ECC counters behind Xid 48, 63, 64
- gpu-cxl-and-infiniband-adapters-find-by-pci-class-with-lspci: find the GPU by PCI class

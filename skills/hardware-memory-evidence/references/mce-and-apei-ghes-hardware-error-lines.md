---
id: mce-and-apei-ghes-hardware-error-lines
title: Read x86 machine-check and APEI firmware-first error lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [Machine check events logged, Fatal machine check, Hardware error from APEI]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read x86 machine-check and APEI firmware-first error lines

## Summary
A machine check is the CPU reporting a hardware fault; an APEI report is the platform reporting one to the kernel. The lines give raw status or a severity word, not a cause.

## Details
- Texts in the cached `arch/x86/kernel/cpu/mce/core.c` at v5.14 to v6.12; no v4.18 file is cached: rhel8 base not checked.
- `CPU <N>: Machine Check[ Exception]: <MCGSTATUS> Bank <B>: <STATUS>`: CPU, global status, bank, bank status; bit meanings not checked.
- `Machine check: <TEXT>` comes only from the panic path, after the records; the panic reason starts `Fatal machine check`.
- `Machine check events logged`: the cached code allows two per minute; a missing line proves nothing.
- `Uncorrected hardware memory error in user-access at <ADDR>`: uncorrected error on a user address, hex without `0x`.
- APEI: `Hardware error from APEI Generic Hardware Error Source: <N>` (`<N>` is the source id), then `event severity: <WORD>` and `section_type: <KIND>` (`memory error`, `PCIe error`).
- Severity words in the cached `cper.c`, all seven tags: `recoverable`, `fatal`, `corrected`, `info`.
- The cached `ghes.c`, all seven tags, queues a memory section for memory-failure and a PCIe section for AER recovery.
- firmware-first meaning and eMCA2, MSMI text: no local source, unverified.
- if `event severity: corrected` -> the platform classified it as corrected; the kernel repeats the word.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "[Mm]achine [Cc]heck"` | unverified |
| all | `journalctl -k -g "Hardware error from APEI"` | unverified |

## Pitfalls
- A `HW_ERR` macro prefixes most of these lines; its header is not cached: prefix text not checked.
- `mcelog`, `rasdaemon`: per family n/a: not checked.
- Base tags only; a backport can print other text.

## Related
- edac-memory-ce-and-ue-lines-and-counters: the memory-controller CE and UE counters
- kernel-taint-flags-decode: the taint letter a machine check sets

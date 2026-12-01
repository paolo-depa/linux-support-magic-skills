---
id: pie-address-to-file-offset-in-a-core
title: Rebase a PIE address from a core to a file address and symbol
topic: binary-analysis
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, readelf, eu-unstrip, addr2line, nm]
artifacts: [core, binary]
symptoms: [rip 0x55555555 which function, PIE load address in core, rebase address from core, ?? () in a PIE core]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Rebase a PIE address from a core to a file address and symbol

## Summary
A position-independent executable (PIE) loads at a base chosen per run, so `rip` in a core is not an address `nm` knows. Take the base from the core's mapping table, rebase, and look the result up in the file.

## Details
- Evidence: my own test programs, one Tumbleweed host (gdb 17.2, binutils 2.47).
- `<BIN>` made `<CORE>`; `<IP>` is `rip`; `<BASE>` the start of the lowest mapping of `<BIN>`; `<FADDR>` the address as `nm` and the VirtAddr column show it (not a file offset).
- Mapping table: gdb `info proc mappings`, `readelf -n <CORE>` (NT_FILE note), `eu-unstrip -n --core`.
- if `readelf -h <BIN>` shows Type DYN -> `<FADDR>` = `<IP>` - `<BASE>` + VirtAddr of the first LOAD row of `readelf -l -W <BIN>` (0 for a usual PIE).
- seen: `<BASE>` 0x564b249a8000 and `<IP>` 0x564b249a9135, or (gdb, randomization off) 0x555555554000 and 0x555555555135: both give 0x1135, set_field+12. `<IP>`'s mapping had Offset 0x1000; the formula held.
- seen: a shared object linked with `-Wl,-Ttext-segment=0x10000000` was mapped at 0x10000000: `<IP>` was already `<FADDR>`; subtracting `<BASE>` alone gave a wrong 0x1105.
- if Type is EXEC -> no subtraction (seen: 0x401142, set_field 0x401136).
- if you need a file offset -> both steps of the card in Related.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb -batch -iex "set debuginfod enabled off" -ex "info proc mappings" <BIN> <CORE>` | unverified |
| all | `readelf -n <CORE>` | man |
| all | `eu-unstrip -n --core <CORE>` | unverified |
| all | `readelf -l -W <BIN>` | man |
| all | `addr2line -f -e <BIN> <FADDR>` | unverified |

## Pitfalls
- 0x555555554000 is gdb's no-randomization base here, not a rule.
- A gdb-made core's NT_FILE said `Page size: 1`; kernel-written core: not checked.
- `<BIN>` must be the build that crashed: compare build-ids.

## Related
- segfault-ip-to-library-offset: the same mapping from a log line and /proc maps

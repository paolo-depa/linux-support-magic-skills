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
verified: lab
risk: read-only
updated: 2026-12-15
lab_record: [20261215-091dd1ac, 20261215-0c6a32e4, 20261215-194c8427, 20261215-1e160091, 20261215-237aab36, 20261215-248a4a7e, 20261215-253caf69, 20261215-287bc566, 20261215-30436d1b, 20261215-62b8fe74, 20261215-654c982e, 20261215-9771b15b, 20261215-98904a7e, 20261215-c73b470e, 20261215-e061ac6d]
---

# Rebase a PIE address from a core to a file address and symbol

## Summary
A position-independent executable (PIE) loads at a base chosen per run, so `rip` in a core is not an address `nm` knows. Take the base from the core's mapping table, rebase, look the result up in the file.

## Details
- Evidence: my own test programs, one Tumbleweed host (gdb 17.2, binutils 2.47).
- `<BIN>` made `<CORE>`; `<IP>` is `rip`; `<BASE>` the start of the lowest mapping of `<BIN>` (mapping table: Commands rows 1 to 3); `<FADDR>` the address as `nm` and the VirtAddr column show it (not a file offset).
- if `readelf -h <BIN>` shows Type DYN -> `<FADDR>` = `<IP>` - `<BASE>` + VirtAddr of the first LOAD row of `readelf -l -W <BIN>` (0 for a usual PIE).
- seen: `<BASE>` 0x564b249a8000 and `<IP>` 0x564b249a9135, or (gdb) 0x555555554000 and 0x555555555135: both give 0x1135, set_field+12.
- if Type is EXEC -> no subtraction.
- if you need a file offset -> both steps of the card in Related.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb -batch -iex "set debuginfod enabled off" -ex "info proc mappings" <BIN> <CORE>` | lab |
| all | `readelf -n <CORE>` | lab |
| all | `eu-unstrip -n --core <CORE>` | lab |
| all | `readelf -l -W <BIN>` | lab |
| all | `addr2line -f -e <BIN> <FADDR>` | lab |

## Pitfalls
- 0x555555554000 is gdb's no-randomization base here, not a rule.
- NT_FILE said `Page size: 1` in a gdb-made core and `Page size: 4096` in kernel-written cores on four lab guests.
- `<BIN>` must be the build that crashed: compare build-ids.

## Related
- segfault-ip-to-library-offset: the same mapping from a log line and /proc maps

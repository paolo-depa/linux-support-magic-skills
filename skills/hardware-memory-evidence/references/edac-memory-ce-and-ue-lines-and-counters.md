---
id: edac-memory-ce-and-ue-lines-and-counters
title: Read EDAC memory CE and UE lines and their counters
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [CE on CPU_SrcID, syndrome 0x, ce_count, ue_count]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read EDAC memory CE and UE lines and their counters

## Summary
An EDAC driver prints one line per memory error, `CE` for a corrected report and `UE` for the other types, and keeps counters. The line names the DIMM label and page.

## Details
- Texts in the cached `drivers/edac/edac_mc.c`, read at all seven tags.
- `<N> CE <MSG> on <LABEL> (<LOCATION> page:0x<PFN> offset:0x<OFF> grain:<GRAIN> syndrome:0x<SYN>[ - <DETAIL>])`: `<N>` counts that one report; `<LABEL>` is DIMM labels, `any memory` or `unknown memory`; `<LOCATION>` layer positions; grain unit not checked. The UE form has no syndrome field.
- v4.18 builds the page group before the print, v5.14 and later put it in the format string; same fields.
- v5.14 and later: a matched DIMM adds to `ce_count` or `ue_count`; with no match the controller's `ce_noinfo_count` or `ue_noinfo_count` grows. v4.18: per-layer arrays, noinfo counters when per-layer reporting is off. The point between v4.18 and v5.14 is not provable.
- Switches in the cached file: `edac_mc_get_log_ce`, `edac_mc_get_log_ue`, `edac_mc_get_panic_on_ue`; the last panics with the same fields, no count.
- Counters appear under `/sys/devices/system/edac/mc/`; path unverified, its source file is not cached.
- if a UE line appears -> the report was not typed corrected; what the kernel does with the page is outside this card.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g " CE "` | unverified |
| all | `journalctl -k -g " UE "` | unverified |

## Pitfalls
- The controller prefix of these lines comes from a header that is not cached: match on the body fields.
- Counters count events, not health: no value here decides a replacement; no threshold is set.
- `rasdaemon`, `ras-mc-ctl`, `edac-util`: flags, packages and defaults per family are n/a: not checked.
- Base tags only; a backport can label or count differently.

## Related
- mce-and-apei-ghes-hardware-error-lines: the CPU-side record of the same fault
- log-counting-and-deduplicating-messages: counting a line that keeps repeating

---
id: stripped-binary-crash-without-symbols
title: Name the crashing function of a stripped binary from a core
topic: binary-analysis
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, readelf, addr2line]
artifacts: [core, binary]
symptoms: [bt shows ?? () frames, No symbol matches $pc, core from a stripped binary, which function crashed without symbols]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Name the crashing function of a stripped binary from a core

## Summary
A stripped file lost its `.symtab`, so gdb on a core prints `?? ()` for its code. The instruction and its offset remain: an unstripped build with the same build-id turns the offset into function and line.

## Details
- Evidence: my own test programs, one Tumbleweed host (gdb 17.2, binutils 2.47). `<BIN>` is the stripped file that made `<CORE>`, `<FULL>` an unstripped build, `<FADDR>` the crash address minus the load base (PIE card in Related; non-PIE: the address itself).
- seen, stripped PIE: every own frame in `bt` was `?? ()`, `info symbol $pc` said `No symbol matches $pc.`, `nm <BIN>` said `no symbols`, `x/i $pc` still showed `movq $0x7,0x18(%rax)`.
- `.dynsym` survives a strip: in a stripped library gdb named the exported `lib_go ()` and printed `?? ()` for a static function after an exported one that crashed.
- step 1: `readelf -n` of `<BIN>` and `<FULL>` must show one build-id (seen: strip kept it).
- step 2: `addr2line -f -e <FULL> <FADDR>` printed function and `file.c:line` for a `-g` build; the stripped file gave `??` and `??:0`.
- if the ids differ -> the name is not trustworthy; other builds have other offsets.
- if no `<FULL>` exists -> keep `x/i` and `<FADDR>`; ask the build owner for that build-id.
- gdb can find `<FULL>` itself in a `.build-id` tree: `-iex "set debug-file-directory <DIR>"` named frame and line; as `-ex` it did not (card in Related).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `readelf -n <BIN>` | man |
| all | `gdb -batch -iex "set debuginfod enabled off" -ex "bt" -ex 'x/i $pc' <BIN> <CORE>` | unverified |
| all | `addr2line -f -e <FULL> <FADDR>` | unverified |

## Pitfalls
- A named frame under an `?? ()` frame is the caller, not the crash site: resolve frame #0 by offset.

## Related
- pie-address-to-file-offset-in-a-core: base and file address with numbers
- gdb-core-missing-libraries-and-sysroot: `-iex` order for a debug-file tree

---
id: disassemble-around-the-crash-pc
title: Disassemble around the crash pc of a user-space core with gdb and objdump
topic: binary-analysis
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, objdump]
artifacts: [core, binary]
symptoms: [disassemble the crashing function, No function contains program counter for selected frame]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Disassemble around the crash pc of a user-space core with gdb and objdump

## Summary
After a core names the faulting `$pc`, the code around it shows what the program was doing. gdb reads core and executable; objdump only the executable. Kernel dumps use crash.

## Details
- Evidence: gdb 17.2, objdump 2.47, one host, test programs. `<BIN>` is the executable, `<CORE>` its core, `<START>` and `<STOP>` addresses, `<N>` a count.
- gdb `disassemble` alone prints the function around `$pc`, marked `=>`; `/s` adds source, `/r` raw bytes; `<START>,<STOP>` gives a range.
- `x/<N>i $pc` lists forward, `x/-<N>i $pc` backward; on a stripped executable the backward form gave only `No line number information`.
- `info line *$pc` gave the source line; `info symbol $pc` gave `crash + 11 in section .text of <BIN>` or, stripped, `No symbol matches $pc.`
- if gdb says `No function contains program counter for selected frame.` -> no symbol covers `$pc`; use `x/<N>i $pc` or a range.
- objdump: `-d --start-address=<START> --stop-address=<STOP>`; `-S` adds source (none without `-g`); `-M intel` Intel syntax.
- objdump prints file addresses: in a PIE under gdb `$pc` was 0x555555555134 and objdump had it at 0x1134.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb --batch --nx -ex 'disassemble /s' <BIN> <CORE>` | unverified |
| all | `gdb --batch --nx -ex 'x/<N>i $pc' -ex 'info line *$pc' <BIN> <CORE>` | unverified |
| all | `objdump -d --start-address=<START> --stop-address=<STOP> <BIN>` | unverified |

## Pitfalls
- A start inside an instruction decodes plausibly wrong: both tools showed `movl` for the tail of a `movq`. Start at a function start.
- A stop inside an instruction made objdump print `rex.W` and `.byte`.
- With another build, gdb 17.2 warned `core file may not match specified executable file.`; objdump cannot warn and showed that build's code.

## Related
- crash-disassemble-and-symbols: the same job on a kernel dump
- segfault-ip-to-library-offset: runtime address to file address

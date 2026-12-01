---
id: kernel-bug-at-line-and-report-fields
title: Read the kernel BUG at line and the invalid opcode oops after it
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, grep]
artifacts: [kernel-log, source]
symptoms: [kernel BUG at file line, Kernel BUG at verbose debug info unavailable, invalid opcode 0000 SMP, cut here kernel BUG]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the kernel BUG at line and the invalid opcode oops after it

## Summary
A BUG() or BUG_ON() in kernel code makes x86 take an invalid-instruction trap. lib/bug.c prints `kernel BUG at <FILE>:<LINE>!`, then traps.c dies with an `invalid opcode` oops. The line names the source statement of the crashed build.

## Details
- `<FILE>` and `<LINE>` come from the bug-table entry that lib/bug.c finds for the trapping address (how the table is filled: not checked): open them in the source of the exact crashed build.
- the handler looks for a UD2 opcode at RIP (v4.18 also UD0); RIP in the oops is that instruction (inferred: the WARN path steps over it).
- the headline after it is `invalid opcode: <ERR> [#<N>] ...`, with `Oops: ` in front at v6.12 only.
- if `Kernel BUG at <SYMBOL> [verbose debug info unavailable]` (capital K, no file; `%pB` symbol format not checked) -> the build lacks CONFIG_DEBUG_BUGVERBOSE; map the symbol with the address-to-source-line card named in Related.
- a cut-here marker line comes first (its text is in a header not cached). A WARN entry of the same table prints `WARNING: CPU: <N> PID: <P> at <FILE>:<LINE>` instead and the kernel continues.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep -n -i -F -B 1 -A 12 "kernel bug at" <LOG>` | man |
| all | `journalctl -k -g "kernel BUG at"` | unverified |

`<LOG>`: a saved kernel log file.

## Pitfalls
- An `invalid opcode` oops with no `kernel BUG at` line is not proof of BUG(): lib/bug.c prints nothing when the address has no bug-table entry.
- v4.18 (RHEL 8 base): the marker is printed for BUG only and has no suppress flag. Both `kernel BUG at` wordings read the same at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- oops-address-to-source-line: RIP and call-trace offsets to source lines
- x86-general-protection-fault-line-fields: another oops headline, same trailer

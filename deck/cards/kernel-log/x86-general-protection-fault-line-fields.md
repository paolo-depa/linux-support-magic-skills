---
id: x86-general-protection-fault-line-fields
title: Read the general protection fault headline of an x86 kernel oops
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, grep]
artifacts: [kernel-log, source]
symptoms: [general protection fault probably for non-canonical address, segment-related general protection fault, general protection fault maybe for address]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the general protection fault headline of an x86 kernel oops

## Summary
An unhandled general protection fault in x86_64 kernel code prints as `general protection fault...: <ERR> [#<N>] ...` (traps.c builds the text, dumpstack.c prints it). The wording says whether the kernel could guess the address involved.

## Details
- `<ERR>` is four hex digits (error code masked to 16 bits); `[#<N>]` counts oopses since boot.
- `<ERR>` nonzero -> `segment-related general protection fault`; what the number encodes: not checked.
- `<ERR>` zero and the instruction at RIP decodes with a memory operand whose address can be computed -> `general protection fault, probably for non-canonical address 0x<A>` or `general protection fault, maybe for address 0x<A>` (`<A>` is that address in hex); else plain `general protection fault`.
- if `probably for non-canonical address` -> the decoded operand is outside the canonical range; check the registers for it.
- if `maybe for address` -> the operand is canonical, so `0x<A>` is a lead, not the cause.
- after the oops: TAINT_DIE is set; `Fatal exception` panic if panic_on_oops, `Fatal exception in interrupt` in interrupt context.
- a kernel fault with an exception-table fixup logs nothing here.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep -n -F -A 3 "general protection fault" <LOG>` | man |
| all | `journalctl -k -g "general protection fault"` | unverified |

`<LOG>`: a saved kernel log file.

## Pitfalls
- v4.18 (RHEL 8 base) prints only plain `general protection fault`; the other three wordings exist from v5.14 (first release between: not checked).
- v6.12 puts `Oops: ` before the headline; v4.18 to v6.8 do not.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- x86-user-trap-lines-ip-sp-error: the user-mode form of this fault
- oops-address-to-source-line: RIP to source line
- kernel-taint-flags-decode: the taint left by an oops

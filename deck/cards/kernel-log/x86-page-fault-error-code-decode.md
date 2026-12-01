---
id: x86-page-fault-error-code-decode
title: Decode the x86 page-fault error code in segfault and oops lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [grep]
artifacts: [kernel-log, source]
symptoms: [#PF error_code not-present page, permissions violation, protection keys violation, segfault at ip sp error]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Decode the x86 page-fault error code in segfault and oops lines

## Summary
The CPU reports why a page fault happened as a bitmask. The kernel prints it as `error <ERR>` (hex) in the segfault line and, in the oops text of the tags v5.14 to v6.12, as `#PF: error_code(0x<ERR>) - <class>`. Bit numbers come from a kernel header.

## Details
- bit numbers (`<KERNEL_SRC>`, the source of the logged kernel, file arch/x86/include/asm/trap_pf.h; same text at v5.14, v5.15, v6.1, v6.4): PROT 0, WRITE 1, USER 2, RSVD 3, INSTR 4, PK 5, SGX 15. v6.8 and v6.12 add SHSTK 6; v6.12 adds RMP 31.
- example: `error 14` is hex 0x14, bits 2 and 4: a user-mode instruction fetch from a page that is not present.
- v4.18: that header is not cached, so its bit numbers are not checked; arch/x86/mm/fault.c there uses the names PROT, WRITE, USER, RSVD, INSTR, PK.
- class text (v5.14 to v6.12): PROT clear -> `not-present page`; else RSVD -> `reserved bit violation`; else PK -> `protection keys violation`; v6.12 only: else RMP -> `RMP violation`; else `permissions violation`.
- access line `#PF: <user|supervisor> <instruction fetch|write access|read access> in <user|kernel> mode`: fetch wins over write; the first word follows the USER flag, the last comes from the registers.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `grep -n "X86_PF_" <KERNEL_SRC>/arch/x86/include/asm/trap_pf.h` | unverified |

## Pitfalls
- v4.18 (RHEL 8 base) has no `#PF:` lines, only the older headline; the first release with them lies between v4.18 and v5.14 (not checked).
- In the segfault line the USER flag is always set and a user access above the user address range also gets PROT, so PROT there does not prove the page exists.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- segfault-line-fields-and-visibility: the user-space line that carries this code
- x86-page-fault-oops-extra-lines: IDT, GDT, NX and SMEP lines around the headline

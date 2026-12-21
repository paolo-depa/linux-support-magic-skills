---
id: x86-page-fault-oops-extra-lines
title: Extra lines in an x86 page-fault oops - NX, SMEP, IDT, GDT, LDTR and TR
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [kernel tried to execute NX-protected page, unable to execute userspace code SMEP, IDT GDT limit LDTR TR]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Extra lines in an x86 page-fault oops - NX, SMEP, IDT, GDT, LDTR and TR

## Summary
Around the `BUG:` headline of an x86_64 kernel page fault, arch/x86/mm/fault.c can print extra lines. They separate a bad jump into data or user memory from a wrong CPU table.

## Details
- if the fault is an instruction fetch, one of two lines can precede the headline (same text at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12):
- `kernel tried to execute NX-protected page - exploit attempt? (uid: <UID>)` -> the target page is mapped and not executable.
- `unable to execute userspace code (SMEP?) (uid: <UID>)` -> the target page is executable, its top-level entry is user-accessible and SMEP is on in CR4.
- if the oops access line says supervisor but its mode word says user (the access line is explained in the error-code card named in Related) -> the fault came while the CPU delivered an exception from user code; the handler's comment names wrong permissions on IDT, GDT, LDT, TSS, kernel or IST stack.
- that case adds `IDT: 0x<A> (limit=0x<L>) GDT: 0x<A> (limit=0x<L>)`, then for `LDTR` and `TR` one line each: `<NAME>: NULL`, `<NAME>: 0x<IDX> -- out of bounds`, `<NAME>: 0x<IDX> -- GDT entry is not readable` or `<NAME>: 0x<IDX> -- base=0x<B> limit=0x<L>`. `<NAME>` is LDTR or TR; `<A>`, `<L>`, `<IDX>`, `<B>` are hex values; `<UID>` is the current task's uid.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "NX-protected page"` | unverified |

## Pitfalls
- The IDT, GDT, LDTR and TR lines read the same at v5.14 to v6.12 and are absent at v4.18; the first release with them is not checked.
- v6.12 also reads a no-execute attribute from the page-table walk for both tests; v4.18 and v5.14 use the page entry only.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- x86-page-fault-error-code-decode: how the access line and class are chosen
- oops-address-to-source-line: headline wording per release and the RIP line

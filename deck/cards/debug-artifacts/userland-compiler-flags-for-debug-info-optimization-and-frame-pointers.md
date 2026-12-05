---
id: userland-compiler-flags-for-debug-info-optimization-and-frame-pointers
title: Compiler flags for debug info
topic: debug-artifacts
type: reference
families: [rhel, debian]
releases: [rhel8, rhel9, rhel10, debian12]
arch: [x86_64]
tools: [gcc, readelf, rpm]
artifacts: [binary, debuginfo]
symptoms: [no frame pointer, optimized out variable, DW_AT_producer]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Compiler flags for debug info

## Summary
Debug info and frame pointers are fixed when a program is compiled. The default flags of the build system decide what a given binary has.

## Details
- `<SRC>` source file; `<BIN>` executable or library.
- `-g` native debug info (`-ggdb`, `-gdwarf-<N>` (`<N>` the DWARF version) variants); no `-O` skips debug passes, so `-Og -g`.
- `-fomit-frame-pointer` drops it where not needed, on by default from `-O1` up; `-fno-omit-frame-pointer` may still omit it in leaf functions on some targets; x86 `-momit-leaf-frame-pointer` can hurt debugging.
- `-fdebug-prefix-map=old=new` rewrites paths; gdb may need mapping.
- `-grecord-gcc-switches` writes options to `DW_AT_producer`; default on gcc 16.2.1.
- No `-g` link can still show `.debug_info` from C start files; read the `DW_AT_producer` next to the `DW_AT_name` of `<SRC>`.
- Defaults: CentOS Stream redhat-rpm-config (a stand-in for rhel 8-10, not RHEL itself) `-O2 -g -grecord-gcc-switches`, no `-fno-omit-frame-pointer` below rhel 11; Debian `-g -O2`/`-O0 noopt`; this host `-O2 -g`.

CONFIRM WITH HUMAN: the gcc row writes `<BIN>`; run it in a scratch directory.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gcc -Og -g -fno-omit-frame-pointer -o <BIN> <SRC>` | unverified |
| all | `readelf --debug-dump=info --debug-dump=no-follow-links <BIN>` | unverified |
| rhel | `rpm --eval '%optflags'` | unverified |
| debian | `dpkg-buildflags --get CFLAGS` | unverified |

## Pitfalls
- With `-O`, declared variables may not exist; optimized output is debuggable.
- SLES and Ubuntu flags: not checked.

## Related
- dwarf-sections-and-split-debug-files: split
- build-id-links-binary-core-and-debug-file: build-id
- stripped-binary-crash-without-symbols: frames
- rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: optflags
- debuild-dh-strip-dbgsym-packages-and-deb-build-options: dpkg-buildflags

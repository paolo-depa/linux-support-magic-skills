---
id: gdb-core-missing-libraries-and-sysroot
title: Load shared libraries for a core from another host
topic: process-core
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb]
artifacts: [core, binary, debuginfo]
symptoms: [Could not load shared library symbols, Do you need set solib-search-path, sharedlibrary shows (*), exec file is newer than core file]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Load shared libraries for a core from another host

## Summary
A core records where its libraries were mapped when it was written. If those files are gone, gdb loads no symbols for them; pointing gdb at copies fixes that, and setting it before the core is read is the safe order.

## Details
- `<BIN>` the executable, `<CORE>` the core file, `<SYSROOT>` a tree holding copies of the libraries, `<DIR>` a directory of libraries or debug files; output: one host, gdb 17.2.
- `info sharedlibrary` lists `From`, `To`, `Syms Read` and the path: `No` with blank addresses means the file was not read, `Yes (*)` symbols without debug information.
- an absent library gives `warning: Could not load shared library symbols for <PATH>.` and `Do you need "set solib-search-path" or "set sysroot"?`.
- `set solib-search-path <DIR>` finds a library by file name there; the moved test library loaded from the copy.
- `set sysroot <SYSROOT>` prefixes the name in the table: the test showed `/lib64/libc.so.6` and loaded `<SYSROOT>/lib64/libc.so.6`; a copy only under `/usr/lib64/` was not used. Set with `-ex` after loading, the opening lines still showed `??`; `-iex` avoids that.
- `set debug-file-directory <DIR>` with `<DIR>/.build-id/<2 hex>/<rest>.debug` resolved a stripped executable with `-iex` only; with `-ex` frames stayed `?? ()`.
- `warning: exec file is newer than core file.` -> the executable changed after the core; it may be another build.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `gdb> info sharedlibrary` | unverified |
| all | `gdb> set solib-search-path <DIR>` | unverified |
| all | `gdb> set sysroot <SYSROOT>` | unverified |
| all | `gdb -iex 'set sysroot <SYSROOT>' <BIN> <CORE>` | unverified |

## Pitfalls
- A sysroot also prefixes the executable's recorded path; gdb warned it could not open it although `<BIN>` was given. Library and debug-file packaging per family: not checked.

## Related
- gdb-open-a-core-and-read-the-crash-frame: the faulting frame

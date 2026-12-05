---
id: rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros
title: Build debuginfo and debugsource RPMs
topic: debug-artifacts
type: howto
families: [rhel, sles]
releases: [all]
arch: [x86_64]
tools: [rpmbuild, rpm, find-debuginfo, debugedit]
artifacts: [debuginfo, build]
symptoms: [no debuginfo package, empty debugsource, _build_id_links]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Build debuginfo and debugsource RPMs

## Summary
rpmbuild splits debug data into `-debuginfo` and `-debugsource` packages.

## Details
- `<SPEC>` spec, `<SRPM>` source, `<TOPDIR>` tree, `<RPM>` pkg.
- `-bb` binaries; `--rebuild <SRPM>`; `--nodebuginfo` no debuginfo.
- A `gcc %{optflags}` build from a spec with `%setup` made hello, -debuginfo and -debugsource (rpm 4.20.1, this host); a spec with no `%setup` and no `%debug_package` made no debug packages there.
- debuginfo: `/usr/lib/debug` `.debug` and `.build-id/<NN>/<REST>`; debugsource `/usr/src/debug/hello-1`; `<NN>` the first two build-id hex digits, `<REST>` the others.
- Provides `debuginfo(build-id) = <ID>` (`<ID>` the build-id) matching `readelf -n`.
- `%_build_id_links`: none/alldebug/separate/compat; host alldebug; upstream compat.
- `%_no_recompute_build_ids 1` keeps linker id; `%_missing_build_ids_terminate_build` fails id-less ELF (CentOS Stream).
- find-debuginfo `--strict-build-id`, `-m`, `-i`, `-n`, `--run-dwz` (script `find-debuginfo.sh` in rpm 4.14.3, `find-debuginfo` in 4.20.1).
- `%_include_minidebuginfo` adds `.gnu_debugdata`; debugedit `-b`/`-d` rewrite, `-i` recompute.

CONFIRM WITH HUMAN: rpmbuild writes under `<TOPDIR>` and may run package scripts; build only trusted sources.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `rpmbuild --define "_topdir <TOPDIR>" -bb <SPEC>` | unverified |
| all | `rpm -qp --provides <RPM>` | unverified |
| debian | n/a: use debuild and dh_strip | none |

## Pitfalls
- Upstream `%_build_id_links` is compat; this host sets alldebug.
- rpm version per release: not checked.

## Related
- debuginfo-package-per-family: install
- build-id-links-binary-core-and-debug-file: concept
- dwarf-sections-and-split-debug-files: split
- debuild-dh-strip-dbgsym-packages-and-deb-build-options: the Debian builder
- userland-compiler-flags-for-debug-info-optimization-and-frame-pointers: optflags
- kernel-debuginfo-package-contents-vmlinux-and-module-files: what the package installs

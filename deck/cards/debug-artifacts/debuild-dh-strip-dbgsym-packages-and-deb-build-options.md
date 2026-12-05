---
id: debuild-dh-strip-dbgsym-packages-and-deb-build-options
title: Build Debian debug packages with debuild and dh_strip
topic: debug-artifacts
type: howto
families: [debian]
releases: [debian12, debian13]
arch: [x86_64]
tools: [debuild, dh_strip, dpkg, dpkg-buildflags, file]
artifacts: [debuginfo, build]
symptoms: [no dbgsym package, Could not find the BuildID, nostrip noautodbgsym]
verified: unverified
risk: intrusive
updated: 2026-12-04
---

# Build Debian debug packages with debuild and dh_strip

## Summary
debuild builds a package; dh_strip splits debug data into `-dbgsym`.

## Details
- `<DEB>` built `.deb`/`.ddeb`.
- `debuild -us -uc -b`: unsigned binary build (`-b` from dpkg-buildpackage).
- debuild keeps TERM, HOME, LOGNAME, locale, DEB_* and FLAGS; resets PATH.
- dh_strip makes `-dbgsym`; `nostrip` stops both; `noautodbgsym` stops only dbgsym, keeps links.
- dbgsym: `usr/lib/debug/.build-id/<NN>/<REST>.debug` via `objcopy --only-keep-debug`; `<NN>` first two build-id digits, `<REST>` rest.
- No build-id: warning `Could not find the BuildID`, and the file is skipped for the dbgsym package (debhelper source).
- `DEB_BUILD_OPTIONS`: `noopt` (`-O0`) and `nostrip` are Debian policy tags; policy recommends it. dh_strip reads `noautodbgsym`, alias `noddebs`.
- `dpkg -c <DEB>` lists contents; `file <DEB>` says `Debian binary package` for a package file (file 5.48, this host); `dpkg-buildflags --get CFLAGS`.
- dbgsym packages are named `<NAME>-dbgsym` (`<NAME>` the package) and live in the `debian-debug` archive; `find-dbgsym-packages` from debian-goodies names those a binary needs.

CONFIRM WITH HUMAN: debuild runs the package's `debian/rules` and writes a build log to the parent directory (`../<package>_<version>_<arch>.build`); build only trusted sources.

## Commands

| Family | Command | Verified |
| - | - | - |
| debian | `debuild -us -uc -b` | unverified |
| debian | `dpkg -c <DEB>` | unverified |
| debian | `dpkg-buildflags --get CFLAGS` | unverified |
| all | `file <DEB>` | unverified |
| rhel | n/a: use rpmbuild | none |
| sles | n/a: use rpmbuild | none |

## Pitfalls
- A package may ignore a `DEB_BUILD_OPTIONS` word.
- Ubuntu ddebs: not checked.

## Related
- debuginfo-package-per-family: install side
- build-id-links-binary-core-and-debug-file: build-id
- dwarf-sections-and-split-debug-files: split
- rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: the RPM builder

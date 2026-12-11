---
id: rpm-database-check-on-a-copy-before-rebuild
title: Check an rpm database copy before a rebuild
topic: packages
type: howto
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [rpm, rpmdb]
artifacts: [kernel-log]
symptoms: [rpmdb damaged, cannot open Packages database, rpmdb corrupted]
verified: unverified
risk: disruptive
updated: 2026-12-02
lab_record: [20261209-33acecf7, 20261209-f602b9aa, 20261210-8a7be7b6, 20261210-dc03d0b9]
---

# Check an rpm database copy before a rebuild

## Summary
On one host the rpm database is not at the path rpm(8) names. Ask rpm for the path, copy the directory and check the copy before any rebuild.

## Details
- `<DBDIR>` is the rpm database directory; `<COPY>` a copy of it.
- rpm(8) names the default path `/var/lib/rpm`; `rpm --eval '%_dbpath %_db_backend'` printed `/usr/lib/sysimage/rpm ndb` on one host (rpm 4.20.1). Other releases: not checked.
- `rpmdb --verifydb` performs a low-level integrity check (man rpmdb); `--rebuilddb` rebuilds the indices from the installed package headers (man rpmdb).
- if `--verifydb` exits 0 with no output -> it reported no integrity error on that directory.
- if the copy lists fewer packages than the live database -> copy again; `--verifydb` on an empty directory also exited 0 on that host.

## Commands
CONFIRM WITH HUMAN: `rpmdb --rebuilddb` rebuilds the indices of the live database; check a copy first.

| Family | Command | Verified |
| - | - | - |
| rhel | `rpm --eval '%_dbpath %_db_backend'` | lab |
| sles | `rpm --eval '%_dbpath %_db_backend'` | lab |
| rhel | `cp -a <DBDIR> <COPY>` | unverified |
| sles | `cp -a <DBDIR> <COPY>` | unverified |
| rhel | `rpmdb --verifydb --dbpath <COPY>` | unverified |
| sles | `rpmdb --verifydb --dbpath <COPY>` | unverified |
| rhel | `rpm --dbpath <COPY> -qa` | lab |
| sles | `rpm --dbpath <COPY> -qa` | lab |
| debian | `dpkg --audit` | man |
| rhel | `rpmdb --rebuilddb` | unverified |
| sles | `rpmdb --rebuilddb` | unverified |

## Pitfalls
- Path and backend per release are not checked.
- rpm tools are not checked on debian; `dpkg --audit` checks for broken packages (cache: debian_13 dpkg help).

## Related
- lsof-and-fuser-find-holders-of-a-file-or-mount: who holds the database files

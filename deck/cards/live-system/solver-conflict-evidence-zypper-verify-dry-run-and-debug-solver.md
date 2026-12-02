---
id: solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver
title: Collect solver conflict evidence with zypper dry-run
topic: live-system
type: howto
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [zypper, dnf, dpkg]
artifacts: [kernel-log]
symptoms: [dependency conflict, zypper verify, solver test case, nothing provides]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Collect solver conflict evidence with zypper dry-run

## Summary
Capture what the solver objects to. A dry run and a solver test case install or remove no packages.

## Details
- `zypper verify` checks whether dependencies of installed packages are satisfied (man zypper).
- `--dry-run` tests the repair without doing anything to the system (man zypper); start here.
- `--debug-solver` writes a solver test case to `/var/log/zypper.solverTestCase` and installs nothing (man zypper).
- `--no-allow-vendor-change` controls whether the vendor of installed packages may change (man zypper).
- `dnf check` looks for problems in the package database and `dpkg --audit` for broken packages (cache: dnf and dpkg help); they are not the same test as `zypper verify`.
- if the dry run proposes a removal -> do not apply it; add `--debug-solver` and keep the test case.

## Commands
CONFIRM WITH HUMAN: `zypper verify` without `--dry-run` installs and removes packages to repair dependencies.

| Family | Command | Verified |
| - | - | - |
| sles | `zypper verify --dry-run` | unverified |
| sles | `zypper verify --dry-run --debug-solver` | unverified |
| rhel | `dnf check` | unverified |
| debian | `dpkg --audit` | man |
| sles | `zypper verify` | unverified |

## Pitfalls
- `zypper verify` repairs unless `--dry-run` is given; it is not a read-only check.
- Run it as root: non-root `zypper verify --dry-run` printed `Root privileges are required to run this command.` on one host.
- Release coverage is not checked.

## Related
- supportconfig-collect-low-impact-archive: the bundle a vendor may ask for
- package-history-sources-rpm-zypp-dnf-and-dpkg: what changed before the conflict

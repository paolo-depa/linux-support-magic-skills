---
id: package-history-sources-rpm-zypp-dnf-and-dpkg
title: Package install history sources for rpm zypp dnf dpkg
topic: packages
type: howto
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [rpm, dnf, zypper-log, dpkg]
artifacts: [log]
symptoms: [package installed when, package history log, dnf history, dpkg.log]
verified: lab
risk: read-only
updated: 2026-12-02
lab_record: [20261209-3523ffb7, 20261209-b521293d, 20261209-e7cc4e6b, 20261210-46e28ee8, 20261210-fda62653]
---

# Package install history sources for rpm zypp dnf dpkg

## Summary
Each package tool keeps its own install record. Read the log of the tool that ran the transaction.

## Details
- the `history.logfile` key in `zypp.conf` gives the path of zypper's history log, `/var/log/zypp/history` on the page; it abstracts libzypp's install actions (man zypp.conf).
- `zypper-log` reads `/var/log/zypper.log` by default, not the history log, and lists zypper invocations; it also opens rotated and compressed logs (man zypper-log).
- `rpm -qa --last` orders the package listing by install time, latest first (man rpm).
- `dnf history` displays or uses the transaction history (cache: almalinux_9 dnf help).
- `<FILE>` is a log path you choose.
- dpkg logs to `/var/log/dpkg.log` by default; `--log=<FILE>` sets another file. Install actions read `date time install pkg installed-version available-version` (cache: debian_13 dpkg man).
- if a package is in a history log but not in `rpm -qa` -> read the later log lines for a removal.

## Commands
| Family | Command | Verified |
| - | - | - |
| rhel | `rpm -qa --last` | lab |
| sles | `rpm -qa --last` | lab |
| sles | `zypper-log` | lab |
| rhel | `dnf history` | lab |
| debian | `grep " install " /var/log/dpkg.log` | lab |

## Pitfalls
- A non-root listing of `/var/log/zypp` was denied on one host; run as root there. Access to the other paths is not checked.
- The zypp and dpkg paths are defaults from their pages; whether a release changes them, or SLES ships `zypper-log`, is not checked.
- apt and dnf log file paths are not checked.

## Related
- log-sources-journald-and-rsyslog: where text copies live
- log-rotated-and-compressed-text-logs: reading rotated logs
- package-manager-lock-holder-before-any-delete: a transaction that will not start

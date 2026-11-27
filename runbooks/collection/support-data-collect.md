---
id: support-data-collect
title: Collect a support archive with sos or supportconfig
area: collection
symptoms: [collect sosreport, run supportconfig, need support archive for escalation, sos report hangs]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://raw.githubusercontent.com/sosreport/sos/main/man/en/sos-report.1, https://access.redhat.com/solutions/3592, https://raw.githubusercontent.com/sosreport/sos/main/man/en/sos-clean.1, https://raw.githubusercontent.com/openSUSE/supportutils/master/man/supportconfig.8, https://documentation.suse.com/sles/16.0/html/SLES-supportconfig/, https://raw.githubusercontent.com/sosreport/sos/main/README.md, https://github.com/sosreport/sos/blob/main/sos/report/plugins/kdump.py]
updated: 2026-11-27
---

# Collect a support archive with sos or supportconfig

## When to use
An escalation needs a system snapshot. RHEL, Debian and Ubuntu use `sos report`; SLES uses `supportconfig`. The tool runs many commands as root, so it can load an impaired host. Flags below come from upstream main pages; confirm on the host with `sos report --help` or `supportconfig -h`.

## Check first

### S1 Is the tool installed?
Sources [S2] [S6] [S5].

| Family | Command | Verified |
| - | - | - |
| rhel | `rpm -q sos` | man |
| sles | `rpm -q supportutils` | man |
| debian | `dpkg -s sosreport` | man |

### S2 Is there room for the archive?
Default output is `/var/tmp` for sos and `/var/log` for supportconfig. Sources [S2] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `df -h /var/tmp /var/log` | man |

### S3 Estimate the size
Sources [S1] [S4].

| Family | Command | Verified |
| - | - | - |
| rhel | `sos report --estimate-only` | man |
| sles | n/a: no size estimate is documented; the `-m` option collects only the minimum set | man |
| debian | `sos report --estimate-only` | man |

## Act

### S4 Collect with low impact
CONFIRM WITH HUMAN: runs many commands as root and writes a large archive; on a hung or loaded host start with the minimum set.
`<CASE>` is the case or SR number, letters and digits only. Sources [S1] [S2] [S4].

| Family | Command | Verified |
| - | - | - |
| rhel | `sos report --batch --case-id <CASE> --low-priority --threads=1` | man |
| sles | `supportconfig -r <CASE> -m` | man |
| debian | `sos report --batch --case-id <CASE> --low-priority --threads=1` | man |

### S5 Collect a focused archive
CONFIRM WITH HUMAN: same impact as S4. `<PROFILE>` comes from `sos report --list-profiles`; `<KEY>` comes from `supportconfig -F`.
Sources [S1] [S4].

| Family | Command | Verified |
| - | - | - |
| rhel | `sos report --batch --case-id <CASE> -p <PROFILE>` | man |
| sles | `supportconfig -r <CASE> -i <KEY>` | man |
| debian | `sos report --batch --case-id <CASE> -p <PROFILE>` | man |

### S6 Obfuscate before sharing
CONFIRM WITH HUMAN: writes a second archive and a private mapping file; the original stays.
Sources [S3] [S4].

| Family | Command | Verified |
| - | - | - |
| rhel | `sos clean <ARCHIVE>` | man |
| sles | n/a: `supportconfig -j` needs package supportutils-scrub, not confirmed for SP6, SP7 or 16 | man |
| debian | `sos clean <ARCHIVE>` | man |

## Interpret
- if sos reports no valid plugins -> it ran without root; rerun as root.
- if sos hangs -> note which plugin is running, then rerun with `-n <PLUGIN>`; the default plugin timeout is 300 seconds.
- if the archive is too large -> do not add `--all-logs`; use `--log-size`, `--since` or a profile.
- if sles and a command hangs -> `Ctrl-\` skips the stuck function; `-T <SECONDS>` sets the timeout and a timed-out command may keep running.
- if sles after a crash needs rotated logs -> add `-l`.
- if debian12 -> package `sosreport` is an older 4.0; `sos report` may not exist, so use `sosreport`; debian13 ships both `sos` and `sosreport`.
- if the host cannot boot on rhel -> boot rescue media, `chroot /mnt/sysroot`, then run `sos report`.
- if a vmcore is wanted -> it is not in the archive by default; transfer it separately (the sos kdump plugin has an unverified `get-vm-core` option).

## Next
- support-data-read: read the archive offline
- live-triage-snapshot: quick read-only state without a full archive

## Guardrails
- Keep the archive and the `sos clean` mapping file in access-controlled storage; they hold secrets.
- Keep passwords out of `--upload-pass`; it can appear in the process list that sos collects.

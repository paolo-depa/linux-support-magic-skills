---
id: log-sources-journald-and-rsyslog
title: Where a Linux host writes its logs: journald and rsyslog
topic: system-log
type: concept
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, rsyslogd]
artifacts: [sosreport, supportconfig]
symptoms: [where are the logs, no /var/log/messages, var log syslog missing, journal or rsyslog]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Where a Linux host writes its logs: journald and rsyslog

## Summary
A host may run two logging layers. systemd-journald keeps a binary journal that journalctl reads; rsyslogd, if running, writes text files under `/var/log`. Find which holds the period you need.

## Details
- The journal is `*.journal` files in `/var/log/journal/<MACHINE_ID>/` (disk) or `/run/log/journal/<MACHINE_ID>/` (memory, lost at reboot); `<MACHINE_ID>` is the machine id.
- A file journald stops writing is renamed `<name>@<suffix>.journal`; after an unclean stop or corruption it ends in `.journal~`.
- rsyslogd(8) reads its rules from `/etc/rsyslog.conf`; the rules decide the text files.
- A syslog daemon gets messages from journald in one of two ways (journald.conf(5)): through `ForwardToSyslog=`, or by reading the journal files like a client. Which way each family's rsyslog works, and the `ForwardToSyslog=` default on the supported releases: not checked.
- Whether a family installs rsyslog by default, and its file names (messages, syslog, secure, auth.log): not checked.
- if `/var/log` has no `messages` or `syslog` -> rsyslog is absent, stopped or writes elsewhere; read the journal.
- if the journal lacks the period -> it was volatile or rotated away; try text files and rotated copies.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `systemctl status systemd-journald.service rsyslog.service` | unverified |
| all | `ls -l /var/log` | unverified |

## Pitfalls
- A file name seen on one family says nothing about another; read the host's `/etc/rsyslog.conf`.
- Journal file facts are from the systemd 262 man pages; older releases are not checked.

## Related
- log-journal-persistence-check: whether earlier boots are kept
- log-rotated-and-compressed-text-logs: reading older text files

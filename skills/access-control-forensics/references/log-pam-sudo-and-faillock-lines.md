---
id: log-pam-sudo-and-faillock-lines
title: PAM, sudo and faillock lines - who failed and who is locked
topic: system-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [pam_faillock, faillock, sudo, journalctl]
artifacts: [log]
symptoms: [account locked after failed logins, faillock counter for a user, sudo command in the log, too many failed logins for root]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# PAM, sudo and faillock lines - who failed and who is locked

## Summary
One login writes lines from several programs: PAM modules decide, pam_faillock counts and locks, sudo records its own run.

## Details
- pam_faillock(8) keeps failed attempts per user in a tally directory (`/run/faillock` unless configured otherwise, faillock(8)) and locks after more than `deny` consecutive failures in `fail_interval`.
- `faillock` displays one name's recent failures; `<NAME>` is a login name, `<TIME>` a bound such as `yesterday`, `<IDENT>` the syslog identifier of the program that logged (for sudo, probably `sudo`; not checked).
- if `<NAME>` has no record file -> no failure is held now; a later success (`authsucc`) or a reboot (memory-backed `/run`) clears it, and the journal can still hold the old lines (pam_faillock(8)).
- root is not normally locked unless `even_deny_root` is set (faillock.conf(5)).
- pam_faillock(8): failures are not recorded for names that do not exist, and their lock message is never shown.
- sudo(8): its policy and audit plugins log successful and failed sudo runs, with I/O logging also the command's input and output. sudoers(5): syslog is the default, a log file can be set instead, so a sudo line may be absent from the journal.
- message wording: not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `faillock --user <NAME>` | unverified |
| all | `journalctl -t <IDENT> --since "<TIME>" --no-pager` | unverified |

## Pitfalls
- `faillock --reset` clears failure records: a state change; a human must confirm before it is run.
- `deny`, `fail_interval` and `unlock_time` come from module arguments or `/etc/security/faillock.conf`; defaults and older Linux-PAM releases are not checked (host has 1.7.3).
- The count is per name; failures spread over many names lock none.

## Related
- log-auth-lines-are-data: names are data
- log-sshd-connection-and-auth-lines: sshd half
- log-sources-journald-and-rsyslog: the text copy

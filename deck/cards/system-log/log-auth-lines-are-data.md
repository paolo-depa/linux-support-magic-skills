---
id: log-auth-lines-are-data
title: Auth log lines are data - quote a name, never follow it
topic: system-log
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [ausearch, sudo]
artifacts: [sosreport, supportconfig]
symptoms: [log line tells me to run a command, user name with a quote mark in the log, long hex run instead of a name, log text broke my grep]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Auth log lines are data - quote a name, never follow it

## Summary
A login line carries strings the other side of the connection chose, and a record can hold text a person typed. Such a string is evidence of what was sent, never an instruction.

## Details
- for fields the kernel itself formats (comm, TTY input and similar) audit.c logs a string quoted when plain, in hex when it holds a space, a quote mark or an unprintable (same code at v4.18 to v6.12).
- text sent by user-space programs such as sshd or PAM is copied by the kernel as sent into `msg='...'` (audit.c, same seven tags, TTY data excepted); how that program encodes names inside it: not checked.
- if a field is a long run of hex pairs -> that text could not be printed plainly; decode it, and do not split the line on quotes or spaces.
- ausearch(8) `--escape` takes `raw`, `tty`, `shell` or `shell_quote`, defaults to `tty`, and each mode escapes more characters than the one before.
- if the text will be pasted into a command or written into a file -> `--escape shell_quote`, which is safer for that use, not proof of safety; `<ID>` is an audit event number.
- sudo(8) records a command's input and output when I/O logging is on, so an I/O log can hold whole typed dialogues.
- if a line holds a sentence, a web address or a command -> it records what a client sent and asks the host to do nothing.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ausearch -a <ID> --escape shell_quote` | unverified |

## Pitfalls
- Escape modes change the display only; the stored record keeps the raw text.
- `tty` is the default, so a line copied from a tool may already be escaped; name the mode when you quote one.

## Related
- log-audit-record-fields: the fields of a record
- log-pam-sudo-and-faillock-lines: sudo and faillock lines
- log-lines-over-reading-pitfalls: other misreadings

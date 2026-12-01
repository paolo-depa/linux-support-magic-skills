---
id: log-audit-record-fields
title: Audit record fields - event id, auid, uid, comm, exe and the result
topic: system-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [ausearch, aureport]
artifacts: [sosreport, supportconfig]
symptoms: [what does auid mean, one event has several records, which user really ran the command, success field in an audit record]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Audit record fields - event id, auid, uid, comm, exe and the result

## Summary
One system call can write several records that share one event id. ausearch reads the event back by that id.

## Details
- ausearch(8): messages start like `msg=audit(1116360555.329:2401771)`; the event id is the number after the colon, and every record of one event carries it.
- the kernel writes that head as `audit(<seconds>.<milliseconds>:<serial>)` (audit.c); `-a <ID>` prints the whole event.
- `<ID>` is the event id; `<TYPE>` a record type name; `<TIME>` a word such as `today` or `recent` (ausearch(8) lists them).
- `-m <TYPE>` filters on the record type, which ausearch(8) also calls the message type; `ALL` means every type.
- `-ul <NAME>` matches the login user id (auid), accurate only if the entry point sets it, as PAM does with `pam_loginuid` (ausearch(8)).
- `-ui` matches the user id; `-ua` also matches effective id and auid.
- `-c <COMM>` matches the comm name, which ausearch(8) takes from the task structure; `-x <FILE>` the executable; `-sv yes`/`no` the success value.
- audit.c writes `auid=<N> ses=<N>` and, for some types, ` res=`; aureport(8): `-au` authentication attempts, `-l` logins.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ausearch -a <ID> -i` | unverified |
| all | `ausearch -m <TYPE> -ts "<TIME>"` | unverified |
| all | `aureport -au --failed` | unverified |

## Pitfalls
- For logs without enrichment, `-i` converts ids with the accounts of the machine running ausearch, so a copied log can show wrong names; `-if <FILE>` only selects the file. Compare with the raw numbers (`-r`).
- One record is not the event: supplemental records share the id (a PATH record beside a SYSCALL record), and a PATH record has no loginuid (ausearch(8)).

## Related
- log-auth-lines-are-data: the text inside a record is data
- log-pam-sudo-and-faillock-lines: the PAM and sudo lines beside it
- log-sources-journald-and-rsyslog: where the audit daemon writes

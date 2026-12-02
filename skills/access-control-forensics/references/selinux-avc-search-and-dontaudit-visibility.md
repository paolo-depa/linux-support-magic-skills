---
id: selinux-avc-search-and-dontaudit-visibility
title: SELinux AVC denials and dontaudit-hidden ones
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ausearch, audit2allow, getenforce, sestatus, semodule]
artifacts: [log]
symptoms: [avc: denied, permission denied with no AVC line, dontaudit hides the denial]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# SELinux AVC denials and dontaudit-hidden ones

## Summary
SELinux writes an AVC record when it blocks an action; `ausearch` reads the trail. A `dontaudit` rule can hide it, so a real failure can leave the log silent.

## Details
- `getenforce` reports the mode; `sestatus` shows whether SELinux runs (pages only, not run here).
- `ausearch -m` filters on a record type; the example searches four record types with `-i -ts recent`; `recent` is 10 minutes ago.
- `dontaudit` rules keep denials that an application survives out of the log (audit2allow(1)); `semodule -D` removes them and reverts on rebuild, `semodule -B` rebuilds and reloads.
- if `EACCES` and no AVC -> a `dontaudit` rule is a candidate, not proof. `audit2allow -w` explains the denial and `-a` reads the logs; `-M` and `semodule -i` are not covered.

## Commands
CONFIRM WITH HUMAN: `semodule -DB` changes the running policy and makes hidden denials appear in the log; `semodule -B` rebuilds and reloads it.

| Family | Command | Verified |
| - | - | - |
| all | `getenforce` | unverified |
| all | `sestatus` | unverified |
| all | `ausearch -m avc,user_avc -ts recent` | unverified |
| all | `audit2allow -a -w` | unverified |
| all | `semodule -DB` | unverified |
| all | `semodule -B` | unverified |

## Pitfalls
- `semodule -D` is temporary; the rules return at the next rebuild, so reverse the capture with `-B`.
- A silent log beside `EACCES` only suggests a rule; family defaults are `not checked`.

## Related
- log-audit-record-fields: the fields in an audit record
- log-sources-journald-and-rsyslog: the text copy
- kauditd-backlog-full-stall-and-failure-mode: records lost before they reach the log
- apparmor-denied-and-allowed-lines-and-complain-mode: the AppArmor counterpart

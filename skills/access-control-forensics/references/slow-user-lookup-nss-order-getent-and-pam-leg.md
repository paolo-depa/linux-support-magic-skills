---
id: slow-user-lookup-nss-order-getent-and-pam-leg
title: Slow user lookup - NSS order, getent and the PAM leg
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [getent]
artifacts: [log]
symptoms: [login hangs, getent passwd slow, user lookup delay]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Slow user lookup - NSS order, getent and the PAM leg

## Summary
A user lookup asks each service on the matching `nsswitch.conf` line, in turn, until one answers. Narrow the source with `getent passwd`, its `-s` option and its exit status, then read the log; a delay can also sit in the PAM stack.

## Details
- `nsswitch.conf(5)`: the order of services on a line is the order queried, until a result is found.
- `getent` prints entries from NSS databases configured in `/etc/nsswitch.conf`; with a key only matches print (getent(1)).
- `<NAME>` is the login name; the `passwd` line may put a network source after `files`.
- `getent -s <SERVICE> passwd <NAME>` asks one service only (getent(1)); `<SERVICE>` is a name from the `passwd` line, such as `files`.
- `getent passwd <NAME>` exit status: 0 found; 1 missing argument or unknown database; 2 key not found; 3 enumeration not supported.
- if a local name is fast but a network name is slow -> a network source on the `passwd` line is the first suspect; read the log for the timeout.
- `pam.conf(5)`: rules are stacked, so one slow module sits in a chain; the slow module comes from the log, not the page.
- SSSD database, cache and timeouts are `not checked`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /etc/nsswitch.conf` | unverified |
| all | `getent passwd <NAME>` | unverified |
| all | `getent -s <SERVICE> passwd <NAME>` | unverified |

## Pitfalls
- `getent passwd` with no key lists all entries, unless the database cannot enumerate; ask for one name.
- exit 3 is enumeration unsupported, not a missing name; exit 2 is the missing key.
- the PAM stack shows modules, not timings; the `nsswitch.conf` path is `not checked`.

## Related
- log-pam-sudo-and-faillock-lines: the PAM lines of a login
- log-auth-lines-are-data: names are data
- dns-lookup-path-nsswitch-hosts-getent-versus-dig: the `hosts` line

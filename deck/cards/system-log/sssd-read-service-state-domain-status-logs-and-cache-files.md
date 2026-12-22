---
id: sssd-read-service-state-domain-status-logs-and-cache-files
title: SSSD - service state, domain status, logs and cache files
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sssctl, systemctl, journalctl]
tool: sssctl
artifacts: [live, log]
symptoms: [sssctl domain-status, Offline, sssd offline, /var/log/sssd, sssd cache]
verified: unverified
risk: read-only
updated: 2026-12-22
---

# SSSD - service state, domain status, logs and cache files

## Summary
SSSD is a set of daemons behind NSS and PAM that caches remote directory data. This card reads its state, domain status and logs; it clears nothing.

## Details
- `<DOMAIN>` is a name on `domains` in `/etc/sssd/sssd.conf`; `<USER>` is a login name; `sssctl` needs root.
- Check order: unit, `sss` in `nsswitch.conf`, responder, provider.
- `Online status: Online` -> a server was reached (`Active servers:`); `Offline` -> read `Active servers:` and `Discovered` first (2.9 source).
- `Expired` in `Cache entry expiration time` -> the next request asks the back end again; normal.
- Upstream defaults: `/var/lib/sss/db/cache_<DOMAIN>.ldb`, `/var/lib/sss/mc`, logs in `/var/log/sssd`.
- Defaults (2.8.2 docs): `entry_cache_timeout` 5400 s, `memcache_timeout` 300 s; read the configured value.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `systemctl status sssd --no-pager` | unverified |
| all | `sssctl domain-list` | unverified |
| all | `sssctl domain-status <DOMAIN>` | unverified |
| all | `sssctl user-show <USER>` | unverified |
| all | `sssctl config-check` | unverified |
| all | `ls -l /var/log/sssd` | unverified |
| all | `ls -l /var/lib/sss/db` | unverified |
| all | `journalctl -u sssd -b --no-pager` | unverified |

## Pitfalls
- `--start` on `domain-list` or `domain-status` starts SSSD; never remove a cache offline logins rely on.
- `cache-upgrade` exists up to 2.9, gone from 2.10.1 on.
- `/usr/sbin/sssctl` is listed in `sssd-tools` for Debian and Ubuntu only; SLES: package seen; RHEL: only in a rebuild's repo.
- `config-check` sits behind a build flag in 2.9, so a build may lack it.
- `debug_level` in `[sssd]` covers only the `sssd` process.

## Related
- slow-user-lookup-nss-order-getent-and-pam-leg: NSS order
- log-pam-sudo-and-faillock-lines: PAM lines
- log-sshd-connection-and-auth-lines: ssh leg
- log-auth-lines-are-data: names are data
- log-journalctl-filter-flags: `-u` and `-b`

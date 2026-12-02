---
id: apparmor-denied-and-allowed-lines-and-complain-mode
title: AppArmor DENIED and ALLOWED lines, and complain mode
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [aa-status, aa-complain, aa-enforce, journalctl]
artifacts: [log]
symptoms: [apparmor=DENIED, apparmor=ALLOWED, permission denied with an apparmor audit line]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# AppArmor DENIED and ALLOWED lines, and complain mode

## Summary
AppArmor logs a message when a confined process hits a rule: `DENIED` in enforce mode for a blocked action, `ALLOWED` in complain mode for one that proceeds.

## Details
- the kernel reports a denial through audit as `apparmor="DENIED"` with `operation=`, `profile=` and `name=`.
- `DENIED` and `ALLOWED` go to `/var/log/audit/audit.log` or `/var/log/messages`, or via klogd to syslog without auditd.
- complain mode: access the profile has no rule for is allowed and logged as `apparmor="ALLOWED"`; `aa-complain <EXECUTABLE>` switches one profile, `aa-enforce` switches it back (`<EXECUTABLE>` is the program).
- `aa-status` shows profiles; `--complaining` counts non-enforcing policies (page only).
- `deny` operations are not logged by default (deny audit quieting); a write to `/sys/module/apparmor/parameters/audit` turns this off.

## Commands
CONFIRM WITH HUMAN: `aa-complain` and `aa-enforce` rewrite and reload a profile and change what the service may do.

| Family | Command | Verified |
| - | - | - |
| all | `aa-status` | unverified |
| all | `aa-status --complaining` | unverified |
| all | `journalctl -g "apparmor="` | unverified |
| all | `aa-complain <EXECUTABLE>` | unverified |
| all | `aa-enforce <EXECUTABLE>` | unverified |

## Pitfalls
- Complain mode gives no security, only auditing; `deny` rules still enforce (aa-complain(8)).
- `aa-logprof` saves profile changes to disk when it exits; family defaults are `not checked`.

## Related
- log-sources-journald-and-rsyslog: the text copy
- selinux-avc-search-and-dontaudit-visibility: the SELinux counterpart
- kauditd-backlog-full-stall-and-failure-mode: records lost before they reach the log

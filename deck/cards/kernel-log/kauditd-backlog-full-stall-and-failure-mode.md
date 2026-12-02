---
id: kauditd-backlog-full-stall-and-failure-mode
title: kauditd backlog full - stall, lost records and failure mode
topic: kernel-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [auditctl, dmesg]
artifacts: [kernel-log]
symptoms: [audit_backlog greater than audit_backlog_limit, audit_lost, audit daemon not running, tasks stuck in audit]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# kauditd backlog full - stall, lost records and failure mode

## Summary
When the audit queue is full, a logging task waits for `kauditd` to drain it; the wait can stall it, and records drop once it is spent. `auditctl -s` shows the queue, the lost count and whether auditd runs.

## Details
- the kernel default backlog limit is 64 buffers (auditctl(8)); `<N>` is a buffer count and `auditctl -b <N>` changes the limit.
- in `audit_log_start`, a queue over the limit wakes `kauditd`; the task sleeps `TASK_UNINTERRUPTIBLE` up to `audit_backlog_wait_time` (default `60*HZ`), then the record drops; a task that may not sleep drops at once, and auditd and the audit control owner skip the wait.
- the drop prints `audit_backlog=%d > audit_backlog_limit=%d` (rate-limited) in `dmesg`, then `audit_log_lost` adds to `lost` and prints `audit_lost=%u audit_rate_limit=%u audit_backlog_limit=%u`.
- failure mode: 0 silent, 1 printk (default), 2 panic.
- `auditctl -s` shows `backlog`, `lost` and a pid; pid 0 means auditd is not running.
- if tasks sit in D state in `audit_log_start` -> the backlog wait.

## Commands
CONFIRM WITH HUMAN: `auditctl -b` changes the queue limit and can drop evidence; `auditctl -f 2` panics on an audit failure.

| Family | Command | Verified |
| - | - | - |
| all | `auditctl -s` | unverified |
| all | `auditctl -b <N>` | unverified |
| all | `auditctl -f 2` | unverified |

## Pitfalls
- `-f 2` panics at the next audit failure; keep it off a host you diagnose.
- Failure mode picks only what a lost record does (silent, printk, panic); it does not cause the stall.
- Kernel facts come from seven upstream tags (v4.18 to v6.12); a vendor kernel may differ.

## Related
- log-gaps-from-rate-limits-and-ring-wrap: dropped records
- log-audit-record-fields: what the records contain

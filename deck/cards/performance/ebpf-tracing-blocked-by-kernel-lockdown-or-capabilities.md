---
id: ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities
title: eBPF tracing blocked by kernel lockdown or capabilities
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [bpftrace]
artifacts: [kernel-log]
symptoms: [Lockdown restricted see man kernel_lockdown.7, BPF probes fail while lockdown is on, CAP_BPF CAP_PERFMON needed for tracing, perf_event_paranoid blocks tracing]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# eBPF tracing blocked by kernel lockdown or capabilities

## Summary
Kernel lockdown restricts BPF and kprobes and announces it with a `Lockdown:` line. Without one, check capabilities and sysctl values next.

## Details
Evidence: host kernel_lockdown(7), capabilities(7) (man-pages 6.20) and perf_event_open(2); kernel 7.3.5-1-default; families and releases not checked.
- if a log holds `Lockdown: <comm>: <what> is restricted, see man kernel_lockdown.7` -> `<comm>` is the process name and `<what>` the restricted feature (from the host kernel_lockdown(7)).
- if `<what>` names BPF or kprobes -> the page lists both as restricted; which operations it blocks is not checked.
- CAP_BPF and CAP_PERFMON exist since Linux 5.8; CAP_SYS_ADMIN also covers their operations (host capabilities(7)).
- `perf_event_paranoid`: 2 user-space only (default since Linux 4.6), 1 kernel and user, 0 CPU-specific data but no raw tracepoint samples, -1 unrestricted (host perf_event_open(2)).
- the lockdown file printed `[none] integrity confidentiality`; read the bracketed word as the active mode (the host page does not document the file). Mode meanings and `unprivileged_bpf_disabled` values are not checked (it read `2` here).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /sys/kernel/security/lockdown` | unverified |
| all | `cat /proc/sys/kernel/perf_event_paranoid` | unverified |
| all | `cat /proc/sys/kernel/unprivileged_bpf_disabled` | unverified |

## Pitfalls
- Secure Boot, and which mode blocks which feature: not checked; the page mentions only IMA's secure_boot rules.
- The page says lockdown was added in Linux 5.4, comes from CONFIG_SECURITY_LOCKDOWN_LSM and needs `lockdown` in `lsm=` (else `security=` or CONFIG_LSM decide). Vendor kernels: not checked.

## Related
- bpftrace-privileges-list-probes-and-dry-run: the privilege error
- ebpf-tracing-overhead-and-measure-before-use: probe cost

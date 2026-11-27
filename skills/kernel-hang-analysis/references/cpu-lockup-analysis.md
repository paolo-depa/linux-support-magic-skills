---
id: cpu-lockup-analysis
title: Analyze soft and hard CPU lockups
area: kernel
symptoms: [BUG soft lockup CPU stuck, hard LOCKUP, watchdog detected lockup, CPU stuck for 22s]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://docs.kernel.org/admin-guide/lockup-watchdogs.html, https://docs.kernel.org/admin-guide/sysctl/kernel.html, https://docs.kernel.org/admin-guide/kernel-parameters.html, https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/deploy-keeping_kernel_panic_parameters_disabled_in_virtualized_environments]
updated: 2026-11-27
---

# Analyze soft and hard CPU lockups

## When to use
The kernel log shows `BUG: soft lockup - CPU#<N> stuck for <S>s! [<comm>:<pid>]` or `Watchdog detected hard LOCKUP on cpu <N>`. A soft lockup keeps the CPU in kernel mode for about 20 s; a hard lockup also blocks interrupts.

## Check first

### S1 Find the lockup reports
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "soft lockup"` | man |
| all | `journalctl -k -g "hard LOCKUP"` | man |

### S2 Read the watchdog settings
Sources [S2] [S3].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl kernel.watchdog kernel.watchdog_thresh kernel.softlockup_panic kernel.nmi_watchdog` | man |

### S3 Check the taint flags
Bit 16384 (letter `L`) means a soft lockup occurred. Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/tainted` | man |

## Act

### S4 Panic on lockup to capture a vmcore
CONFIRM WITH HUMAN: the host panics and reboots at the next lockup; kdump must be armed (`kdump-enable-verify`); never on virtual machines.
Sources [S1] [S2] [S4].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl -w kernel.softlockup_panic=1` | man |
| all | `sysctl -w kernel.hardlockup_panic=1` | man |

## Interpret
- if the report names `CPU#<N>` and `[<comm>:<pid>]` -> that CPU and task are the loop; read the top stack frames to see where it spins.
- if the same CPU repeats across reports -> suspect that CPU's work (a driver, an interrupt source, pinned tasks) before the whole system.
- if the host is a virtual machine -> a descheduled vCPU can cause spurious lockups; check the hypervisor first and keep the panic sysctls at 0.
- if only soft lockups appear and the host recovers -> capture stacks of all CPUs with `sysrq-capture-state` while it is happening.
- if a hard-lockup detector never fires on an x86 VM -> `nmi_watchdog` is off by default in KVM guests.
- if a `sysctl` key is unknown -> that knob is not in this kernel; check the kernel version first.

## Next
- sysrq-capture-state: backtraces of all CPUs
- kdump-enable-verify: arm capture before S4
- kernel-vmcore-open: analyze the dump
- rcu-stall-analysis: RCU stall reports appear together

## Guardrails
- Keep lockup-panic settings off in virtual machines.
- Keep `kernel.watchdog_thresh` at its default while diagnosing; raising it hides the symptom.

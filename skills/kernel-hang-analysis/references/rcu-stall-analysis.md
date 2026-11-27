---
id: rcu-stall-analysis
title: Analyze RCU CPU stall warnings
area: kernel
symptoms: [rcu self-detected stall on CPU, rcu detected stalls on CPUs/tasks, rcu_sched stall, rcu kthread starved]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://docs.kernel.org/RCU/stallwarn.html, https://docs.kernel.org/admin-guide/kernel-parameters.html, https://docs.kernel.org/admin-guide/sysctl/kernel.html]
updated: 2026-11-27
---

# Analyze RCU CPU stall warnings

## When to use
The kernel log has `INFO: rcu_... self-detected stall on CPU` or `detected stalls on CPUs/tasks`. RCU only reports a stall while a grace period is running. Parameter names and the report layout vary by kernel; read them on the host.

## Check first

### S1 Find the stall reports
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "self-detected stall"` | man |
| all | `journalctl -k -g "detected stalls on CPUs"` | man |

### S2 Read which RCU parameters this kernel has
Sources [S2].

| Family | Command | Verified |
| - | - | - |
| all | `ls /sys/module/rcupdate/parameters` | man |
| all | `cat /sys/module/rcupdate/parameters/rcu_cpu_stall_timeout` | man |

### S3 Look for an interrupt storm
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/interrupts` | man |

## Act

### S4 Panic on stall to capture a vmcore
CONFIRM WITH HUMAN: the host panics and reboots at the next stall; kdump must be armed (`kdump-enable-verify`).
Sources [S3].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl -w kernel.panic_on_rcu_stall=1` | man |

## Interpret
- if the report says `self-detected stall on CPU` -> the stalled CPU reported itself; the top frames of its stack are the likely loop.
- if it says `detected stalls on CPUs/tasks` -> another CPU reported it; compare stacks across successive reports.
- if the line shows `(0 ticks this GP)` -> that CPU received no scheduler ticks; suspect interrupts disabled or a timer problem.
- if `softirq=<x>/<y>` keeps the same `<y>` across reports -> the RCU softirq cannot run on that CPU.
- if the report says `All QSes seen, last <kthread> activity` -> the grace-period kthread was starved; check for CPU-bound real-time tasks.
- if it says `Possible timer handling issue` and the timer-softirq count does not change -> suspect timers or clock hardware.
- if it says `Stall ended before state dump start` -> a harmless false positive.
- if S3 shows one interrupt count growing fast -> an interrupt storm is the cause; trace that device.

## Next
- sysrq-capture-state: backtraces of all CPUs while it stalls
- cpu-lockup-analysis: soft lockups appear together
- kdump-enable-verify: arm capture before S4
- kernel-vmcore-open: analyze the dump

## Guardrails
- Keep `rcu_cpu_stall_suppress` untouched; silencing warnings removes the evidence.
- Keep the first and later reports together; the interval grows between them.

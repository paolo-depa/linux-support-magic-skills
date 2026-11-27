---
id: hung-task-analysis
title: Analyze hung tasks stuck in D state
area: kernel
symptoms: [blocked for more than 120 seconds, hung task, processes stuck in D state, khungtaskd warning]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://docs.kernel.org/admin-guide/sysctl/kernel.html, https://man7.org/linux/man-pages/man5/proc_pid_stack.5.html, https://man7.org/linux/man-pages/man5/proc_pid_wchan.5.html, https://manpages.debian.org/bookworm/procps/ps.1.en.html, https://docs.kernel.org/admin-guide/sysrq.html]
updated: 2026-11-27
---

# Analyze hung tasks stuck in D state

## When to use
The kernel log says `INFO: task <comm>:<pid> blocked for more than <N> seconds`, or processes sit in uninterruptible sleep (`D`). Works live; for an existing vmcore use `kernel-vmcore-open`.

## Check first

### S1 Find the hung-task reports
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "blocked for more than"` | man |

### S2 Read the detector settings
These sysctls exist only if the kernel has hung-task detection; newer knobs depend on the release, so test each on the host. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl kernel.hung_task_timeout_secs kernel.hung_task_warnings kernel.hung_task_panic` | man |

### S3 List tasks in D state with their wait function
Look for STAT values starting with `D`. Sources [S4].

| Family | Command | Verified |
| - | - | - |
| all | `ps -eo pid,stat,wchan:32,cmd` | man |

### S4 Read one task's kernel stack
`<PID>` comes from S1 or S3. Needs root. Sources [S2] [S3].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/<PID>/stack` | man |
| all | `cat /proc/<PID>/wchan` | man |

## Act

### S5 Panic on the next hung task to capture a vmcore
CONFIRM WITH HUMAN: the host panics and reboots at the next hung task; kdump must already be armed (`kdump-enable-verify`).
Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `sysctl -w kernel.hung_task_panic=1` | man |

## Interpret
- if S1 shows several tasks with the same top stack frames -> they wait on one shared resource; name it from the top frames before looking further.
- if the report stops although tasks stay in D state -> the warning budget is spent; set `kernel.hung_task_warnings` to `-1` and watch again.
- if `/proc/<PID>/stack` does not exist -> the kernel lacks stack support; use `sysrq-capture-state` and read the `w` output.
- if a `sysctl` key is unknown -> that knob is not in this kernel; do not assume it from upstream docs.
- if the stacks are inside block or filesystem code -> continue with the storage runbooks; a wait function alone does not prove the cause.

## Next
- sysrq-capture-state: capture all blocked tasks at once
- kdump-enable-verify: arm capture before using S5
- kernel-vmcore-open: analyze the dump after a panic

## Guardrails
- Keep `kernel.hung_task_panic` off on hosts that run unattended production load unless a human asked for it.
- Keep fixes out of this runbook; it only finds the shared wait point.

---
id: hung-task-knobs-and-live-d-state-evidence
title: Hung-task sysctls and live evidence for a D-state task
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sysctl, ps]
artifacts: [kernel-log]
symptoms: [which sysctl limits hung task warnings, stack of a D state process]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Hung-task sysctls and live evidence for a D-state task

## Summary
Live evidence for a task in uninterruptible sleep comes from a few kernel knobs and two per-process files. The knobs decide when it reports; the files show where it waits.

## Details
- cached `kernel/hung_task.c` as variables at all seven tags: `hung_task_timeout_secs`, `hung_task_warnings`, `hung_task_panic`, `hung_task_check_count`; from v5.14 `hung_task_check_interval_secs` and `hung_task_all_cpu_backtrace`. The sysctl table is in this file at v6.1 and later, not at v4.18 to v5.15.
- `hung_task_warnings` starts at 10, drops by one per report while positive; -1 never runs out.
- a timeout of 0 turns the check off (cached).
- `ps -eo pid,stat,wchan:32,cmd` lists each process with state and wait function; `wchan:32` is the column width (host ps(1)); `/proc/<PID>/wchan` holds that function name for one pid (host proc_pid_wchan(5)).
- `/proc/<PID>/stack` (pid from `ps`) gives a symbolic stack trace, only with CONFIG_STACKTRACE, and needs a ptrace attach check (host proc_pid_stack(5)).
- if it is missing or unreadable -> no CONFIG_STACKTRACE, or the ptrace check refused it; use the SysRq `w` dump instead.

## Commands
CONFIRM WITH HUMAN: `hung_task_panic=1` panics the host at the next hung task; kdump must be armed.

| Family | Command | Verified |
| - | - | - |
| all | `sysctl kernel.hung_task_timeout_secs kernel.hung_task_warnings kernel.hung_task_panic` | unverified |
| all | `sysctl -w kernel.hung_task_panic=1` | unverified |
| all | `ps -eo pid,stat,wchan:32,cmd` | unverified |
| all | `cat /proc/<PID>/stack` | unverified |
| all | `cat /proc/<PID>/wchan` | unverified |

## Pitfalls
- per-family presence of each knob is not checked.

## Related
- hung-task-blocked-report-lines-decode: the report these knobs govern
- sysrq-dump-blocked-tasks-and-cpu-backtraces: one `w` dump for all of them
- crash-blocked-task-forensics: D-state tasks in a vmcore
- drgn-list-uninterruptible-tasks-in-vmcore: the list from a dump
- kdump-capture-chain: arming kdump first

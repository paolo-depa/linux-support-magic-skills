---
id: hung-task-blocked-report-lines-decode
title: Reading a kernel hung-task blocked report
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [INFO task blocked for more than, D state without a report, hung task suppressed]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Reading a kernel hung-task blocked report

## Summary
The hung-task detector writes a short block for a task not scheduled past a timeout. The head names the task, the next line carries taint and release, and the stack below shows where it waits.

## Details
- the head is `INFO: task <COMM>:<PID> blocked for more than <SECONDS> seconds.` with the task name, its pid and the wait (cached `kernel/hung_task.c`, all seven tags).
- the line under it holds the taint string and the kernel release (cached `print_tainted()`).
- the quoted `"echo 0 > /proc/sys/kernel/hung_task_timeout_secs"` line tells how to silence reports, not the cause.
- below it `sched_show_task()` prints the stack, which is the evidence.
- only uninterruptible tasks are walked: cached v4.18 to v5.15 test equality with `TASK_UNINTERRUPTIBLE` (a comment says this skips killable tasks); cached v6.1 and later also exclude `TASK_WAKEKILL` and `TASK_NOLOAD` (comment: killable and idle skipped). A `D` in `ps` does not imply a report.
- if several reports share the top frames -> the usual first reading is one shared wait; a lead, not proof.
- if reports stop while tasks stay in D -> the budget is spent; cached v6.4 and later add `Future hung task reports are suppressed, see sysctl kernel.hung_task_warnings`.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "blocked for more than"` | unverified |

## Pitfalls
- the seconds are the measured wait since the last switch in cached v5.14 and later; cached v4.18 prints the timeout instead.
- the suppression line is cached at v6.4, v6.8 and v6.12 and absent at v4.18 to v6.1; the exact point is not checked.
- `-g` is case-insensitive only for an all-lowercase pattern (host journalctl(1), systemd 262); other families not checked.

## Related
- hung-task-knobs-and-live-d-state-evidence: knobs and the live stack
- sysrq-dump-blocked-tasks-and-cpu-backtraces: the `w` dump of those waits
- kernel-taint-flags-decode: the taint string and its bits
- crash-blocked-task-forensics: D-state tasks in a vmcore

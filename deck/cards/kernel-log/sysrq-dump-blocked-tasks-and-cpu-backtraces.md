---
id: sysrq-dump-blocked-tasks-and-cpu-backtraces
title: Dump blocked tasks and all-CPU backtraces with SysRq
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [host hung, tasks stuck in D, sysrq prints only a header]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Dump blocked tasks and all-CPU backtraces with SysRq

## Summary
On a host that answers root but makes no progress, the SysRq trigger file prints blocked-task state and all-CPU backtraces to the kernel log. Copy it before a reboot: the ring buffer goes with it.

## Details
- `w` prints only uninterruptible tasks: the cached `sysrq.c` calls `show_state_filter(TASK_UNINTERRUPTIBLE)` at all seven tags.
- `l` backtraces every active CPU and skips idle ones in both cached paths (`sysrq.c`, `lib/nmi_backtrace.c`); which one x86_64 runs is not checked. `t` prints every task, `m` the memory state.
- a root write to `/proc/sysrq-trigger` skips the `kernel.sysrq` mask: the cached write path is `__handle_sysrq(c, false)` at all seven tags, the keyboard path `true`.
- only the first character of a write acts at all seven tags (`echo`'s newline is ignored); cached v6.8 and v6.12 read on only after a leading `_`.
- if the console shows only the action header -> the rest sits in the log at a level the console hides; read `dmesg` or `journalctl -k` and copy it out before the ring wraps.

## Commands
CONFIRM WITH HUMAN: `w`, `l`, `t` and `m` each print a large burst to the log and console; on a loaded or serial-console host that deepens a stall.

| Family | Command | Verified |
| - | - | - |
| all | `echo w > /proc/sysrq-trigger` | unverified |
| all | `echo l > /proc/sysrq-trigger` | unverified |
| all | `echo t > /proc/sysrq-trigger` | unverified |
| all | `echo m > /proc/sysrq-trigger` | unverified |
| all | `dmesg` | unverified |
| all | `journalctl -k` | unverified |

## Pitfalls
- `l` exists only in an SMP kernel: all seven cached tags leave its slot empty without `CONFIG_SMP`.
- whether a family kernel has SysRq, and so the file, is not checked; it needs CONFIG_MAGIC_SYSRQ (host proc_sys_kernel(5)).

## Related
- hung-task-blocked-report-lines-decode: the `w` dump repeats the detector's stacks
- hung-task-knobs-and-live-d-state-evidence: one task's stack, no SysRq write
- kdump-capture-chain: a vmcore when the host no longer answers

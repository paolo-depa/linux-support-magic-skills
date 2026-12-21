---
id: sysrq-letters-that-crash-sync-remount-or-reboot
title: SysRq letters that crash, sync, remount or reboot the host
topic: kernel-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [echo]
artifacts: [kernel-log]
symptoms: [which sysrq letter reboots, sysrq crash for a dump, reisub, emergency remount read-only]
verified: unverified
risk: disruptive
updated: 2026-12-02
---

# SysRq letters that crash, sync, remount or reboot the host

## Summary
Four letters end the session: `c` panics the host and `b` restarts it, while `e` and `i` kill almost every process, sshd included. Know their effects before a hang forces the choice.

## Details
- `<LETTER>` is one of `c`, `s`, `u`, `b`, `e`, `i`, `f`, `k`, one character per write.
- effects are the action names in `drivers/tty/sysrq.c`, checked at kernel v4.18, v5.14, v5.15, v6.1, v6.4, v6.8 and v6.12.
- mask bits that allow the letter (proc_sys_kernel(5) man page): `c` 8, `s` 16, `u` 32, `e` `i` `f` 64, `b` 128, `k` 4; a root trigger write skips the mask.
- usual order r, e, i, s, u, b (REISUB, a heuristic, not in sysrq.c): the `b` handler only calls `emergency_restart()`, no sync; timing is not checked.
- `e` and `i` set the console loglevel to debug (sysrq.c), so the console prints everything; `f` may print `OOM request ignored. No task eligible`.

## Commands
CONFIRM WITH HUMAN: `c` panics the host at once; a vmcore needs kdump armed.
CONFIRM WITH HUMAN: `s` forces dirty data to disk.
CONFIRM WITH HUMAN: `u` remounts filesystems read-only.
CONFIRM WITH HUMAN: `b` restarts at once, without syncing.
CONFIRM WITH HUMAN: `e` sends SIGTERM to every process except init and kernel threads.
CONFIRM WITH HUMAN: `i` sends SIGKILL to every process except init and kernel threads.
CONFIRM WITH HUMAN: `f` runs the OOM killer once and may kill a process.
CONFIRM WITH HUMAN: `k` runs the secure-attention action on the foreground virtual console; what it ends is not checked.

| Family | Command | Verified |
| - | - | - |
| all | `echo <LETTER> > /proc/sysrq-trigger` | unverified |

## Pitfalls
- whether a family kernel builds SysRq is not checked.
- `k` and `r` exist only with CONFIG_VT in sysrq.c; `k` targets `fg_console`, not the writing session.

## Related
- sysrq-dump-blocked-tasks-and-cpu-backtraces: the printing-only letters
- kdump-capture-chain: arming the capture that `c` needs
- kdump-failure-modes: why a panic produced no vmcore

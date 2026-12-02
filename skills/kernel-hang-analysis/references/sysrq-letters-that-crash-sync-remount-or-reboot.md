---
id: sysrq-letters-that-crash-sync-remount-or-reboot
title: SysRq letters that crash, sync, remount or reboot the host
topic: kernel-log
type: reference
families: [all]
releases: [all]
arch: [x86_64]
tools: [sysrq]
artifacts: [kernel-log]
symptoms: [which sysrq letter reboots, sysrq crash for a dump, reisub, emergency remount read-only]
verified: unverified
risk: disruptive
updated: 2026-12-02
---

# SysRq letters that crash, sync, remount or reboot the host

## Summary
Some SysRq letters change state: they kill processes, panic the host or restart it. Know their effects before a hang forces the choice: `c` and `b` end the session.

## Details
- `<LETTER>` is one of `c`, `s`, `u`, `b`, `e`, `i`, `f`, `k`, one character per write.
- effects are the action names in the cached `sysrq.c` key table, all seven tags.
- mask bits that allow the letter (host proc_sys_kernel(5)): `c` 8, `s` 16, `u` 32, `e` `i` `f` 64, `b` 128, `k` 4; a root trigger write skips the mask.
- usual order r, e, i, s, u, b (REISUB, a heuristic, not in the cache): the cached `b` handler only calls `emergency_restart()`, no sync; timing is not checked.
- `e` and `i` set the console loglevel to debug (cached), so the console prints everything; `f` may print `OOM request ignored. No task eligible` (cached).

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
- `k` and `r` exist only with CONFIG_VT in the cached file; `k` targets `fg_console`, the foreground virtual console, not the writing session.

## Related
- sysrq-dump-blocked-tasks-and-cpu-backtraces: the printing-only letters
- kdump-capture-chain: arming the capture that `c` needs
- kdump-failure-modes: why a panic produced no vmcore

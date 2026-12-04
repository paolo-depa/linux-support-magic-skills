---
id: oom-settings-and-cgroup-memory-counters
title: OOM settings and the cgroup memory files to read
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sysctl]
artifacts: [kernel-log]
symptoms: [panic_on_oom 1 or 2, oom_kill_allocating_task, oom_score_adj -1000, memory.events oom_kill]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# OOM settings and the cgroup memory files to read

## Summary
Three `vm` knobs decide whether an OOM panics, who is killed and how much is logged; a cgroup OOM has its own memory files, listed by name only.

## Details
- `vm.panic_on_oom`: 0 kills a task, 1 panics only for a system-wide OOM, 2 panics for any OOM (host proc_sys_vm(5)). The cached code skips the panic unless the value is 2 or the constraint is `CONSTRAINT_NONE`, so 2 covers a cgroup OOM too (cached at v4.18, v5.14, v6.12).
- `vm.oom_kill_allocating_task`: 0 scans the tasklist, nonzero kills the task that triggered the OOM; a nonzero `panic_on_oom` takes precedence (host page). The cached code applies it only outside a cgroup OOM (v4.18, v5.14, v6.12).
- `vm.oom_dump_tasks`: 0 suppresses the task table, nonzero prints it; the host page states default 0, but the cached file initialises it to 1 at all seven tags, so the runtime default is not checked.
- `oom_score_adj` -1000: never selected (`OOM_SCORE_ADJ_MIN` test at all seven tags, `LONG_MIN` return at v5.14 to v6.12). Do not change it on a running process: the kill moves to another task.
- cgroup v2 files under `/sys/fs/cgroup/<CGROUP>/` (`<CGROUP>` is the cgroup's directory): `memory.events`, `memory.max`, `memory.current`; meanings not checked. The v1 or v2 default per release is `n/a: not checked`.

## Commands
CONFIRM WITH HUMAN: `vm.panic_on_oom=2` panics the host at the next OOM, a cgroup OOM included; a vmcore needs kdump armed and loaded (see Related).

| Family | Command | Verified |
| - | - | - |
| all | `sysctl vm.panic_on_oom vm.oom_kill_allocating_task vm.oom_dump_tasks` | unverified |
| all | `cat /sys/fs/cgroup/<CGROUP>/memory.events` | unverified |
| all | `sysctl -w vm.panic_on_oom=2` | unverified |

## Pitfalls
- `panic_on_oom=1` does not cover a cgroup limit; only 2 does, per the cached constraint test.
- read the host's own values.

## Related
- oom-kill-log-lines-global-versus-cgroup: the lines these settings produce
- kdump-capture-chain: arm capture before a panic-on-OOM window

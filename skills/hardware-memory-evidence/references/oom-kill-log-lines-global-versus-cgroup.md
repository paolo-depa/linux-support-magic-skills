---
id: oom-kill-log-lines-global-versus-cgroup
title: Tell a host OOM from a cgroup OOM in the kill lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [invoked oom-killer, Killed process total-vm anon-rss, Memory cgroup out of memory, oom-kill constraint, container oom kill]
verified: unverified
risk: read-only
updated: 2026-12-22
---

# Tell a host OOM from a cgroup OOM in the kill lines

## Summary
An OOM kill logs the requesting task, a constraint summary, a task table and the victim line; the constraint and the wording before `Killed process` separate a host OOM from a cgroup limit.

## Details
- `<COMM> invoked oom-killer: gfp_mask=<MASK>(<FLAGS>), order=<ORDER>, oom_score_adj=<ADJ>` at v5.14 to v6.12, all printed values (v4.18 adds `nodemask=` before `order=`); `<COMM>` is the task that triggered the kill, not always the victim.
- summary: `oom-kill:constraint=<C>,nodemask=...` at v5.14 to v6.12, absent from v4.18; `<C>` is `CONSTRAINT_NONE`, `CONSTRAINT_CPUSET`, `CONSTRAINT_MEMORY_POLICY`, `CONSTRAINT_MEMCG`.
- table header `Tasks state (memory values in pages):`, v5.14 to v6.12 only; v4.18 differs.
- kill line: `Killed process <PID> (<COMM>) total-vm:<N>kB, anon-rss:<N>kB, file-rss:<N>kB, shmem-rss:<N>kB` at all seven tags, `<N>` a number.
- cached prefixes: `Out of memory`, `Memory cgroup out of memory`, `Out of memory (oom_kill_allocating_task)`. `Memory cgroup out of memory` or `CONSTRAINT_MEMCG` means a cgroup limit; `Out of memory` is the wording for the three other constraints; the third wording means the triggering task was killed, only outside a cgroup OOM with `vm.oom_kill_allocating_task` set.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "out of memory"` | unverified |

## Pitfalls
- `-g` is case-insensitive only for an all-lowercase pattern (host page, systemd 262); `-g "Out of memory"` misses the cgroup wording, so use a lowercase pattern or `Killed process`; other families not checked.
- at v5.14 to v6.12 the prefix and `Killed process` share one line, which also ends with `UID:`, `pgtables:` and `oom_score_adj:`; the cached v4.18 file prints the prefix on an earlier `Kill process` line.

## Related
- oom-settings-and-cgroup-memory-counters: the knobs behind these lines
- log-journalctl-filter-flags: how `-g` and `-k` select entries

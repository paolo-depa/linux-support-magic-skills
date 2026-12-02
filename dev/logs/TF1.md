# TF1 kmsg sources fix

Scope: local only. Read `tools/check-kmsg` for the table format and the cache path, then grepped the cache at `dev/cache/kmsg-check/` (7 tags: v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12) with `grep -c -F` (fixed string, one file per tag). No fetch, no network, no install. Only `tools/kmsg-check/sources.txt` changed plus this log.

grep column order is v4.18 / v5.14 / v5.15 / v6.1 / v6.4 / v6.8 / v6.12. `-` means that file is not in the cache at that tag.

## Changed rows (4)

| Old row | New row | Confirmation (grep per tag) |
| - | - | - |
| `Memory cgroup out of memory: Kill process \| mm/oom_kill.c \| cgroup kill line, older wording; path not yet confirmed` | `Memory cgroup out of memory: Kill process \| mm/oom_kill.c \| cgroup kill line, older wording; not confirmed in the cache as one literal: v4.18 assembles it from "%s: Kill process %d (%s) score %u or sacrifice child" with "Memory cgroup out of memory" as the %s argument (mm/oom_kill.c)` | literal in mm/oom_kill.c: 0/0/0/0/0/0/0. The printed line exists; the prefix is a run-time `%s`. Format string `%s: Kill process` is at v4.18 only: 1/0/0/0/0/0/0 |
| `Memory cgroup out of memory: Killed process \| mm/oom_kill.c \| cgroup kill line, newer wording; path not yet confirmed` | `Memory cgroup out of memory: Killed process \| mm/oom_kill.c \| cgroup kill line, newer wording; not confirmed in the cache as one literal: at the cached tags v5.14, v5.15, v6.1, v6.4, v6.8 and v6.12 it comes from "%s: Killed process" with "Memory cgroup out of memory" as the %s argument (mm/oom_kill.c); v4.18 prints a bare "Killed process" line without the prefix` | literal: 0/0/0/0/0/0/0. `%s: Killed process`: 0/1/1/1/1/1/1; v4.18 prints bare `Killed process`: 1 at v4.18 |
| `Out of memory: Kill process \| mm/oom_kill.c \| global kill line, older wording (v4.18); path not yet confirmed` | `Out of memory: Kill process \| mm/oom_kill.c \| global kill line, older wording; not confirmed in the cache as one literal: v4.18 assembles it from "%s: Kill process %d (%s) score %u or sacrifice child" with "Out of memory" as the %s argument (mm/oom_kill.c)` | literal: 0/0/0/0/0/0/0. `%s: Kill process` 1/0/0/0/0/0/0; `"Out of memory"` argument 1 at every tag |
| `Memory cgroup out of memory \| mm/memcontrol.c \| cgroup OOM reason passed to the killer; path not yet confirmed` | `Memory cgroup out of memory \| mm/oom_kill.c \| cgroup OOM message passed to the killer; confirmed in the cache at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; not found in mm/memcontrol.c at any tag` | mm/oom_kill.c 1/1/1/1/1/1/1 (the `oom_kill_process(...)` argument, e.g. v6.12 line 1174); mm/memcontrol.c 0/0/0/0/0/0/0 |

Note on the first three rows: the three literals do not appear as contiguous text in any cached file, which is why the note says `not confirmed in the cache` while naming the printing format string. Row 4 is a real move: the string is in `mm/oom_kill.c`, not `mm/memcontrol.c`.

## Added rows (8)

All are verbatim quotes from the 19 E5 cards or from `dev/e5-fact-survey.md` sections 2 and 3, checked first against the existing rows (no duplicates) and grepped as a literal.

| Match | Path | grep per tag | Note written |
| - | - | - | - |
| `OOM request ignored. No task eligible` | drivers/tty/sysrq.c | 1/1/1/1/1/1/1 | sysrq f with no eligible task |
| `Fatal machine check` | arch/x86/kernel/cpu/mce/core.c | -/3/3/3/3/3/3 | mce_panic reason string, reaches `panic(msg)` |
| `Hardware error from APEI` | drivers/acpi/apei/ghes.c | 1/1/1/1/1/1/1 | head of the firmware-first report |
| `Out of memory (oom_kill_allocating_task)` | mm/oom_kill.c | 1/1/1/1/1/1/1 | OOM kill-line prefix for the allocating task |
| `Stall ended before state dump start` | kernel/rcu/tree_stall.h | -/1/1/1/1/1/1 | RCU stall ended before the dump |
| `Possible timer handling issue` | kernel/rcu/tree_stall.h | -/1/1/1/1/1/1 | RCU stall timer-softirq hint, cpu is `%d` |
| `error message received from` | drivers/pci/pcie/aer.c | 0/0/0/0/0/1/1 | AER report from a device, severity word is `%s` |
| `DPC: ` | drivers/pci/pcie/dpc.c | 0/1/1/1/1/1/1 | DPC message prefix set by `dev_fmt` |

Effect on `tools/check-kmsg`: the three spans `Hardware error from APEI`, `INFO: Stall ended before state dump start` and `error message received from ...` were `not-checkable` and now have a source row.

## Rows I did not add (could not confirm, or not kernel text)

- `Suppressed %i messages from %s` (journald-rate-limit-and-size-limit-settings card): userspace. Not kernel source; `grep -rl` of the whole cache finds nothing. `not checked` for any kernel row.
- `%s: Journal file corrupted, rotating.` (journald-corrupt-journal-files-verify-and-read card): userspace (systemd-journald, host `strings`). No kernel row.
- `nfs: server <IP> not responding, still trying` (NFS cards / T054): no `fs/nfs` or `net/sunrpc` file in the cache; `grep -F "not responding"` over the cache hits only scsi, mce and sd files. Not checked.
- EDAC line shape `<N> CE <MSG> on <LABEL> (...)` (edac card): every quoted form carries placeholders; `CE %s on` is 0/0/0/0/0/0/0 in edac_mc.c. The existing `EDAC MC` row covers the prefix, so no row added.
- `Machine check: <TEXT>`, `CPU <N>: Machine Check[ Exception]: ...`, `INFO: task <COMM>:<PID> blocked for more than ...`, `BUG: soft lockup - CPU#<N> ...`, `Watchdog detected hard LOCKUP on cpu <N>`, PASID and INTR-REMAP `Request device [...]` forms: placeholders, and an existing row already matches each family (`Machine check events logged` / `blocked for more than` / `soft lockup` / `Watchdog detected hard LOCKUP` / `Request device [`). No row added.
- SysRq labels `Show State`, `Show Memory`, `Terminate All Tasks`, `Kill All Tasks`, `Resetting`: confirmed 1/1/1/1/1/1/1 in `drivers/tty/sysrq.c` but the E5 sysrq cards quote only the letters and `OOM request ignored...`, so they are not added by this task.
- `Machine Check Exception` (existing row 212): the literal is in no cached file at any tag (`grep -rl` over the cache returns nothing), and the v4.18 mcheck path is not cached. Out of TF1 scope (rows 145 to 148 only), left unchanged, `not confirmed in the cache` for a later fix.
- AER severity words and mnemonics (`Corrected`, `Uncorrected (Fatal)`, `BadTLP`): single-word values, not messages; existing AER rows cover the report lines.

## Before / after

`python3 tools/check-kmsg --offline` (report written to `/tmp/opencode/tf1/`, nothing in the repo):

| Run | Messages | Checks | found | changed | absent | not-checkable | Messages with a source row |
| - | - | - | - | - | - | - | - |
| before | 26 from 17 cards | 260 | 88 | 70 | 22 | 80 | 18 |
| after | 26 from 17 cards | 260 | 107 | 74 | 28 | 51 | 21 |

`python3 tools/test_kmsg.py`: 8 tests, OK (before and after the edit).

STATUS: DONE

cost: in=48k out=11k (estimate)

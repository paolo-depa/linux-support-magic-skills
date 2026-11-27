---
id: sysrq-capture-state
title: Capture kernel state with Magic SysRq on a hung or stalled host
area: kernel
symptoms: [host hung, need task dump, dump blocked tasks, backtrace all cpus, sysrq not working]
families: [rhel, sles, debian]
releases: [rhel8, rhel9, rhel10, sles15sp6, sles15sp7, sles16, debian12, debian13, ubuntu2204, ubuntu2404]
mode: live
risk: intrusive
requires_root: true
vendor: none
verified: man
sources: [https://docs.kernel.org/admin-guide/sysrq.html, https://man7.org/linux/man-pages/man1/dmesg.1.html, https://manpages.debian.org/bookworm/systemd/journalctl.1.en.html, https://manpages.debian.org/bookworm/ipmitool/ipmitool.1.en.html, https://documentation.suse.com/sles/15-SP6/single-html/SLES-administration/]
updated: 2026-11-27
---

# Capture kernel state with Magic SysRq on a hung or stalled host

## When to use
A host is hung, slow or stalled and you need blocked-task stacks and per-CPU backtraces before anything is rebooted. Needs a root shell, a serial console or a BMC SOL session.

## Check first

### S1 Read the SysRq mask
The mask limits keyboard and BREAK use only; root writes to the trigger file always work. Sources [S1].

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/sysrq` | man |

### S2 Check where kernel logs will survive
Sources [S3] [S5].

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --list-boots` | man |
| all | `cat /proc/sys/kernel/printk` | man |

## Act

### S3 Dump blocked tasks and all-CPU backtraces
CONFIRM WITH HUMAN: writes a large burst to the kernel log and console; on a loaded or serial-console host this can slow it further.
Write one character per command. Sources [S1] [S2].

| Family | Command | Verified |
| - | - | - |
| all | `echo w > /proc/sysrq-trigger` | man |
| all | `echo l > /proc/sysrq-trigger` | man |
| all | `dmesg -T` | man |

### S4 Dump all tasks and memory state
CONFIRM WITH HUMAN: `t` prints every task and is very large; run it only if S3 was not enough.
Sources [S1] [S2].

| Family | Command | Verified |
| - | - | - |
| all | `echo t > /proc/sysrq-trigger` | man |
| all | `echo m > /proc/sysrq-trigger` | man |
| all | `dmesg -T` | man |

## Interpret
- if `kernel.sysrq` is 0 -> trigger-file writes still work for root; only keyboard and BREAK are blocked.
- if SSH is dead -> use a serial or BMC console: in `ipmitool -I lanplus ... sol activate` press `~B` right after a newline, then the key within 5 seconds; this needs `console=ttyS<N>` on the kernel line.
- if the console shows only a header line -> read the full output with `dmesg -T`; console loglevel hides the rest.
- if `sudo echo w > /proc/sysrq-trigger` is denied -> the redirect runs as your user; use a root shell.
- if older events are missing after a reboot -> run `journalctl -k -b -1`; SLES 15 keeps the journal volatile until `/var/log/journal` is created.

## Next
- hung-task-analysis: `w` shows tasks stuck in D state
- cpu-lockup-analysis: `l` shows a CPU looping
- rcu-stall-analysis: reports mention rcu stalls
- kdump-trigger-test: a vmcore is needed

## Guardrails
- Keep `b` (immediate reboot without sync) and `c` (crash) out of this runbook; `c` belongs to `kdump-trigger-test`.
- Keep a copy of `dmesg -T` output before any reboot.

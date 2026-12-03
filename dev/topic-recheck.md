# Re-check of topics and artifact labels after ADR 0010 and 0011

Status: proposal. Nothing is moved or relabelled by this file; the human decides which rows are applied. Scope: the front matter of all 153 cards under `deck/cards` (`id`, `topic`, `title`, `tools`, `artifacts`), with the Summary or the first Commands rows read where the front matter was unclear. Rules used: ADR 0010 (`live` means the output of commands run on a live host, distinct from `kernel-log`, the ring buffer text, and from `log`), ADR 0011 and the topic table of `dev/card-spec.md`. No new topic and no schema change is proposed.

Confidence: `high` means every Commands row of the card reads live state (or the card's own title says so) and a sibling card already sits in the proposed place; `low` means the card mixes kinds of evidence or the fit is a matter of taste.

## 1. Cards whose `artifacts` should become `live`

Current value is `[kernel-log]` unless the cell says otherwise. A proposed list keeps the old value where the card still reads that evidence.

### 1a. `live-system` (8 cards, all high)

| Card id | Current | Proposed | Reason |
| - | - | - | - |
| d-state-storage-wait-causes-and-first-evidence | kernel-log | live | Commands are `ps -eo pid,stat,comm` and `iostat -x <SECONDS> 2` |
| lsof-and-fuser-find-holders-of-a-file-or-mount | kernel-log | live | tools `lsof`, `fuser` on a running host |
| proc-parsing-pitfalls-comm-counters-and-permissions | kernel-log | live | title: parse `/proc` text |
| proc-pid-fd-limits-io-and-maps-files | kernel-log | live | title: files of one process, tools `cat`, `ls` |
| proc-pid-stat-and-status-fields-and-state | kernel-log | live | title: fields in `/proc/PID/stat` |
| proc-system-files-loadavg-stat-meminfo-and-vmstat | kernel-log | live | title: system `/proc` files |
| strace-attach-to-a-live-process-limits-and-cost | kernel-log | live | Summary: `strace -p` on a running process |
| stuck-process-first-split-by-state-letter-and-syscall | kernel-log | live | tool `ps`, state letter and current syscall |

### 1b. `packages` (4 cards)

| Card id | Current | Proposed | Reason | Confidence |
| - | - | - | - | - |
| livepatch-state-sysfs-directory-modules-and-taint | kernel-log | live | tools `lsmod`, `ls`, `cat` on live sysfs | high |
| package-manager-lock-holder-before-any-delete | kernel-log | live | tools `fuser`, `ls` on a running host | high |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | kernel-log | live | tools `zypper`, `dnf`, `dpkg` output | high |
| rpm-database-check-on-a-copy-before-rebuild | kernel-log | live | tools `rpm`, `rpmdb` run on a host; the data checked is a copy of the database, not a live one | low |

`package-history-sources-rpm-zypp-dnf-and-dpkg` keeps `log` (it reads history log files).

### 1c. `time-dns-tls` (4 cards, all high)

| Card id | Current | Proposed | Reason |
| - | - | - | - |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | kernel-log | live | tools `chronyc`, `hwclock`, `timedatectl` |
| crypto-policy-show-check-and-openssl-handshake-probe | kernel-log | live | tools `update-crypto-policies`, `openssl` probe |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | kernel-log | live | tools `getent`, `dig` |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | kernel-log | live | tools `dig`, `getent` |

### 1d. `performance` (21 cards)

All 21 use `[kernel-log]`. Thirteen run tools against the live host and have Commands rows that read it (high):

| Card id | Current | Proposed | Reason |
| - | - | - | - |
| bcc-tools-biolatency-runqlat-and-fs-slower-flags | kernel-log | live | tools `biolatency`, `runqlat`, `ext4slower`, `xfsslower` |
| bpftrace-one-liners-vfs-read-openat-and-run-queue-wait | kernel-log | live | tool `bpftrace` |
| bpftrace-privileges-list-probes-and-dry-run | kernel-log | live | tool `bpftrace` |
| ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities | kernel-log | live | tool `bpftrace` |
| iostat-extended-columns-and-first-report | kernel-log | live | tool `iostat` |
| iperf3-server-and-client-throughput-run | kernel-log | live | tool `iperf3` |
| mpstat-and-pidstat-per-cpu-and-per-task | kernel-log | live | tools `mpstat`, `pidstat` |
| numa-layout-numastat-and-numactl-views | kernel-log | live | tools `numactl`, `numastat` |
| perf-c2c-record-and-report-shared-cache-lines | kernel-log | live | tool `perf` |
| psi-some-and-full-pressure-files | kernel-log | live | Commands `cat /proc/pressure/cpu` and `memory` |
| stress-ng-load-generation-and-safety-limits | kernel-log | live | tool `stress-ng` |
| sysbench-cpu-memory-and-fileio-runs | kernel-log | live | tool `sysbench` |
| vmstat-columns-and-first-sample | kernel-log | live | tool `vmstat` |

Eight are low. Five read a saved sysstat archive rather than a live command: `kernel-log` is wrong for them, and no existing value fits exactly; `live` is the nearest because the data is the output of `sar` or `sadc` run on a host, but a saved file is outside the plain wording of ADR 0010 (output of commands run on a live host). The human may prefer to leave them or to use `log`. Three are method cards with no Commands rows (their text is advice or the reading of counters from live tools, not live output): the human may leave them.

| Card id | Current | Proposed | Reason |
| - | - | - | - |
| sar-read-a-saved-sysstat-data-file | kernel-log | live | Commands `sar -f <FILE>`; Summary: binary archive |
| sadf-export-formats-and-utc-timestamps | kernel-log | live | Commands `sadf -d <FILE>`; converts a data file |
| sar-block-device-paging-and-network-reports | kernel-log | live | tool `sar`, reads a data file |
| sar-cpu-run-queue-memory-and-swap-reports | kernel-log | live | Commands `sar -f <FILE> -u` |
| sysstat-collection-restart-marks-and-retention | kernel-log | live | Summary: `sa1` writes daily files through `sadc` |
| benchmark-method-baseline-repeat-and-tool-limits | kernel-log | live | no Commands rows; method card, tools `iperf3`, `stress-ng`, `sysbench`, `fio` |
| ebpf-tracing-overhead-and-measure-before-use | kernel-log | live | no Commands rows; advice from man pages, tools `bpftrace`, `biolatency`, `strace` |
| use-method-run-queue-and-saturation | kernel-log | live | no Commands rows; reads `/proc/loadavg` and `vmstat` columns as a method |

### 1e. Other topics

| Card id | Current | Proposed | Reason | Confidence |
| - | - | - | - | - |
| hung-task-knobs-and-live-d-state-evidence | kernel-log | live | title says live; Commands `sysctl kernel.hung_task_timeout_secs ...`, `ps -eo pid,stat,wchan:32,cmd` | high |
| kernel-memory-growth-slab-pagetables-kernelstack | kernel-log | live | Commands `cat /proc/meminfo`, `slabtop -o` | high |
| nfs-client-evidence-nfsstat-ss-and-rpcdebug | kernel-log | live | Commands `nfsstat -c`, `ss`; Summary: counters and sockets | high |
| nfs-hang-d-state-and-killable-waits | kernel-log | live | Commands `ps -eo pid,stat,wchan:32,comm`, `cat /proc/<PID>/stack` | high |
| oom-settings-and-cgroup-memory-counters | kernel-log | live | Commands `sysctl vm.panic_on_oom ...`, `cat /sys/fs/cgroup/<CGROUP>/memory.events` | high |
| support-state-facts-to-record-before-escalation | kernel-log | live | Commands `cat /etc/os-release`, `uname -r`, `cat /proc/sys/kernel/tainted` (topic `support-bundles` stays) | high |
| systemd-analyze-blame-critical-chain-time-and-verify | kernel-log | live | Commands `systemd-analyze time`, `blame`, `critical-chain` | high |
| systemd-boot-targets-and-required-versus-wanted-units | kernel-log | live | Commands `systemctl list-dependencies local-fs.target`, `list-jobs --after` | high |
| failed-unit-triage-is-system-running-and-systemctl-failed | log | live | Commands `systemctl is-system-running`, `--failed`: state, not log text | high |
| fstab-nofail-and-device-timeout-against-emergency-mode | kernel-log | live | Commands `findmnt --verify --fstab`, `systemctl daemon-reload`; the evidence is partly boot log | low |
| slow-user-lookup-nss-order-getent-and-pam-leg | log | log, live | Commands `cat /etc/nsswitch.conf`, `getent passwd <NAME>`; Summary also says read the log | low |
| kernel-taint-flags-decode | kernel-log, vmcore | kernel-log, vmcore, live | Commands `cat /proc/sys/kernel/tainted`; the card mainly decodes an oops header | low |
| kauditd-backlog-full-stall-and-failure-mode | kernel-log | kernel-log, live | Commands `auditctl -s`; the card also reads kernel log lines | low |
| sysrq-letters-that-crash-sync-remount-or-reboot | kernel-log | live | Commands `echo <LETTER> > /proc/sysrq-trigger` act on the live host | low |

Count: 8 + 4 + 4 + 21 + 14 = 51 cards. High confidence: 8 + 3 + 4 + 13 + 9 = 37; low: 14 (1 + 8 + 5).

## 2. Cards whose topic might fit a different existing topic

Wording used: `live-system` is "live /proc state and stuck-process evidence", `kernel-log` is "oops, panic, taint, hung-task and lockup evidence in logs", `time-dns-tls` is "clock sync, name resolution, TLS and crypto-policy probes", `performance` is "performance counters, sysstat archives, tracing and benchmark output".

| Card id | Current topic | Proposed topic | Reason | Confidence |
| - | - | - | - | - |
| hung-task-knobs-and-live-d-state-evidence | kernel-log | live-system | Summary: live evidence from knobs and two per-process files; sibling `d-state-storage-wait-causes-and-first-evidence` is in `live-system` | high |
| nfs-hang-d-state-and-killable-waits | kernel-log | live-system | Summary: a process stays in `D` in `ps` with no report; stuck-process evidence; but it also explains kernel code | low |
| kernel-memory-growth-slab-pagetables-kernelstack | kernel-log | live-system | Commands read `/proc/meminfo`, `/proc/vmallocinfo`, `slabtop -o`; `performance` is the other candidate | low |
| oom-settings-and-cgroup-memory-counters | kernel-log | live-system | Commands read `sysctl vm.*` and cgroup files; it sits next to `oom-kill-log-lines-global-versus-cgroup`, a log card | low |
| log-clock-jumps-and-time-source | system-log | time-dns-tls | tools `chronyc`, `timedatectl`; but the card is about reading log timestamps | low |
| slow-user-lookup-nss-order-getent-and-pam-leg | system-log | time-dns-tls | `nsswitch.conf` and `getent`, as in `dns-lookup-path-nsswitch-hosts-getent-versus-dig`; but it is user lookup, not name resolution | low |
| segfault-ip-to-library-offset | kernel-log | binary-analysis | Commands `readelf -l -W <LIB>` and `cat /proc/<PID>/maps` map an address to a file offset, as `pie-address-to-file-offset-in-a-core` does | low |
| log-routine-looking-lines-that-are-faults | system-log | kernel-log | Summary: lines come from a page-fault path that goes on to an oops; its siblings in `kernel-log` read the same lines | low |

E10 `performance` placements: no change proposed. The 21 cards fit the topic wording; the five sysstat cards are named in the wording ("sysstat archives"), and `psi-some-and-full-pressure-files` reads `/proc/pressure` but is a counter card. Only their `artifacts` change (section 1d).

E11 `system-log` and `kernel-log` placements: the nine moves of ADR 0011 already fixed the packages and clock/DNS cards. What is left is the five rows above taken from `kernel-log` (four to `live-system`, one to `binary-analysis`), the two from `system-log` to `time-dns-tls`, and the one from `system-log` to `kernel-log`. The systemd cards (`systemd-analyze-blame-critical-chain-time-and-verify`, `systemd-boot-targets-and-required-versus-wanted-units`, `failed-unit-triage-is-system-running-and-systemctl-failed`, `fstab-nofail-and-device-timeout-against-emergency-mode`) fit "service, boot" in `system-log`; only their `artifacts` change.

## 3. Counts per topic

| Topic | Now | After the 1 high move | After all 8 moves |
| - | - | - | - |
| vmcore | 15 | 15 | 15 |
| kernel-log | 35 | 34 | 31 |
| system-log | 33 | 33 | 30 |
| performance | 21 | 21 | 21 |
| process-core | 13 | 13 | 13 |
| live-system | 8 | 9 | 12 |
| binary-analysis | 10 | 10 | 11 |
| debug-artifacts | 5 | 5 | 5 |
| packages | 5 | 5 | 5 |
| support-bundles | 4 | 4 | 4 |
| time-dns-tls | 4 | 4 | 6 |
| Total | 153 | 153 | 153 |

`artifacts: live` count: now 0. After the high rows of section 1: 37. After all rows of section 1: 51.

## 4. Not proposed, and why

- No card ID, folder or `topic` change is applied; the table rows above are proposals for the human.
- `sysrq-dump-blocked-tasks-and-cpu-backtraces` keeps `kernel-log`: the commands write to the kernel ring buffer and the evidence is that text.
- The kernel-line cards (EDAC, IOMMU, link state, martian, netdev watchdog, conntrack, NVMe, SCSI, ext4, XFS, hung-task, RCU, lockup, oops) keep `kernel-log`; lines are the artifact, and a live command (`ip`, `lspci`, `ss`) only supports them.
- `log-alarming-wording-but-informational`, `log-lines-over-reading-pitfalls` and `log-line-triage-by-context` keep `system-log`: the card spec wording says "noise", and they teach how to weigh a line, not one subsystem.
- `core-file-not-written-checklist` and `core-dump-gates-rlimit-and-core-pattern` keep `[core]`; their live `cat` and `ulimit` rows check settings for a core, not live host state as the evidence.
- `debuginfo-package-per-family` stays in `debug-artifacts`: the topic wording names "fetching ... debuginfo"; `packages` is about package manager state, locks and solver conflicts.
- `strace-attach-to-a-live-process-limits-and-cost` stays in `live-system` and is not moved to `process-core` (that topic is for a process that died).
- `strace-last-syscalls-before-a-crash` and `strace-output-line-formats` keep `log` (a saved trace file); `apparmor` and `selinux` cards keep `log` (audit lines).
- The `performance` cards are not split or moved; the human may still relabel by `live`, `log` or leave the five sysstat cards.
- No `live` is proposed for `vmcore`, `binary-analysis` and `debug-artifacts` cards: their commands act on dump or binary files.

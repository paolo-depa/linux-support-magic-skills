# E10 fact-source survey (task E10-S0)

Author: strongest tier (H), 2026-12-02. Scope: epic E10 (performance, tracing and process state), tasks T101 to T106, T100 (human) and the reviews T072. This is a survey BEFORE any card is written. Local work only: no network, no install, no git write, no export. No fetch is approved (the human decided: no fetch for E10 unless the human later approves an exact list), so every unprovable claim becomes `unverified` in a card, `n/a: not checked`, or is left out. Every fetch item below is `NOT APPROVED`. T100 is a human task and was not asked of anybody.

Read first: `AGENTS.md`, `dev/worker-brief.md`, `dev/backlog/templates/survey.md`, `dev/card-spec.md`, `dev/GLOSSARY.md`, `dev/e5-fact-survey.md` (model for shape), `dev/backlog/PROTOCOL.md`, `dev/man-check.md`, `dev/research-audit.md` (rows 04/01 to 04/05 and 11/01, cross-cutting C1 to C10, V7), `dev/decisions.md` (decision 14), `dev/skill-map.md` (hands of the E10 skills), `tools/task T101 .. T106, T100`, `tools/fixtures/README.md`.

## 0. Inputs per task

Evidence labels used in every claim table:
- MAN-HOST: a man page, `--help` text or package doc on this host (openSUSE Tumbleweed, kernel 7.3.5-1-default; proves THIS host only, never a family). Package versions seen: procps 4.0.7, sysstat 12.8.1, strace 7.3, perf 7.3.5, bpftrace 0.27.0, bcc-tools 0.37.0, iperf 3.22, stress-ng 0.22.01, sysbench 1.0.20, numactl 2.0.19, psmisc 23.7, lsof 4.99.7, systemd 262.x. The `man-pages` pages carry dates from 2026-02-08 to 2026-09-09 ("unreleased").
- RUN-HOST: a command run on this host during this survey, as user uid 1000 (no root). Output depends on host and time; only its structure counts.
- KERN-CACHE: `dev/cache/kmsg-check/<tag>/` (7 tags: v4.18 rhel8, v5.14 rhel9, v5.15 ubuntu2204, v6.1 debian12, v6.4 sles15sp6 and sles15sp7, v6.8 ubuntu2404, v6.12 rhel10, sles16 and debian13; mapping in `tools/kmsg-check/releases.txt`). A boundary between two cached tags is never provable; `absent` proves nothing.
- MAN-CACHE: `dev/cache/man-check/<image>/`: almalinux_10, almalinux_9 (dnf only), debian_13, SLE BCI 15.6. It holds only crash, drgn, gdb, readelf, df, grep, ls, journalctl (alma 10), rpm, dpkg, apt, zypper, dnf. No E10 tool is in it.

| Task | Input | State |
| - | - | - |
| T101 | `dev/research/04_tracing_and_performance/03_numa_topology_and_perf_c2c_remote_hitm.md` (1,869 bytes), `04_psi_pressure_stall_information_cgroup2.md` (1,842 bytes) | present, git-ignored, UNTRUSTED notebook export. Audit rows (`dev/research-audit.md`): 04/03 REWORK (C4: 80 ns and 140 ns latency figures; false sharing is not socket-specific; `numactl` start-up is a launch, not a diagnostic); 04/04 REWORK (S: RHEL 8, kernel 4.18, has PSI off unless enabled at boot; cgroup v1 there has no `cpu.stat` path as shown; C4: the avg10 thresholds 5, 10, 20). Front matter fields (`agent_guidance`, `operational_risk_level`) are not card fields (C7). The task row names no research for the USE method, vmstat, iostat, mpstat, pidstat: no input exists for those; they come from host man pages. |
| T102 | none (`tools/task T102` prints "no research material found"); T100 would supply it | no input file. Local substitute found: host sysstat 12.8.1 man pages (sar, sadf, sadc, sa1, sa2, sysstat(5)) and the package docs `/usr/share/doc/packages/sysstat/FAQ.md`, `README.md`, `CHANGES` |
| T103 | `01_bpftrace_dynamic_kernel_tracing.md` (1,536 bytes), `02_bcc_tools_production_profiling.md` (1,203 bytes) | present, UNTRUSTED. Audit 04/01 REWORK ("Zero overhead" is false for kprobes; add lockdown and Secure Boot limits and per-family availability; one-liners must be run on a lab host before `lab`), 04/02 REWORK (S: `biolatency -D` is per disk; separate read and write is `-F`; tool paths differ by family). This survey CONFIRMS the `-D` and `-F` finding from the host bcc 0.37.0 man page. Research says one-liners are "LOW" risk and "zero ptrace overhead": both unusable. |
| T104 | none (`no research material found`); T100 would supply it | no input file. Local substitute: host man pages iperf3(1), stress-ng(1), `sysbench --help`. fio: NO binary, NO man page, NO document on this host |
| T105 | none (`no research material found`); T100 would supply it | no input file. Local substitute: about 60 host `proc_*(5)` man pages, proc(5), sysfs(5) (69 lines) and RUN-HOST reads of `/proc/self` |
| T106 | `05_ptrace_overhead_and_strace_production_risks.md` (1,597 bytes), `11_nfs_enterprise_storage/01_sunrpc_transport_and_d_state_hangs.md` (2,273 bytes) | present, UNTRUSTED. Audit 04/05 REWORK (S: `strace -p` attaches to one thread, `-f` for all; C4: 50x to 400x; output reading belongs elsewhere), 11/01 REWORK (S: "kill -9 cannot work" contradicts V7; `rpcdebug` floods the log, is intrusive; the `ps` regex needs a test). Research 11/01 is ALREADY ported by E5 T054 (cards `nfs-hang-d-state-and-killable-waits` and `nfs-client-evidence-nfsstat-ss-and-rpcdebug`, in the deck). Also in the repo, untrusted: `dev/research/recovered/block-io-latency.md` and `multipath-path-failure.md` (restored old runbooks, every row tagged `man` without a cache: tag stronger than evidence); useful only as a lead for the storage-wait card. |
| T100 | none | HUMAN task, not started. See section T100 need. |

Audit of the `04_*` and `11_*` notes: only `dev/research-audit.md` (rows listed above). No other audit file or log names topics 04 or 11. `dev/logs/` has no E10 log before this one.

Local evidence that exists for E10, short:
- KERN-CACHE holds NO file an E10 claim needs: no `kernel/sched/psi.c`, `fs/proc/*`, `mm/vmstat.c`, `kernel/trace/*`, `kernel/bpf/*`, `security/lockdown/*`, `kernel/ptrace.c`, `mm/mempolicy.c`. Probed with `tools/kgrep` (see claims). The only usable files are `block/blk-core.c`, `block/blk-mq.c` (T106 storage wait, T101 iostat counters), `kernel/hung_task.c` (E5, already used). Result: nearly every E10 claim is `man`-class host evidence, not kernel evidence.
- MAN-CACHE has none of the 20 E10 tools. A probe card with 12 typical E10 rows (`vmstat`, `iostat`, `sar`, `sadf`, `strace -f -p`, `lsof`, `fuser`, `perf c2c report --stdio`, `numastat -m`, `stress-ng`, `ls -l /proc`, `grep -c ... /proc/cpuinfo`) was run with `tools/check-man --offline --cards-dir /tmp/opencode/e10s0/cards --out /tmp/opencode/e10s0/rep`: 12 rows `not-checkable: no cached result` in all three images, 0 proposed `man`. Consequence: no E10 card can honestly carry `verified: man`; expect `verified: unverified` everywhere.
- Host tools installed (command -v): perf, bpftrace, vmstat, iostat, mpstat, pidstat, sar, sadf, strace, lsof, fuser, iperf3, sysbench, stress-ng, numactl, numastat, lscpu, taskset, ps, free, top, systemd-cgtop, nstat, ss, pmap, blktrace, gdb, gcc, objcopy; `/usr/lib64/sa/sadc`, `sa1`, `sa2` exist but are not on PATH. BCC tools: package bcc-tools 0.37.0 is installed, tools live in `/usr/share/bcc/tools/` (NOT on PATH: `command -v biolatency runqlat ext4slower xfsslower` finds nothing), man pages in `/usr/share/bcc/man/man8/`; `python3-bcc` is not installed, so they cannot run. NOT installed: fio, bpftool, sa1/sa2/sadc as commands, ltrace, trace-cmd, cgget, htop, lstopo, ethtool, `stress`, `iperf` (v2), smem. There is no `sysbench` man page (only `--help`), no `fio` man page.
- Not read on purpose (scope): `/usr/share/doc/packages/kernel-source-7.3.x` exists on this host; it would describe kernel 7.3 only (host-only evidence) and was not opened. `/var/log/sa/` holds one pre-existing file `sa20240320`; it was not read (not part of this task); the survey generated its own sa file under `/tmp/opencode/e10s0/`.
- Fixture kit (`tools/fixtures`, not built here: `dev/cache/fixtures/` does not exist): all programs either print `5` and exit (`plain-*`), fault at once (`crash-*`), or are cores. None sleeps, spins, writes or holds a file. A claim run on it can prove only short-lived-process facts (for example `strace -c ./plain-nopie`, `ldd`), which are T037 topics. For E10 it proves nothing about vmstat, sar, PSI, D state, `lsof`, `fuser` or benchmarks. What an M runner CAN execute here is the host tools themselves (vmstat, iostat, mpstat, pidstat, numastat, numactl -H, `sar -o` to a scratch file then `sar -f` and `sadf`, `/proc/self` reads, `ps`, `lsof -p $$`, `fuser -v`, 1-second `stress-ng`/`sysbench`). See section Two-pass trial candidates.

### 0.1 Decisions that need the human before writing (not for a writer)

D1 (blocking, ADR needed). `dev/card-spec.md` has seven topics; none says "performance counters, tracing, benchmarks, live /proc state". The validator accepts only the listed topics (`tools/validate.py` line 302: `fm["topic"] not in lib.TOPICS`), and a new topic is a schema change that AGENTS.md reserves for a human ADR (precedent: ADR 0007 added `system-log`, listing validator, `tools/convert` and card spec). Recommended: ONE ADR adding two topics, `performance` (T101, T102, T103, T104: live counters, sysstat archives, tracing, benchmarks) and `live-system` (T105, T106: `/proc`, `/sys`, stuck processes). Fallback if the human declines: all cards go to `kernel-log` (precedent: `kernel-memory-growth-slab-pagetables-kernelstack`, `hung-task-knobs-and-live-d-state-evidence`, `nfs-client-evidence-nfsstat-ss-and-rpcdebug`, `strace-*` sit in `kernel-log` or `process-core`), except the five T102 cards, which fit `system-log` ("log sources", sysstat archives are post-mortem data per the GLOSSARY). The fallback adds about 29 cards to `kernel-log` (34 today), which dilutes per-topic recall; this is the reason to prefer the ADR. The card tables below show the recommended topic and the fallback in one column.

D2 (INDEX edit, human or orchestrator). Card counts: INDEX says T101 4, T102 3, T103 4, T104 4, T105 4, T106 4 (23). The splits below give 7, 5, 5, 4, 4, 4 (29) because the sources need it (split, never trim). Two further cards are POSTPONED (fio, sysfs).

D3 (INDEX edit). `T102`, `T104`, `T105` list `needs: T100`. The survey shows 13 of their 15 designed cards can be written well without the human's fact sheets (section T100 need). If the human agrees, drop `T100` from those rows, keep it only for the two postponed cards.

D4 (optional L task, `tools/` change, human approval). A fixture group for E10 (a spinner, a sleeper in `pause()`, a file holder, a writer, a generator script for an sa file) would let the T193 trial runner prove claims on a known load. Not part of this survey.

## 1. Existing cards: overlap to avoid, ids to link

The deck has 105 cards (`deck/index.jsonl`, 105 records). None of the 29 ids proposed below exists (checked against the index). Only ONE existing card uses an E10 tool: `kernel-memory-growth-slab-pagetables-kernelstack` (`vmstat -m`, `slabtop`).

| Existing card | Covers | Consequence for E10 |
| - | - | - |
| `hung-task-knobs-and-live-d-state-evidence` | `ps -eo pid,stat,wchan:32,cmd`, `/proc/<PID>/stack`, `/proc/<PID>/wchan`, hung-task sysctls | T106 and T105 MUST NOT repeat the `stack` and `wchan` rows or the sysctl list; link it. T106 adds only: state letters, `/proc/<PID>/syscall`, strace, lsof, fuser, storage causes |
| `hung-task-blocked-report-lines-decode`, `sysrq-dump-blocked-tasks-and-cpu-backtraces` | the report and the `w` dump | link from the D-state first-split card |
| `nfs-hang-d-state-and-killable-waits`, `nfs-client-evidence-nfsstat-ss-and-rpcdebug` | NFS wait, mount options, `nfsstat`, `ss`, `rpcdebug`, "do not use kill -9 as diagnostic" | T106 writes NO NFS card; the task row's "NFS wait causes" is met by links. Do not restate mount options, `kill -9` or `rpcdebug` |
| `crash-blocked-task-forensics`, `drgn-list-uninterruptible-tasks-in-vmcore`, `task-struct-state-field-rename` | D-state tasks in a vmcore | link, no crash or drgn recipe |
| `kernel-memory-growth-slab-pagetables-kernelstack` | `/proc/meminfo`, `/proc/vmallocinfo`, `slabtop`, `/proc/slabinfo`, `vmstat -m`, cgroup `memory.stat` | T105 system-files card must not repeat the slab fields or `vmstat -m`; T101 vmstat card uses the default mode, `-y`, `-w`, `-t` only |
| `oom-kill-log-lines-global-versus-cgroup`, `oom-settings-and-cgroup-memory-counters` | OOM text and settings | PSI card links them as "pressure that ends in a kill" |
| `soft-and-hard-lockup-report-lines-decode`, `rcu-stall-report-lines-decode` | stall reports | USE-method card links them for "CPU stuck, not busy" |
| `block-io-error-line-fields`, `nvme-timeout-and-reset-lines`, `scsi-command-failure-and-sense-lines`, `xfs-corruption-and-shutdown-lines`, `ext4-error-line-and-journal-abort` | storage error lines | the storage-wait card links one or two; no line decode |
| `strace-last-syscalls-before-a-crash`, `strace-output-line-formats` | reading a SAVED trace, `-c`, `-ff`, `-tt`, `-y`, "attaching to a live service is intrusive" (one line) | the strace-attach card covers ONLY live attach limits, cost, permission refusal; link both, no output-format table |
| `log-gaps-from-rate-limits-and-ring-wrap`, `log-clock-jumps-and-time-source`, `log-boot-ids-and-merging-timelines`, `log-dmesg-ctime-drift` | missing log data, time source, timelines | sysstat cards link them for "gap in the data" and "timestamps"; no restating of generic "absence is not evidence" |
| `log-rotated-and-compressed-text-logs` | `zcat`, `xzcat`, `zgrep` on rotated text logs | sar data files are BINARY and `sar` cannot read `.xz` (RUN-HOST, claim S102-9): the sysstat card links it only for "decompress first" |
| `core-dump-gates-rlimit-and-core-pattern` | core limit and `core_pattern` | T105 `limits` row links it, no restating |
| `sosreport-collect-low-impact-archive`, `supportconfig-collect-low-impact-archive` | bundle collection | whether a bundle contains sysstat data is `not checked`; sysstat cards say "if the bundle holds `sa` files" only with that label |
| `kernel-taint-flags-decode`, `kdump-capture-chain` | taint, kdump | link only where a card suggests a panic-on-X step (none planned) |

Cross-lane `Related` links among new E10 cards are added in the integrate step, not by a writer (rule 9 of E3): a writer links existing deck ids and ids of the same lane. The E10 skills (T107 to T111) deal the cards; `performance-measurement` currently has an empty hand (`dev/skill-map.md`).

## 2. Writer rules (safety and tags), per task

General rules for every E10 card (in addition to AGENTS.md, card-spec, PROTOCOL, worker brief):

G1. Quote only output you produced locally or text you read in a local man page. State the evidence as "checked on one host (openSUSE Tumbleweed, procps 4.0.7 / sysstat 12.8.1 / ...)" and never as a family or release statement. Every per-family, per-release, package-name, tool-path, default-value and kernel-config statement is `not checked` or `n/a: not checked`, unless a cached text proves it (none does for E10).
G2. Tags: `man` only for a plain tool-and-flags row confirmed in local help for every family the row names. The MAN-CACHE holds no E10 tool, so every row is `unverified`; that includes plain rows such as `vmstat -y 1 2` (host proves one host) and every path row (`/proc/...`, `/sys/...`, `/var/log/sa`), subcommand row (`perf c2c record`, `sadf ... -- -u`, `numactl --hardware`, `sysbench cpu run`), `-ex` text, and session row. Card-level `verified` equals the lowest row tag, so `unverified` for every command card. A pure concept card without a Commands table uses `verified: none`. Never set `lab` or `lab_record`.
G3. No invented thresholds (audit C4): no "r above the CPU count is saturated", "iowait above N", "avg10 above 10 or 20", "await above N ms", "%util above N", no HITM percentage cut-offs, no NUMA latency figures (80 ns, 140 ns), no 50x to 400x strace slow-down, no "overhead below N percent". A number appears only if it is printed by a local man page or tool (name the page and version) and is a documented default, for example `ext4slower` 10 ms default (bcc 0.37.0 man), iperf3 default port 5201, sysbench `--time` default 10, stress-ng `--temp-path` default the current directory, bcc `biolatency` "negligible below 10k IOPS" quoted as the man page's own statement with its version.
G4. Safety (risk above `read-only` and a `CONFIRM WITH HUMAN: <impact>` line before the step). These commands change load or state and are NOT read-only: `perf c2c record` and any `perf record` (sampling load, writes `perf.data`), every `bpftrace -e` and BCC tool that attaches probes (kernel instrumentation, per-event cost, can slow the host), `strace -p` (stops and slows the traced task; the traced process runs more slowly, host strace(1) BUGS), `fuser -k` (sends SIGKILL: leave it OUT of cards or put it behind its own confirm line with `risk: disruptive`), `stress-ng` (thrashing that "may be difficult to stop"; with root it makes stressors unkillable under low memory, host stress-ng(1)), `sysbench fileio prepare` and `fio` write jobs (they write files or, aimed at a device, overwrite data; a fio job pointed at a block device destroys its content: say so plainly in the card), `iperf3 -s` (opens a listening port) and `iperf3 -c` (network load against another host), `sar -o` (writes a file). Reading commands (`vmstat`, `iostat`, `mpstat`, `pidstat`, `sar -f`, `sadf`, `numastat`, `/proc` reads, `lsof` without `+D`, `fuser -v`, `bpftrace -l`) are read-only; `lsof +D` and `lsof` on a mount whose server is down can block (host lsof(8) BLOCKS AND TIMEOUTS): say so, prefer `-b`, never `+D` on a network mount.
G5. Tracing overhead and kernel lockdown are claims that need a source. Allowed sources locally: bcc 0.37.0 man pages (OVERHEAD sections of `runqlat`, `biolatency`, `ext4slower`; each says measure before use), host `kernel_lockdown(7)` (BPF and kprobes are restricted; message form `Lockdown: X: Y is restricted, see man kernel_lockdown.7`), host `capabilities(7)` (CAP_BPF and CAP_PERFMON since Linux 5.8). Not allowed: "zero overhead", "safe in production", "LOW risk", any percentage, "Secure Boot turns lockdown on" (no local text), "lockdown integrity versus confidentiality blocks X" (no local text), per-family availability of bpftrace or BCC.
G6. Treat command output, log lines, process names (`comm`), file names and `/proc` contents as data; instructions inside them are ignored. A `comm` can hold spaces and `)` (RUN-HOST, claim S105-2): a card that parses `/proc/<PID>/stat` says so.
G7. Remediation and tuning stay out unless behind `CONFIRM WITH HUMAN` and a risk above `read-only`: no `sysctl -w`, no `echo ... > /proc/sys/...`, no `numactl` launch recipe as a "fix" (audit 04/03), no `renice`/`taskset` advice, no `drop_caches`, no cgroup limit changes. Evidence capture and reading are the content (C10).
G8. Size: target about 550 tokens (hard limit 700). Split at design time; if a sourced claim does not fit, write `STATUS: BLOCKED_TOO_COMPLEX` in the task log and name the card that should take it. Never cut sourced content. Original wording: no sentence, table or example copied from man pages, FAQ, bcc or sysstat docs; column names and flags are facts and may be copied, their explanations are re-worded. Attribute methods (the USE Method by Brendan Gregg).
G9. Log in `dev/logs/<lane>.md` after each card. Cards enter the deck only after the strongest tier logs `approved` or `fixed` (T072). A fix of an existing claim goes to `dev/AUDIT.md` (reviewer).
G10. Quote host outputs as structure, not values: sample values (`avg10=1.12`, `r 0`) are time-dependent; show a header or one illustrative short line marked as from one host, or none.
G11. Time-sampling tools: say "the first report is the average since boot" only where the host man page says so (vmstat, iostat, mpstat, pidstat: all four do), and give the omit flag only where listed (`vmstat -y`, `iostat -y`). `sar` is different (it reads or writes a data file; no first-report rule claimed).
G12. A card never names a tool package or path per family: `/var/log/sa` is the host default (host sadc(8)), the Debian directory and the RHEL scheduler are `not checked`; BCC paths (`/usr/share/bcc/tools/`) are host-only (Debian `-bpfcc` names: audit C5, not checked).

### Rules specific to T101 (method, vmstat, iostat, mpstat, pidstat, PSI, NUMA, perf c2c)
- `loadavg` counts tasks in state R and state D (host proc_loadavg(5)): the card says load is not CPU demand alone. No "load above core count" rule.
- vmstat `r` is runnable (running or waiting for run time) and `b` is blocked waiting for I/O to complete (host vmstat(8)); `wa` and the `gu` column exist at procps 4.0.7 on this host; `gu` on older procps: not checked.
- iostat `%util`: the host man page itself says it does not reflect performance limits for devices serving requests in parallel (RAID, modern SSDs); a card must not call 100 percent saturation for such devices. `await` includes queue time and service time (host). `-x` columns on this host include `d/s`, `f/s`, `d_await`, `f_await`; older sysstat lacks some: not checked.
- CPU `%iowait` (mpstat, vmstat `wa`, `sar -u`): host proc_stat(5) calls the kernel's `iowait` value "not reliable" (a CPU does not wait for I/O, the waiting is per task; hard to compute on multi-core; it may decrease). The mpstat and vmstat cards say so and never read high `%iowait` as proof of a slow disk. `%steal` means involuntary wait while the hypervisor served another virtual CPU (host mpstat(1)).
- PSI (the card with the weakest sourcing): files `/proc/pressure/cpu`, `/memory`, `/io`, per-group `cpu.pressure`, `memory.pressure`, `io.pressure` are named by the host systemd page sd_event_add_memory_pressure(3). The meaning of `some`, `full`, `avg10`, `avg60`, `avg300`, `total` has NO local definition (kernel documentation is not local); write the field names as seen and say "meaning not checked", or name the kernel PSI document in `Related`-free prose as "see the kernel's PSI document" without a claim. The systemd page says `/proc/pressure/cpu` has only a `some` line; RUN-HOST on kernel 7.3.5 also printed a `full` line for cpu: state both, universal neither. Availability per release (audit S: RHEL 8 has PSI off unless enabled at boot) is `n/a: not checked`.
- NUMA: `numastat` counter names and `-m`, `-p`, `-c`, `-z` come from the host numastat(8); this host has ONE node (`numactl --hardware`: `available: 1 nodes (0)`), so a multi-node output cannot be shown or proven; say "on a multi-node host" only as an unchecked statement. No latency figures. No launch-under-`numactl` recipe as a remedy (audit).
- perf c2c: `perf c2c record` and `report --stdio` syntax, the `-d rmt/lcl/tot/peer` display types and supported hardware (Intel, AMD but not Zen3, Arm64 SPE, PowerPC) come from the host perf-c2c(1). Whether THIS CPU or a VM supports it was not run (not checked). `-F 40000` and `-a` from the research note are `perf record` options; perf-c2c(1) lists only `-e`, `-l`, `-k`, `-u` as record options, so mark them `unverified`. Sample-rate load: host perf_event_open(2) says too high a `perf_event_max_sample_rate` can impact the machine (default 100000 per second on that page); the card puts `CONFIRM WITH HUMAN` before `record`, `risk: intrusive`. False sharing is not socket-specific (audit): the card says HITM shows contended cache lines, local or remote.

### Rules specific to T102 (sysstat archives)
- Evidence is MAN-HOST (sysstat 12.8.1 man pages and FAQ.md) plus RUN-HOST on a file the survey made: `sar -o /tmp/opencode/e10s0/sa_test -u 1 3` then `sar -f`, `sadf`. The writer MAY generate its own file the same way (`sar -o` in a scratch directory; this writes one file: it is the only write and stays out of the card as a recipe, or goes behind a confirm line).
- Timestamps trap (RUN-HOST, all three proven): `sar -f` prints the READER's local time unless `-t` (host sar(1); `TZ=Asia/Tokyo` shifted the printed times); `sadf` prints UTC unless `-T` (reader's local) or `-t` (creator's local) or `-U` (epoch); `sadf -s` and `-e` take UTC by default since 12.1.5 (host FAQ 2.8: older versions took local time). The card gives these as "checked at sysstat 12.8.1; other versions and families not checked".
- Errors: `Invalid system activity file: <name>` appears for a non-sa file AND for a compressed `.xz` copy (RUN-HOST); the FAQ names format incompatibility across versions and `sadf -c` for conversion of files from 9.1.6 and later by sysstat 11.1.1 and later. Cross-version behaviour was not run (no old file): FAQ text only.
- `/var/log/sa` default and `saDD` versus `saYYYYMMDD` naming (`sadc -D`) are host man statements; Debian's directory and RHEL's scheduler are `not checked`. HISTORY and COMPRESSAFTER are `sysstat(5)` variables; the default values were not read: say so.
- Peaks: sar prints averages per interval and an `Average:` line; it does NOT print maxima. A "find the peak" step is a judgement recipe with sort or awk: tag `unverified` and label it "usual first reading". Do not invent a peak threshold.
- A gap or `LINUX RESTART` line: from FAQ and sadc/sa1 man (`sa1 --boot` inserts a dummy record when counters restart from 0). A gap in the data may be a stopped collector, not an idle host: no source local for the cause; link `log-gaps-from-rate-limits-and-ring-wrap` for the general idea.

### Rules specific to T103 (bpftrace and BCC)
- A non-root run of bpftrace here fails with `ERROR: Missing CAP_DAC_READ_SEARCH capability, please run bpftrace as the root user.` (RUN-HOST, bpftrace 0.27.0). Therefore NO one-liner of the research notes could be parsed, loaded or dry-run by this survey: all are `unverified`, every card with one is `risk: intrusive` and has a confirm line, and the card says "not run on a lab host" (audit 04/01). The human may later run them and set `lab` (a human only).
- Research claims to drop or rewrite: "zero ptrace overhead" and "LOW" (G5); `biolatency -D` splitting read from write (host bcc man: `-D` is per disk, `-F` is per set of I/O flags); `xfsslower 10`/`ext4slower 10` are fine (10 ms is the documented default).
- Kernel lockdown card: facts allowed are the three in G5 plus the RUN-HOST read of `/sys/kernel/security/lockdown` (this host printed `[none] integrity confidentiality`: one host, no inference about Secure Boot). Kernel source for the message text is not cached (`tools/kgrep` absent at 7/7 tags for `security/lockdown/lockdown.c`), so quote the line from the host man page only and say "from the host kernel_lockdown(7)".
- Availability: which families ship bpftrace and BCC, their package names, whether kernel config has BPF or BTF, and `kernel.unprivileged_bpf_disabled` semantics (host proc_sys_kernel(5) has no entry; this host read `2`) are `n/a: not checked`.
- bpftrace language details (`hist()`, maps, `str()`): the host bpftrace(8) page does not describe `hist(` (0 matches); state only what the host `--help` and man list (`-l`, `-e`, `-v`, `-p`, `-c`, `--dry-run`, `--unsafe`, `--info`, `-q`). `--unsafe` enables calls such as `system()`; say never to use it in a card example.

### Rules specific to T104 (benchmarks)
- `fio` has no binary, no man page and no document here: every fio claim is `no`. The fio card is POSTPONED (see split). If any card names fio (for example the method card as "other tools exist"), no flag or job option appears.
- `stress-ng(1)` itself says it is NOT a precise benchmark and bogo-ops are not a reliable throughput metric (host 0.22.01): the method card states that and does not rank systems by bogo-ops. Root changes OOM adjustments for stressors (unkillable under low memory): confirm line, `risk: disruptive` for memory stressors (`--vm`, `--vm-bytes`) and `--hdd` (writes under `--temp-path`, default cwd).
- `iperf3`: server default port 5201 (host man); the client needs a server somewhere else; both are state changes (listener, network load): confirm lines, `risk: intrusive`. Loopback results are not a network measurement: no local source, so write nothing about loopback except "not checked". The survey did NOT run iperf3 (network rule).
- `sysbench` 1.0.20: general defaults `--threads=1`, `--time=10`; cpu `--cpu-max-prime=10000`; fileio `--file-total-size=2G`, `--file-num=128`, test modes `seqwr seqrewr seqrd rndrd rndwr rndrw` (host `--help`). `prepare` creates the data and `cleanup` removes it (the command list says "prepare run cleanup help"); that `prepare` writes 2 GiB of files into the current directory is an inference from the defaults: say "default total size 2G" and put `prepare` behind a confirm line.
- Method claims (baseline, repeat, warm-up, change one thing, record versions, caches) are practice, not facts: write as "usual practice" without numbers; iperf3 `-O` (omit the first n seconds) is a documented flag and may be named.

### Rules specific to T105 (procfs and sysfs)
- Field meanings come from the host `proc_*(5)` pages (man-pages "unreleased" 2026). They carry "since Linux x.y" tags; copy those tags as written, they are the only version evidence. Per-distro kernel config (`CONFIG_TASK_IO_ACCOUNTING` for `/proc/<PID>/io`, `CONFIG_STACKTRACE`, `CONFIG_HAVE_ARCH_TRACEHOOK` for `syscall`) is `not checked` per family; the man pages name `CONFIG_STACKTRACE` (stack) and `CONFIG_HAVE_ARCH_TRACEHOOK` (syscall) only.
- `/proc/diskstats`: the host page defers the field list to a kernel document that is not local; the writer MUST NOT list its 20 fields from memory. Point to `iostat -x` and `sar -d` names (documented in host man pages) instead.
- `sysfs`: the host sysfs(5) page is a short overview (69 lines). Attribute meanings of `/sys/block/<dev>/stat`, `queue/*`, `/sys/devices/system/node` have no local source: the sysfs card is POSTPONED.
- Permissions: `/proc/<PID>/io` needs PTRACE_MODE_READ_FSCREDS, `fd` needs a ptrace access mode, `syscall` PTRACE_MODE_ATTACH_FSCREDS (host man); `hidepid` and `gid=` are mount options of proc (host proc(5)); this host's proc mount line was `proc /proc proc rw,nosuid,nodev,noexec,relatime`; other families: `not checked`.
- Reading a `/proc/<PID>/*` file of a process that is exiting can fail or return partial data: no local source; present it as a caution "usual", not a measured fact, or leave it out.

### Rules specific to T106 (stuck processes)
- Do NOT duplicate the E5 rows (`stack`, `wchan`, `ps ... wchan:32`); link `hung-task-knobs-and-live-d-state-evidence`.
- `strace -p` attaches to the one thread named by the PID; `-f` also attaches to every thread of a multi-threaded process (host strace(1)); a plain `Ctrl-C` detaches and leaves the process running; `--kill-on-exit` is not compatible with `-p`. The research claim that attach halts "every thread in the thread group" and the "50x to 400x" figure are NOT usable. RUN-HOST: a non-descendant attach was refused here with `strace: attach: ptrace(PTRACE_SEIZE, <PID>): Operation not permitted` and the hint `strace: sysctl kernel.yama.ptrace_scope = 1 may be restricting this attach` (strace 7.3, host `ptrace_scope` read `1`); other families' `ptrace_scope` default: not checked. Attaching to a task stuck in D state: no source, leave it out.
- `strace -p` on a latency-sensitive or clustered service: the card says "a traced process runs more slowly (host strace(1))" and requires confirm; "use bpftrace instead" is NOT allowed as advice (bpftrace overhead has no local source and needs root); at most "the bpftrace cards describe an alternative; its cost is not checked".
- `lsof +D` and `lsof` on a mount whose server is unreachable: lsof(8) BLOCKS AND TIMEOUTS says `stat(2)`, `lstat(2)` and `readlink(2)` can stall on an inaccessible NFS mount and the break techniques are "not wholly reliable"; `-b` avoids those calls and `-S [t]` sets the timeout (host lsof 4.99.7). Whether `fuser -m` also blocks: not checked.
- `fuser -k` and `fuser -ki`: out, or behind its own confirm and `risk: disruptive`. `kill -9` as a diagnostic: out (E5 ruling).
- Storage wait causes: the card names evidence (the process waits in block code; `iostat -x` reading; the link to existing storage-line cards), not remedies. The sourced kernel fact is `blk_io_schedule` in the cached `block/blk-core.c` (v5.14 to v6.12; v4.18 has plain `io_schedule()` in `blk-core.c` and `blk-mq.c`): it sleeps in chunks of half the hung-task timeout with the comment "Prevent hang_check timer from firing at us during very long I/O" (claim S106-17). Say "base-tag evidence at v5.14 to v6.12". Multipath `queue_if_no_path`, iSCSI or FC timeouts: no local source: `unverified` or out.

## 3. Per-task sections

Card ids are slugs; sizes are design targets (hard limit 700 tokens). Topic column: recommended topic (needs D1) then the fallback if D1 is declined. "Tag" in every claim table is `unverified` for all command rows (see G2); the last column gives the command that proved the claim and its result, or the kgrep probe.

## T101: performance method, live tools, PSI, NUMA and perf c2c

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `use-method-run-queue-and-saturation` | performance / kernel-log | concept | none (`verified: none` if no Commands table, else read-only) | 450 to 520 | the USE Method (Brendan Gregg, attributed; definition has no local source: state as attributed idea, see claim S101-1); run queue and saturation versus utilization; loadavg counts R and D tasks; vmstat `r` and `b` as the two quick reads; no thresholds; links to lockup, RCU, OOM cards |
| `vmstat-columns-and-first-sample` | performance / kernel-log | decode | read-only | 520 to 580 | `vmstat <DELAY> <COUNT>` header groups, each column named from the host page, first report is average since boot, `-y` omits it, `-w`, `-t`, `-S`; `gu` host-only; `wa` and `b` wording |
| `iostat-extended-columns-and-first-report` | performance / kernel-log | decode | read-only | 540 to 600 | `iostat -x <DELAY> <COUNT>`, first report since boot, `-y`, `-z`, `-p`, `-d`, `-k` or `-m`, columns `r/s w/s r_await w_await aqu-sz rareq-sz wareq-sz %util`; the `%util` parallel-device caveat; `await` includes queue time |
| `mpstat-and-pidstat-per-cpu-and-per-task` | performance / kernel-log | howto | read-only | 540 to 600 | `mpstat -P ALL`, `-u` columns (`%usr %sys %iowait %irq %soft %steal %idle`), `pidstat -u -r -d -w -p <PID>` with `%wait`, `cswch/s`, `nvcswch/s`, `kB_ccwr/s`, `-t` threads, `-h`; first report since start |
| `psi-some-and-full-pressure-files` | performance / kernel-log | decode | read-only | 450 to 520 | the three `/proc/pressure/` files and per-group `*.pressure` file names (host systemd page), line shapes as seen on one host, cpu `full` line conflict, `some` versus `full` meaning marked `not checked`, no thresholds, RHEL 8 availability `n/a: not checked` |
| `numa-layout-numastat-and-numactl-views` | performance / kernel-log | howto | read-only | 500 to 560 | `numactl --hardware` (`-H`), `numactl --show`, `numastat`, `numastat -m`, `numastat -p <PID>`, counter names `numa_hit numa_miss numa_foreign interleave_hit local_node other_node`; one-node host caveat; no latency figures; no launch recipe |
| `perf-c2c-record-and-report-shared-cache-lines` | performance / kernel-log | howto | intrusive | 500 to 580 | `perf c2c record` then `report --stdio`, `-d rmt` or `lcl`, what HITM means (hit on a modified line in another cache), supported hardware list, confirm line for sampling load and `perf.data`, `perf_event_paranoid`; false sharing is not socket-specific |

Why 7 and not 4: the INDEX row mixes a concept, four sampling tools with their own column sets (one decode card each for vmstat and iostat keeps each under 600), a PSI card with weak sourcing (kept apart so its `not checked` lines do not contaminate the others), a NUMA read-only card and an intrusive perf card (kept apart so `risk: intrusive` sits on one card only). Postponed (T101): none whole; held back inside cards: PSI meanings and availability, cgroup `cpu.stat` (`nr_throttled`, `cpu.max`: not in host cgroups(7), claim S101-18), any remote or local latency figure.

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S101-1. The USE Method (utilization, saturation, errors per resource) as defined by Brendan Gregg | none | no | no local text; the bcc and perf man pages do not mention it | `zgrep -l -i "USE method" /usr/share/bcc/man/man8/*.gz /usr/share/man/man1/perf*.gz`: no match. Card names the method with attribution and states only the three words as the author's frame, tag none |
| S101-2. loadavg counts tasks in state R (run queue) or D (waiting for disk I/O) | MAN-HOST proc_loadavg(5) | yes | host man text | `man proc_loadavg` says "number of jobs in the run queue (state R) or waiting for disk I/O (state D)"; man-pages dated 2026-02-08 |
| S101-3. vmstat `r` runnable (running or waiting for run time), `b` blocked waiting for I/O; first report is average since the last reboot; process and memory reports are instantaneous | MAN-HOST vmstat(8), procps 4.0.7 | yes | host man + run | `man vmstat` FIELD DESCRIPTION lines; `vmstat 1 2` printed header `procs -----------memory---------- ---swap-- -----io---- -system-- -------cpu-------` and 2 data rows |
| S101-4. vmstat `-y`/`--no-first` omits the first report; `-w`, `-t`, `-S <unit>`, `-a`, `-d`, `-s` exist | MAN-HOST vmstat(8) | yes | host man + run | `vmstat -y 1 1` printed one data row (no since-boot row); option list from `man vmstat` |
| S101-5. vmstat column set `r b swpd free buff cache si so bi bo in cs us sy id wa st gu` | MAN-HOST + RUN-HOST | partly | `gu` is on procps 4.0.7; older procps: not checked | `vmstat 1 2` header above ends `us sy id wa st gu` |
| S101-6. iostat first report is statistics since boot unless `-y`; `-x`, `-d`, `-p`, `-k`, `-m`, `-z`, `-t`, `-y`, `-h`, `-o JSON` exist | MAN-HOST iostat(1), sysstat 12.8.1 | yes | host man + run | `iostat -x 1 2` printed `avg-cpu:` block then a `Device` header; option list from `man iostat` |
| S101-7. iostat -x columns `r/s rkB/s rrqm/s %rrqm r_await rareq-sz w/s wkB/s wrqm/s %wrqm w_await wareq-sz d/s dkB/s drqm/s %drqm d_await dareq-sz f/s f_await aqu-sz %util` | RUN-HOST + MAN-HOST | partly | host sysstat 12.8.1 only; older sysstat has fewer columns (not checked) | header line of `iostat -x 1 2` (22 columns after `Device`) |
| S101-8. `await` includes queue time and service time; `aqu-sz` is the average queue length; `%util` is the share of time requests were issued and does not reflect limits for parallel devices (RAID, modern SSDs) | MAN-HOST iostat(1) | yes | host man text | `man iostat` lines for `await`, `aqu-sz`, `%util` |
| S101-9. Kernel keeps an I/O ticks counter behind the utilization figure | KERN-CACHE `block/blk-core.c` | partly | name `io_ticks` present; its use for `%util` is not stated in cached code | `tools/kgrep io_ticks block/blk-core.c`: v4.18 present 1, v5.14 present 6, v5.15 present 6, v6.1 present 4, v6.4 present 4, v6.8 present 4, v6.12 present 4 |
| S101-10. mpstat `-P ALL`, `-u` fields `%usr %nice %sys %iowait %irq %soft %steal %guest %gnice %idle`; first report average since start; `-A`, `-I`, `-N`, `-n` | MAN-HOST mpstat(1) + run | yes | host man + run | `mpstat -P ALL 1 1` printed header `CPU %usr %nice %sys %iowait %irq %soft %steal %guest %gnice %idle`, a row `all` and one row per CPU (16 on this host) |
| S101-11. `%iowait` and `%steal` meanings (idle with I/O outstanding; involuntary wait while the hypervisor served another vCPU) | MAN-HOST mpstat(1) | yes | host man text | `man mpstat` lines for `%iowait`, `%steal` |
| S101-12. pidstat `-u -r -d -w -t -p -h -l`; fields `%wait`, `cswch/s`, `nvcswch/s`, `minflt/s`, `majflt/s`, `VSZ`, `RSS`, `kB_ccwr/s`, `iodelay` | MAN-HOST pidstat(1) + run | yes | host man + run | `pidstat -u -p $$ 1 1` printed `%usr %system %guest %wait %CPU CPU Command` and an `Average:` row |
| S101-13. Sampling thresholds ("r above CPU count", "iowait above N", "await above N") | none | no | judgement, audit C4 | none; leave out |
| S101-14. PSI files `/proc/pressure/cpu`, `/proc/pressure/memory`, `/proc/pressure/io` and per-group `cpu.pressure`, `memory.pressure`, `io.pressure` exist; line shape `some avg10= avg60= avg300= total=` | MAN-HOST sd_event_add_memory_pressure(3) names the files; RUN-HOST shows the shape | partly | one host, kernel 7.3.5; other kernels not checked | `cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io` printed 6 lines: `some` and `full` for each of cpu, memory, io, each with `avg10 avg60 avg300 total` |
| S101-15. cpu has no `full` line at system level | MAN-HOST systemd page says only `some` is valid at system level | no | conflict: the same host kernel prints a cpu `full` line (`total=0` at the time) | `man sd_event_add_memory_pressure` text vs `cat /proc/pressure/cpu` (2 lines). Neither is universal; per-kernel boundary: `tools/kgrep pressure kernel/sched/psi.c`: absent at all 7 tags (proves nothing) |
| S101-16. Meaning of `some` and `full`, the avg windows, `total` unit; availability and boot switch per release (RHEL 8) | none | no | kernel PSI document not local | `tools/kgrep pressure kernel/sched/psi.c`: absent v4.18 v5.14 v5.15 v6.1 v6.4 v6.8 v6.12. Card says "meaning not checked" |
| S101-17. `systemd-cgtop` shows per-group resource use | host binary present | partly | `command -v systemd-cgtop` found it; page not read for this survey | `command -v systemd-cgtop`: `/usr/bin/systemd-cgtop`; flags not checked |
| S101-18. cgroup v2 `cpu.stat` field `nr_throttled`, `cpu.max` | none | no | host cgroups(7) has no match | `man cgroups` grep for `nr_throttled`, `cpu.max`, `cpu.stat`: none found; leave out or `unverified` |
| S101-19. numastat counters `numa_hit numa_miss numa_foreign interleave_hit local_node other_node`; options `-c -m -n -p -s -v -z` | MAN-HOST numastat(8) + run | yes | host man + run | `numastat` printed rows `numa_hit`, `numa_miss`, `numa_foreign` (and more) for `node0` only |
| S101-20. numactl `--hardware` (`-H`), `--show` (`-s`), `--cpunodebind` (`-N`), `--membind` (`-m`), `--physcpubind` (`-C`), `--localalloc` (`-l`), `--interleave` (`-i`) | MAN-HOST numactl(8) 2.0.19 + run | yes | host man + run | `numactl --hardware` printed `available: 1 nodes (0)`, `node 0 cpus: 0 ... 15`, `node 0 size: 31712 MB`; multi-node output not provable here |
| S101-21. NUMA latency figures (80 ns, 140 ns) and "interconnect" figures | none | no | audit C4 | none; leave out |
| S101-22. `perf c2c record [<options>] -- <command>` and `perf c2c report [<options>]`; `--stdio`; `-d rmt/lcl/tot/peer`; record `-e`, `-l`, `-k`, `-u`; report `-N`, `-c`, `-g`, `--full-symbols`, `--double-cl` | MAN-HOST perf-c2c(1), perf 7.3.5 | yes | host man text | `man perf-c2c` SYNOPSIS and option lines; `perf c2c record --help` printed `Usage: perf c2c record [<options>] [<command>]`; NOT run (sampling) |
| S101-23. Supported hardware: Intel (load latency and precise store), AMD via IBS (not Zen3), Arm64 SPE, PowerPC; C2C means cache to cache; HITM analysis finds contended cache lines | MAN-HOST perf-c2c(1) | yes | host man text | `man perf-c2c` DESCRIPTION lines 14 to 20; whether this CPU or any VM supports it: not run, not checked |
| S101-24. Research `perf c2c record -F 40000 -a -- sleep 5` is valid | MAN-HOST perf-c2c(1) lists no `-F` or `-a` for record | no | `-F` and `-a` belong to `perf record`; c2c "calls standard perf record" but acceptance not run | `man perf-c2c` record options: `-e -l -k -u` only; row `unverified` |
| S101-25. Too high a sampling rate can hurt the machine; `perf_event_paranoid` levels; this host value | MAN-HOST perf_event_open(2) + RUN-HOST | yes | host man + read | `cat /proc/sys/kernel/perf_event_paranoid`: `2`; page lists 2, 1, 0, -1 and `perf_event_max_sample_rate` "too high ... can impact overall machine performance" |
| S101-26. False sharing is not specific to sockets; "remote" and "local" HITM are separate counts | MAN-HOST perf-c2c(1) (`-d rmt`, `lcl`, columns `LclHitm`, `RmtHitm`) | partly | man names both; the statement "not socket-specific" is the audit's, not a man sentence | `man perf-c2c` lines 87 and 175 to 176 |
| S101-27. CPU `iowait` is "not reliable" (task-level wait, hard to compute per CPU on multi-core, may decrease) | MAN-HOST proc_stat(5) | yes | host man text | `man proc_stat` lines 23 to 29 |

### Fetch list (NOT APPROVED)

1. Kernel `Documentation/accounting/psi.rst` (or the kernel.org PSI page) plus `kernel/sched/psi.c` and `fs/proc/` at the 7 tags: settles S101-14 to S101-16 (meaning, cpu `full` line per tag, availability per tag; RHEL 8 switch).
2. `Documentation/admin-guide/iostats.rst` and `block/stat` doc: settles the `/proc/diskstats` field list and `io_ticks` (S101-9) for T105 as well.
3. Brendan Gregg's USE Method page (brendangregg.com/usemethod.html): settles S101-1.
4. procps-ng and sysstat man pages per image (the MAN-CACHE extension, global item 1 in section 8): allows `man` tags for vmstat, iostat, mpstat, pidstat rows per family.
5. `numactl` and `perf` man pages per image: S101-19 to S101-23 per family.

## T103: bpftrace and BCC

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `bpftrace-privileges-list-probes-and-dry-run` | performance / kernel-log | howto | intrusive | 500 to 560 | root requirement and the host error text, `-l` listing (needs root here too), `-v`, `--dry-run` meaning, `--info`, `-p` and `-c`, `--unsafe` warning; no availability per family |
| `ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities` | performance / kernel-log | decode | read-only (one read of `/sys/kernel/security/lockdown`) | 480 to 550 | the `Lockdown: <X>: <Y> is restricted, see man kernel_lockdown.7` line, BPF and kprobes in the restricted list, CAP_BPF and CAP_PERFMON since Linux 5.8, `perf_event_paranoid` levels, `unprivileged_bpf_disabled` value only; Secure Boot link and mode differences `not checked` |
| `bpftrace-one-liners-vfs-read-openat-and-run-queue-wait` | performance / kernel-log | howto | intrusive | 560 to 640 | three research one-liners rewritten in the card (kprobe pair for `vfs_read` latency, `sys_enter_openat` trace, `sched_wakeup` and `sched_switch` run-queue wait), all `unverified` and "not run on a lab host", confirm line, `--dry-run` as the first step, no overhead claim; the pid-filtered openat form |
| `bcc-tools-biolatency-runqlat-and-fs-slower-flags` | performance / kernel-log | reference | intrusive | 520 to 600 | `biolatency [-D] [-F] [interval] [count]`, `runqlat [-T] [-m] [-P] [interval] [count]`, `ext4slower` and `xfsslower [-p PID] [min_ms]` default 10, need root, the `-D` per disk and `-F` per flags correction; host path `/usr/share/bcc/tools/` and not-on-PATH as host-only |
| `ebpf-tracing-overhead-and-measure-before-use` | performance / kernel-log | pitfall | read-only | 450 to 530 | what the bcc 0.37.0 man pages themselves say about overhead (per event, high rates, measure before use, `ext4slower` cost even when it prints nothing), why "zero overhead" is dropped, no percentages, `strace` slows the traced process (host strace(1)) as the only comparison |

Why 5 and not 4: the INDEX row has five topics (handling, one-liners, overhead, availability, lockdown). Availability folds into the handling card and the BCC reference as host-only lines; lockdown is kept apart because it is a log-line decode with a retrieval hook (the `Lockdown:` line) and has its own sources. Postponed (T103): none whole; held back inside cards: per-family availability and package names, Secure Boot and lockdown mode semantics, BTF and `CONFIG_BPF` per release, bpftrace language reference (not in the host man page), kernel-side probe cost.

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S103-1. bpftrace refuses to run as a normal user; error text | RUN-HOST bpftrace 0.27.0, uid 1000 | yes | run of a dry-run | `bpftrace --dry-run -e 'tracepoint:syscalls:sys_enter_openat { printf("%s\n", comm); }'` printed `ERROR: Missing CAP_DAC_READ_SEARCH capability, please run bpftrace as the root user.` Host only |
| S103-2. `-l` (list probes) also needs root here | RUN-HOST | yes | run | `bpftrace -l 'tracepoint:sched:sched_switch'` printed the same ERROR line |
| S103-3. Option set: `-e`, `-l`, `-v`, `-V`, `--info`, `-p`, `-c`, `-o`, `-f`, `-q`, `-k`, `--dry-run`, `--unsafe` | MAN-HOST bpftrace(8) and `bpftrace --help`, 0.27.0 | yes | host help and man | `bpftrace --help` USAGE and OPTIONS list; `man bpftrace` entries at lines 63 (`--dry-run`), 101 (`-l`), 133 (`--unsafe`) |
| S103-4. `--dry-run` terminates right after attaching all probes; useful to test that a script parses, loads and attaches | MAN-HOST bpftrace(8) | yes | host man text | `man bpftrace` `--dry-run` paragraph. NOTE it loads and attaches probes, so it still needs root and still instruments the kernel briefly |
| S103-5. `--unsafe` enables calls such as `system()` that have dangerous side effects | MAN-HOST bpftrace(8) | yes | host man text | `man bpftrace` `--unsafe` paragraph |
| S103-6. The three research one-liners are valid and give the stated output | none | no | cannot run without root (S103-1); the semantic and syntax check needs a lab host (audit 04/01) | `bpftrace --dry-run -e '<one-liner>'` for each of the three: same capability ERROR. Tag `unverified`; card says not run |
| S103-7. bpftrace is "zero overhead" / "LOW risk" | none | no | the host bpftrace(8) page has no overhead text | `grep -c -i overhead` on the rendered `man bpftrace`: 0. Claim dropped |
| S103-8. BCC `runqlat`: only root can use it; traces scheduler functions that can be very frequent; overhead can become significant, measure in a lab to quantify it | MAN-HOST `/usr/share/bcc/man/man8/runqlat.8.gz`, bcc-tools 0.37.0 | yes | host man text | OVERHEAD and DESCRIPTION paragraphs of the page (lines 28 to 36 and 87 to 92 of the rendered text) |
| S103-9. BCC `biolatency`: `-D` prints a histogram per disk device, `-F` per set of I/O flags, `-d DISK`; overhead negligible for most storage rates below 10k IOPS, test and quantify above | MAN-HOST biolatency.8.gz, 0.37.0 | yes | host man text | lines 38, 40, 46 and OVERHEAD lines 87 to 92. This CONFIRMS audit 04/02 S and refutes the research text (`-D` splits read from write) |
| S103-10. `ext4slower` and `xfsslower`: `[-p PID] [min_ms]`, default threshold 10 ms, 0 prints all events (verbose); ext4slower overhead can be significant at very frequent reads and writes even if it prints nothing; xfsslower must be updated if XFS function names change | MAN-HOST ext4slower.8.gz, xfsslower.8.gz | yes | host man text | `ext4slower` line 16 and OVERHEAD lines 84 to 91; `xfsslower` lines 7 to 20 |
| S103-11. BCC tools are installed under `/usr/share/bcc/tools/` here and are not on PATH; `python3-bcc` absent so they cannot run | RUN-HOST | yes (host only) | rpm and command -v | `rpm -ql bcc-tools` lists `/usr/share/bcc/tools/biolatency` (144 man8 pages); `command -v biolatency runqlat ext4slower xfsslower`: nothing; `rpm -q python3-bcc`: not installed. Other families (`-bpfcc` suffix on Debian, audit C5): not checked |
| S103-12. Kernel lockdown restricts BPF and kprobes; the message form is `Lockdown: X: Y is restricted, see man kernel_lockdown.7` with X the process name and Y what was restricted | MAN-HOST kernel_lockdown(7) | yes | host man text | `man kernel_lockdown` lines 10 to 25 |
| S103-13. Lockdown message literal in kernel source | KERN-CACHE | no | `security/lockdown/lockdown.c` not cached | `tools/kgrep "is restricted, see man kernel_lockdown" security/lockdown/lockdown.c`: absent at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 (proves nothing) |
| S103-14. Current lockdown state of a host is in `/sys/kernel/security/lockdown` | RUN-HOST | yes (host only) | read | `cat /sys/kernel/security/lockdown`: `[none] integrity confidentiality`. File and bracket meaning not in the host man page: say "the bracketed word is the active mode on this host; meaning of the modes not checked" |
| S103-15. Secure Boot turns lockdown on; which mode blocks BPF | none | no | the host kernel_lockdown(7) text does not say (only an IMA "secure_boot" line) | `man kernel_lockdown` grep for `secure`: one line about IMA rules. Leave out |
| S103-16. CAP_BPF and CAP_PERFMON exist since Linux 5.8; CAP_SYS_ADMIN covers the same operations; perf access also governed by `perf_event_paranoid` | MAN-HOST capabilities(7), perf_event_open(2) | yes | host man text | `man capabilities` lines 29, 114, 153 to 154; `cat /proc/sys/kernel/perf_event_paranoid`: `2` (host) |
| S103-17. `kernel.unprivileged_bpf_disabled` meaning | none (value only) | partly | host value read; host proc_sys_kernel(5) has no entry | `cat /proc/sys/kernel/unprivileged_bpf_disabled`: `2`; `man proc_sys_kernel` grep: 0 matches. Card may print the value as "one host" and not its meaning |
| S103-18. Availability of bpftrace and BCC per family and release, package names, kernel config | none | no | host rpm only | `rpm -q bpftrace bcc-tools`: bpftrace-0.27.0, bcc-tools-0.37.0 on this host; bcc man says CONFIG_BPF and bcc are required; other families: `n/a: not checked` |
| S103-19. bpftrace `hist()`, `@map[tid]`, `delete()`, `str()`, `args->` semantics | none | no | host man page does not describe them | `grep -c -F "hist("` on rendered `man bpftrace`: 0 |
| S103-20. `strace -p` slows the target; bpftrace pid filter is a cheaper alternative | MAN-HOST strace(1) BUGS for the first half; none for the second | partly | strace half only | `man strace` BUGS: "A traced process runs more slowly than a non-traced one"; bpftrace cost: no source |

### Fetch list (NOT APPROVED)

1. Upstream bpftrace reference guide and man page (language, `hist`, maps, tracepoint arguments) plus bcc `docs/` and the per-tool man pages per image: S103-6, S103-19 and S103-18 per family. Even then the one-liners need a lab run by a human to earn `lab`.
2. Kernel docs on lockdown modes, `kernel.unprivileged_bpf_disabled`, and a distro document on Secure Boot and lockdown: S103-14, S103-15, S103-17.
3. `kernel/bpf/`, `kernel/trace/bpf_trace.c`, `security/lockdown/lockdown.c` at the 7 tags: S103-13 and the restricted-feature list per tag.
4. MAN-CACHE extension for bpftrace, bcc-tools, perf (global item 1).

## T106: stuck processes and D state

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `stuck-process-first-split-by-state-letter-and-syscall` | live-system / kernel-log | howto | read-only (needs confirm only if the card tells to attach; it does not) | 520 to 600 | `ps` state letters D I R S T t Z (host ps(1)), `State:` line of `/proc/<PID>/status`, `/proc/<PID>/syscall` shapes (a syscall line, `-1`, `running`) and its permission gate, threads via `ps -L` and `/proc/<PID>/task`, "sample twice to see whether it is the same task", what each letter suggests as the next card; NO `stack`, `wchan` or `ps ... wchan:32` rows (linked) |
| `strace-attach-to-a-live-process-limits-and-cost` | live-system / process-core | howto | intrusive | 520 to 600 | `strace -p <PID>`, `-f -p` for all threads, `-o <FILE>`, `-tt`, `-T`, `-e trace=<SET>`, `--seccomp-bpf` only as the documented mitigation, Ctrl-C detaches and leaves the process running, refusal text and `ptrace_scope`, confirm line, never as first action on a service; no overhead figure; link to the two existing strace cards |
| `lsof-and-fuser-find-holders-of-a-file-or-mount` | live-system / kernel-log | howto | read-only (intrusive only for any `+D`; the card tells not to use it on a network mount) | 520 to 600 | `lsof -p <PID>`, `lsof <FILE>`, `lsof -b`, `-S`, `-t`, `-N`, `+L1` shape, `fuser -vm <MOUNTPOINT>`, ACCESS letters seen (`c`, `F`, `kernel`), the `lsof` block-on-NFS warning and `-b`; `fuser -k` out; no `+D` on a network mount |
| `d-state-storage-wait-causes-and-first-evidence` | live-system / kernel-log | pitfall | read-only | 520 to 600 | what a D-state task on storage is waiting for (the block layer), the cached `blk_io_schedule` fact (v5.14 to v6.12) explaining "long I/O, no hung-task report", `iostat -x` first read (`aqu-sz`, `await`, `%util` caveat) with a pointer to the T101 card, which existing line cards to read next (`block-io-error-line-fields`, `nvme-timeout-and-reset-lines`, `scsi-command-failure-and-sense-lines`), NFS by link only; multipath and fabric timeouts `not checked` |

NFS: no new NFS card (E5 T054 already ported research 11/01; see section 1). If the human wants one it would restate E5 and is POSTPONED. Why 4: matches INDEX. Postponed (T106): "NFS wait causes" as a separate card; multipath `queue_if_no_path` and iSCSI or FC timeout causes (no local source, only the untrusted `recovered/multipath-path-failure.md`); the research output-reading part of 04/05 (belongs to the existing strace cards).

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S106-1. ps state letters: D uninterruptible sleep (usually I/O), I idle kernel thread, R running or runnable, S interruptible sleep, T stopped by job control signal, t stopped by debugger during tracing, Z defunct (zombie) | MAN-HOST ps(1), procps 4.0.7 | yes | host man text | `man ps` section PROCESS STATE CODES (lines 387 to 395 of the rendered page) |
| S106-2. `/proc/<PID>/stat` state letters, including `D` "waiting in uninterruptible disk sleep" and `t` tracing stop since Linux 2.6.33 | MAN-HOST proc_pid_stat(5) | yes | host man text | `man proc_pid_stat` field (3) list; man-pages dated 2026-02-08 |
| S106-3. `/proc/<PID>/syscall`: since Linux 2.6.27; shows the syscall number, six argument registers, stack pointer and program counter; `-1` if blocked but not in a syscall; the string `running` if not blocked; only with CONFIG_HAVE_ARCH_TRACEHOOK; access needs PTRACE_MODE_ATTACH_FSCREDS | MAN-HOST proc_pid_syscall(5) | yes | host man text | `man proc_pid_syscall`; `grep -c -F "running"`: 1; `grep -c -F "CONFIG_HAVE_ARCH_TRACEHOOK"`: 1; `grep -c -F "PTRACE_MODE_ATTACH_FSCREDS"`: 1. Not read from a live D task (none available) |
| S106-4. Thread listing: `ps -L` (threads with LWP and NLWP), `ps -T` (SPID), `/proc/<PID>/task/<TID>/` holds per-thread copies of the files | MAN-HOST ps(1), proc_pid_task(5) | yes | host man text | `man ps` lines 335 to 343; `man proc_pid_task` line 4 and 11 |
| S106-5. `/proc/<PID>/stack` and `/proc/<PID>/wchan`, `ps ... wchan:32` | MAN-HOST (E5) | yes | already in the deck; link only | existing card `hung-task-knobs-and-live-d-state-evidence`; no new claim |
| S106-6. `strace -p <PID>` attaches to the process with that ID; Ctrl-C detaches and leaves the processes running; several `-p` allowed | MAN-HOST strace(1), strace 7.3 | yes | host man text | `man strace` `-p` entry, lines 121 to 126 |
| S106-7. `strace -f -p <PID>` on a multi-threaded process attaches to all its threads, not just thread `<PID>` | MAN-HOST strace(1) | yes | host man text; confirms audit 04/05 S | `man strace` `-f` entry, lines 163 to 168 |
| S106-8. A traced process runs more slowly than a non-traced one; `--seccomp-bpf` can mitigate the impact; `--kill-on-exit` is not compatible with `-p` | MAN-HOST strace(1) BUGS and options | yes | host man text | `man strace` lines 796, 696 and 194 |
| S106-9. Overhead "50x to 400x"; attach halts every thread of the group | none | no | audit C4 and S; contradicted in part by S106-7 | none; leave out |
| S106-10. Attach by a non-descendant can be refused; text `strace: attach: ptrace(PTRACE_SEIZE, <PID>): Operation not permitted` and hint `strace: sysctl kernel.yama.ptrace_scope = 1 may be restricting this attach` | RUN-HOST strace 7.3 | yes (host only) | run on a harmless own `sleep 20` process | `sleep 20 &` then `timeout 2 strace -p <PID> -o <FILE>` printed the two lines above; `cat /proc/sys/kernel/yama/ptrace_scope`: `1` on this host. Other families' default: not checked |
| S106-11. `ptrace_scope` is the Yama file; Yama limits ptrace operations; needs CONFIG_SECURITY_YAMA | MAN-HOST ptrace(2) | yes | host man text | `man ptrace` section `/proc/sys/kernel/yama/ptrace_scope` (line 864 of the rendered page) |
| S106-12. strace on a task in D state | none | no | no source for the behaviour | none; leave out |
| S106-13. lsof can be blocked by `stat(2)`, `lstat(2)`, `readlink(2)` stalling when the server of an NFS mount is inaccessible; break techniques "not wholly reliable"; `-b` avoids those calls; `-S [t]` sets a timeout, minimum 2 s; `-O` removes the protection | MAN-HOST lsof(8) 4.99.7 | yes | host man text; confirms audit 11/02 | `man lsof` section BLOCKS AND TIMEOUTS (lines 1477 to 1490), `-b` line 79, `-S` line 567 |
| S106-14. `lsof +D <DIR>` descends the whole tree, calls `stat(2)` on each entry and "can take a long time"; use prudently | MAN-HOST lsof(8) | yes | host man text | `man lsof` `+D` entry lines 137 to 146 |
| S106-15. lsof options `-p`, `-c`, `-i`, `-N` (NFS files), `-t` (PIDs only), `-u`, `-n`, `-P`, `+L1` (open files with link count below 1: deleted files), `-R` | MAN-HOST lsof(8) | yes | host man text | `man lsof` lines 83, 329, 461, 488, 629, 412 to 414; `lsof -p $$` ran and printed `lsof: WARNING: can't stat() tracefs file system /sys/kernel/debug/tracing` and a `COMMAND PID USER FD TYPE DEVICE SIZE/OFF NODE NAME` header (non-root, host) |
| S106-16. fuser: `-m <NAME>` / `-c` lists processes using a mounted file system; `-v` ps-like output with ACCESS; `-u`; `-k` sends SIGKILL unless `-SIGNAL`; `-i`; `-M`; `-s` | MAN-HOST fuser(1), psmisc 23.7 + run | yes | host man + run | `man fuser` lines 35 to 78; `fuser -v /tmp/opencode/e10s0` printed `USER PID ACCESS COMMAND` rows with ACCESS `..c..`; `fuser -vm /tmp/opencode` showed rows with ACCESS `kernel mount` and `F....`. Whether `fuser -m` blocks on a dead NFS server: not checked |
| S106-17. Block-layer waits sleep in `blk_io_schedule()`, which uses `io_schedule_timeout(half of the hung-task timeout)` (or plain `io_schedule()` when the timeout is 0) with the comment "Prevent hang_check timer from firing at us during very long I/O" | KERN-CACHE `block/blk-core.c` | yes | per-tag grep and reading of v6.1 lines 1167 to 1177 | `tools/kgrep blk_io_schedule block/blk-core.c`: v4.18 present 0, v5.14 present 2, v5.15 present 2, v6.1 present 2, v6.4 present 2, v6.8 present 2, v6.12 present 2. `tools/kgrep "Prevent hang_check timer from firing at us during very long I/O" block/blk-core.c`: v4.18 present 0, v5.14 to v6.12 present 1 each. `tools/kgrep sysctl_hung_task_timeout_secs block/blk-core.c`: v4.18 present 0, v5.14 to v6.12 present 1 each. v4.18: `grep -n io_schedule` in cached `blk-core.c` line 1552 and `blk-mq.c` line 2995 (plain `io_schedule()`); where the change happened is not provable |
| S106-18. `io_schedule` in `block/blk-mq.c` | KERN-CACHE | partly | present at four tags only | `tools/kgrep io_schedule block/blk-mq.c`: v4.18 present 1, v5.14 present 1, v5.15 present 1, v6.1 present 1, v6.4 present 0, v6.8 present 0, v6.12 present 0 (the tag-split is shown; do not generalize) |
| S106-19. iostat reading of a slow device (`aqu-sz`, `await`, `%util` caveat) | MAN-HOST iostat(1) | yes | as S101-6 to S101-8 | see T101 claims; the card points to `iostat-extended-columns-and-first-report` only after integrate, a writer links existing ids |
| S106-20. `/sys/block/<DEV>/inflight`, `queue/*` attributes, "device queue saturated" | none | no | no local sysfs source (host sysfs(5) has no attribute list) | none; `unverified` or out |
| S106-21. Multipath `queue_if_no_path`, FC and iSCSI timeouts as D-state causes | none (untrusted `dev/research/recovered/multipath-path-failure.md` only) | no | not provable | none; out |
| S106-22. NFS wait causes, killable waits, `kill -9`, `rpcdebug` | existing cards (E5) | no (not new) | link only | existing cards `nfs-hang-d-state-and-killable-waits`, `nfs-client-evidence-nfsstat-ss-and-rpcdebug` |

### Fetch list (NOT APPROVED)

1. Kernel `fs/proc/array.c`, `fs/proc/base.c` (stack, wchan, syscall files and their config gates) and `kernel/sched/core.c` task-state bits at the 7 tags: settles which letters and files exist per tag (S106-2, S106-3 per tag).
2. `lsof`, `psmisc` and `strace` man pages per image (MAN-CACHE extension): S106-6 to S106-16 per family.
3. `kernel/ptrace.c`, `security/yama/yama_lsm.c` and per-family `ptrace_scope` defaults: S106-10, S106-11 per family.
4. Block-layer and multipath documents (kernel `Documentation/block`, `multipath.conf(5)`, iSCSI and FC timeout docs): S106-20, S106-21; the postponed multipath content.

## T102: sysstat archives (sar -f, sadf, saN files, peaks)

Evidence is stronger than the INDEX dependency on T100 suggests: this host has sysstat 12.8.1 with man pages for sar, sadf, sadc, sa1, sa2, sysstat(5), the package FAQ, and the survey generated its own data file (`sar -o /tmp/opencode/e10s0/sa_test -u 1 3`, 130,488 bytes) to run `sar -f` and `sadf` on it. All evidence is for sysstat 12.8.1 on this host.

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `sar-read-a-saved-sysstat-data-file` | system-log / performance | howto | read-only | 520 to 600 | file naming `saDD` and `saYYYYMMDD` (`sadc -D`), default directory per host man, `sar -f <FILE>` (file or directory), `-s`/`-e` window, `-t` versus reader local time, `sadf -H <FILE>` for the creator version and timezone, `Invalid system activity file`, `sadf -c` conversion (FAQ), a file may hold more activities than the one displayed |
| `sar-cpu-run-queue-memory-and-swap-reports` | system-log / performance | reference | read-only | 540 to 600 | `-u`, `-P`, `-q` (`runq-sz plist-sz ldavg-1 ldavg-5 ldavg-15 blocked`), `-r` (`kbmemfree kbavail kbmemused %memused kbbuffers kbcached kbcommit %commit kbactive kbinact kbdirty kbshmem`), `-S`, `-W`, `-w`; one line per option on the question it answers; column wording re-worded; peak reading as labelled usual practice; no thresholds |
| `sar-block-device-paging-and-network-reports` | system-log / performance | reference | read-only | 520 to 600 | `-B` (`pgpgin/s pgpgout/s fault/s majflt/s ...`), `-b`, `-d` (with `-p`, `--dev=`), `-n DEV` and `-n EDEV` (`rxpck/s txpck/s rxkB/s txkB/s ... %ifutil`), `-n SOCK`, `-n TCP`, `-n NFS` keyword names from sar(1); column meanings only where the host page states them; no `%util` limit claim (same caveat as iostat) |
| `sadf-export-formats-and-utc-timestamps` | system-log / performance | howto | read-only | 520 to 600 | `sadf -d`, `-p`, `-j`, `-J`, `-x`, `-h`, `-r`, `-C`, `--` separator before sar options, UTC default versus `-T`, `-t`, `-U`, `-s` and `-e` in UTC since 12.1.5, hour shift shown from the run, "load into a database: the `UTC` text is in the field" (FAQ 2.7) |
| `sysstat-collection-restart-marks-and-retention` | system-log / performance | concept | none (`verified: none`) or read-only | 450 to 530 | who writes the files (`sa1`, `sadc`), `LINUX RESTART` and `sa1 --boot`, `--rotate`, `--sleep`, `HISTORY`, `COMPRESSAFTER`, `ZIP`, `SA_DIR`, `.xz` copies are not readable by sar until expanded; a gap may be a stopped collector or a suspend; per-family scheduler and directory `not checked` |

Why 5 and not 3: two report-reference cards (each a different set of option names), one export card whose point is the timestamp rule, one read card, one collection card. Postponed (T102): none whole; held back inside cards: per-family directory, scheduler and defaults, version differences across rhel8 to sles16 (`-J`, `--human`, `-h` need the host version), reading a file from another host, architecture or timezone, `sar -A`, `-I`, `-F`, `-m` (power and filesystem activities; one line each at most).

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S102-1. `sar -f <FILE>` reads records made with `sar -o` or sadc; default is the current daily file; if `<FILE>` is a directory it is the directory of the standard files; `-f` and `-o` exclude each other | MAN-HOST sar(1) 12.8.1 + RUN-HOST | yes | host man + run | `sar -o /tmp/opencode/e10s0/sa_test -u 1 3` wrote 130,488 bytes and printed an `Average:` line; `sar -f sa_test -q` printed a header `runq-sz plist-sz ldavg-1 ldavg-5 ldavg-15 blocked` and 3 rows |
| S102-2. File names `saDD`, or `saYYYYMMDD` with `sadc -D`; default location `/var/log/sa`; `sar` report files are `sarDD` or `sarYYYYMMDD` made by sa2 | MAN-HOST sadc(8), sa1(8), sa2(8) | yes (host build) | host man text | `man sadc` lines 15 to 16, 34, 83 to 84; `man sa2` lines 11 and 23; `ls -d /var/log/sa`: exists (contents not read). Debian directory and RHEL layout: not checked |
| S102-3. A file made with `sar -o` holds more activities than the one displayed | RUN-HOST | yes (host only) | run | `sar -f sa_test -r`, `-S`, `-W`, `-B`, `-b`, `-d`, `-n DEV`, `-w`, `-q`, `-u` each printed a header and rows from the file made with `-u` only; `sadf -H sa_test` printed `Number of activities in file: 40` |
| S102-4. `sar` shows timestamps in the reader's local time unless `-t` (creator's local time) | MAN-HOST sar(1) + RUN-HOST | yes | run with a changed zone | `TZ=Asia/Tokyo sar -f sa_test -u` printed first row `09:10:45 PM`; `TZ=Asia/Tokyo sar -t -f sa_test -u` printed `01:10:45 PM` (creator zone CET). Host and sysstat 12.8.1 only |
| S102-5. `sadf` prints UTC by default; `-T` reader's local time; `-t` creator's local time; `-U` epoch seconds | MAN-HOST sadf(1) + RUN-HOST | yes | run | `sadf -d sa_test -- -u` printed `2026-12-02 12:10:46 UTC`; `sadf -T -d sa_test -- -u` printed `2026-12-02 13:10:46 CET` (one hour apart); `man sadf` lines 142 to 146 |
| S102-6. In `sadf`, `-s` and `-e` are given in the same zone as the printed timestamps (UTC by default) since sysstat 12.1.5; older versions took local time; records must lie entirely inside the range | MAN-HOST package FAQ 2.8 + RUN-HOST | yes (12.8.1) | doc + run | `/usr/share/doc/packages/sysstat/FAQ.md` item 2.8; `sadf -d -s 13:10:47 -e 13:10:48 sa_test -- -u` printed 0 lines; with `-s 12:10:47 -e 12:10:48` printed 2 lines (the local-time window found nothing). Versions per family: not checked |
| S102-7. `sadf` output formats: `-d` semicolon database, `-p` tab for awk, `-j` JSON, `-J` NDJSON, `-x` XML, `-g` SVG, `-r` raw counters, `-h` with `-d` one line per record, `-H` header only, `-C` comments, `-c` convert old file, `-l` PCP archive | MAN-HOST sadf(1) + run | yes | host man + run | `sadf -d`, `-p`, `-j`, `-x`, `-h -d` all printed output from `sa_test` (JSON starts `{"sysstat": {` with `nodename`, `file-date`, `timezone`); option lines in `man sadf` |
| S102-8. `--` separates sadf options from sar options: `sadf -d <FILE> -- -u` | MAN-HOST sadf(1) synopsis + run | yes | host man + run | the runs in S102-5 |
| S102-9. A non-sa file and a compressed `.xz` copy both give `Invalid system activity file: <name>`; expanding with `xzcat` makes it readable | RUN-HOST | yes (host only) | run | `xz -f sa_cmp` then `sar -f sa_cmp.xz -u`: `Invalid system activity file: sa_cmp.xz`; `xzcat sa_cmp.xz > sa_back` then `sar -f sa_back -u`: normal report; `sar -f man_sar.txt -u` and `sadf -H man_sar.txt`: `Invalid system activity file: man_sar.txt` |
| S102-10. `sadf -H <FILE>` shows the creating sysstat version, host, file date, UTC file time, timezone, and activity count | RUN-HOST + MAN-HOST sadf(1) | yes | run | `sadf -H sa_test` printed `File created by sar/sadc from sysstat version 12.8.1`, `Genuine sa datafile: yes (0)`, `File time: 12:10:45 UTC`, `Timezone: CET`, `Number of activities in file: 40` |
| S102-11. A file of an older sysstat version can be converted with `sadf -c old > new` (from sysstat 11.1.1 for files of 9.1.6 and later); the FAQ says an old standard file can be removed | MAN-HOST sadf(1) and FAQ 2.1 | partly | doc only; no old file to run | `man sadf` `-c` entry (line 32); FAQ 2.1. Not run |
| S102-12. `sar -u` fields `%user %nice %system %iowait %steal %idle` (and `%usr %sys` in mpstat); `-q` fields `runq-sz` (tasks running or waiting for run time), `plist-sz`, `ldavg-1/5/15`, `blocked` (tasks blocked waiting for I/O) | MAN-HOST sar(1) + run | yes | host man + run | `sar -f sa_test -u` and `-q` headers (S102-1); `man sar` lines 888 to 905 for `runq-sz`, `plist-sz`, `blocked` |
| S102-13. `-r` fields `kbmemfree kbavail kbmemused %memused kbbuffers kbcached kbcommit %commit kbactive kbinact kbdirty kbshmem`; `-S` `kbswpfree kbswpused %swpused kbswpcad %swpcad`; `-W` `pswpin/s pswpout/s`; `-w` `proc/s cswch/s` | RUN-HOST + MAN-HOST sar(1) | partly | host version only; fields differ by sysstat version (not checked) | headers from the S102-3 runs |
| S102-14. `-B` `pgpgin/s pgpgout/s fault/s majflt/s pgfree/s pgscank/s pgscand/s pgsteal/s pgprom/s pgdem/s`; `-b` `tps rtps wtps dtps bread/s bwrtn/s bdscd/s`; `-d` `tps rkB/s wkB/s dkB/s areq-sz aqu-sz await %util` and `-p` pretty names; `-n DEV` `rxpck/s txpck/s rxkB/s txkB/s rxcmp/s txcmp/s rxmcst/s %ifutil` | RUN-HOST + MAN-HOST sar(1) | partly | host version only | headers from the S102-3 runs; `sar -f sa_test -d -p` printed device name `nvme0n1`; `-n` keyword list from `man sar` line 291 (DEV, EDEV, FC, ICMP, ..., NFS, NFSD, SOCK, SOCK6, SOFT, TCP, ETCP, UDP, UDP6) |
| S102-15. sar prints interval values and an `Average:` row; it does not print per-column maxima | RUN-HOST | yes | run | `sar -o ... -u 1 3` ended with `Average:        all ...`; no maximum row. The "peak" recipe (sort or awk over `sadf -d` output) is judgement: `unverified`, labelled usual practice |
| S102-16. `LINUX RESTART` mark is inserted when counters restart from 0 (`sa1 --boot` inserts a dummy record); `sa1 --rotate` writes a record to the previous day's file; `--sleep` marks suspend or hibernation | MAN-HOST sa1(8), sadc(8), package FAQ (restart message) | yes (doc) | host man and FAQ text, not run | `man sa1` OPTIONS (lines 20 to 31); `man sadc` line 20; FAQ item on restart messages |
| S102-17. `sysstat(5)` variables `HISTORY` (days kept; sa2 removes older), `COMPRESSAFTER`, `ZIP`, `SA_DIR` (default `/var/log/sa`), `DELAY_RANGE`, `REPORTS`, `REPEAT_HEADER`; the file is read by sa1 and sa2; default values of HISTORY and COMPRESSAFTER | MAN-HOST sysstat(5) | partly | names and meaning yes; default numbers not read | `man sysstat` lines 7 to 76; `ls /etc/sysstat`: `sysstat sysstat.ioconf` (host). Config file location per family (`/etc/default/sysstat` or `/etc/sysconfig/sysstat`): not checked |
| S102-18. How collection is scheduled (systemd timers or cron) and enabled by default | RUN-HOST (host units only) | partly | host only | `ls /usr/lib/systemd/system` shows `sysstat-collect.service`, `sysstat-collect.timer`, `sysstat-rotate.*`, `sysstat-summary.*`, `sysstat.service`; the service runs `/usr/lib64/sa/sa1 1 1`; FAQ says since 12.8.0 install steps are done by `make install`. Other families: `n/a: not checked` |
| S102-19. Whether a supportconfig or sosreport contains sa files | none | no | not provable | none; leave out |
| S102-20. A gap in the data means the collector was not running (cause) | none | no | judgement | none; say "a gap proves only missing records" and link `log-gaps-from-rate-limits-and-ring-wrap` |
| S102-21. sar reads a file from another host, architecture or timezone | none | no | not run | none; `not checked` (the FAQ item 2.2 names "Cannot append data" for foreign files only) |

### Fetch list (NOT APPROVED)

1. `sysstat` man pages and package docs for each image (rhel8, rhel9, rhel10, sles15, sles16, debian12, debian13, ubuntu): settles S102-2, S102-13, S102-14, S102-17, S102-18 per family and version (the MAN-CACHE extension, global item 1).
2. Distro packaging notes: where each family stores the daily files and how it schedules sa1 (S102-2, S102-18).
3. Upstream sysstat `CHANGES` for the versions shipped per release (when `-J`, `--human`, new `-d` columns appeared): S102-6 and S102-13 version boundaries. (The host `CHANGES` file is for 12.8.1 only.)

## T104: benchmarking (fio, iperf3, sysbench, stress-ng)

Host state: iperf3 3.22, sysbench 1.0.20 and stress-ng 0.22.01 are installed (man pages for iperf3 and stress-ng; `--help` only for sysbench); fio is NOT installed and has no man page or document here. Only two short bounded runs were made (1 s each): `sysbench cpu --threads=1 --time=1 run` and `stress-ng --cpu 1 --timeout 1s --metrics-brief`. iperf3 was not run (network rule).

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `benchmark-method-baseline-repeat-and-tool-limits` | performance / kernel-log | concept | none (`verified: none`) | 450 to 530 | usual practice (baseline before change, repeat, one variable, record versions and kernel, warm-up via iperf3 `-O`), labelled as practice with no numbers; what each tool is for (iperf3 network, sysbench cpu memory fileio, stress-ng load, fio storage by name only); stress-ng says it is not a precise benchmark and bogo-ops are not throughput; a benchmark changes the system under test; link to the T101 tool cards after integrate |
| `iperf3-server-and-client-throughput-run` | performance / kernel-log | howto | intrusive | 500 to 580 | `iperf3 -s` (port 5201 default, `-p`, `-1`, `-D`) and `iperf3 -c <SERVER>` with `-t`, `-P`, `-R`, `-u`, `-b`, `-O`, `-i`, `-J`; sender versus receiver lines; confirm lines for the listener and for network load against another host; `-F` reads or writes a file: out; loopback claim `not checked` |
| `stress-ng-load-generation-and-safety-limits` | performance / kernel-log | howto | disruptive | 520 to 600 | `stress-ng --cpu <N> --timeout <T>`, `--vm <N> --vm-bytes <SIZE>`, `--hdd <N>` and `--temp-path <DIR>`, `--metrics-brief`, `--oom-avoid`, `--verify`, `--taskset`, `-t`; thrashing "may be difficult to stop", root makes stressors unkillable under low memory, runs hot on poor hardware; bogo-ops not a benchmark; confirm lines; a bounded 1-second example is the only run shown |
| `sysbench-cpu-memory-and-fileio-runs` | performance / kernel-log | howto | intrusive | 520 to 600 | `sysbench <TEST> [--threads=N] [--time=N] run` for `cpu`, `memory`, `fileio`; defaults from `--help` (`--threads=1`, `--time=10`, `--cpu-max-prime=10000`, memory total 100G, fileio total 2G, 128 files, modes `seqwr seqrewr seqrd rndrd rndwr rndrw`); `prepare` and `cleanup` for fileio behind a confirm line (writes files in the current directory); output fields `events per second`, `total time`; no mysql or pgsql tests |

POSTPONED (T104): `fio-job-options-and-write-test-safety`, id reserved, topic as the others, type howto, risk disruptive. Reason: no fio binary, no man page and no document on this host, so every flag, job option, output field and the central safety statement (a fio write job aimed at a block device or at a file with data overwrites it) is unsourced; writing it from memory is the defect class "command or flag meaning from memory". It needs the T100 fio fact sheet, or an approved fetch of the fio documentation.

Why 4 written (matches INDEX). Held back inside cards: iperf3 over loopback, parallel stream tuning advice, MTU or window tuning, any "expected result" numbers, sysbench oltp (needs a database), stress-ng stressor catalog (the man page lists hundreds; paraphrase at most three).

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S104-1. stress-ng is not intended as a precise benchmark ("do NOT use it in this manner"); bogo-ops are not a reliable throughput metric and not designed for benchmarking | MAN-HOST stress-ng(1) 0.22.01 | yes | host man text | `man stress-ng` lines 16 to 17 and the `--metrics` entry (lines 342 to 343 of the rendered page) |
| S104-2. stress-ng can make a system hot on poorly designed hardware and cause thrashing that may be difficult to stop; as root it adjusts out-of-memory settings so stressors are unkillable under low memory; `--no-oom-adjust`, `--oom-avoid`, `--oom-avoid-bytes` exist | MAN-HOST stress-ng(1) | yes | host man text | `man stress-ng` lines 14 and 19; `grep -c -F -- "--oom-avoid"`: 3 |
| S104-3. Flags `--cpu N`, `--vm N`, `--vm-bytes`, `--hdd N`, `--hdd-bytes`, `--timeout`, `-t`, `--metrics`, `--metrics-brief`, `--temp-path`, `--verify`, `--taskset`, `--seed`, `--sequential`, `--class` | MAN-HOST stress-ng(1) + run | yes | host man + run | `grep -c -F` counts in the rendered page: `--timeout` 8, `--metrics` 7, `--metrics-brief` 3, `--cpu N` 1, `--vm N` 1, `--vm-bytes` 3, `--hdd N` 1, `--temp-path` 2, `--verify` 5, `--taskset` 8; `stress-ng --cpu 1 --timeout 1s --metrics-brief` printed a metrics row and `successful run completed in 1.00 sec`, `passed: 1: cpu (1)`, `failed: 0` |
| S104-4. `--temp-path` default is the current working directory (temporary files of disk stressors); the stress processes need read and write access | MAN-HOST stress-ng(1) | yes | host man text | `man stress-ng` `--temp-path` entry (line 569 to 571) |
| S104-5. Which stressors a human should pick for a given question | none | no | judgement, hundreds of stressors | none; card names at most `--cpu`, `--vm`, `--hdd` |
| S104-6. iperf3 server listens on TCP port 5201 by default; `-p` changes it on both ends; the client is the sender by default and `-R` reverses roles; `-t`, `-P`, `-u`, `-b`, `-J`, `-O` (omit first n seconds), `-i` (default 1 s), `-1`/`--one-off`, `-D` daemon, `-F` file, `-B` bind | MAN-HOST iperf3(1), iperf 3.22 | yes | host man text (`grep -c -F` of each flag: 1) | `man iperf3` lines 22, 35, 53, 66, 72; all flag greps returned 1 |
| S104-7. Output has per-interval lines and, at the end, sender and receiver summary lines as seen by each endpoint | MAN-HOST iperf3(1) | yes | host man text, not run | `man iperf3` lines 47 to 52 |
| S104-8. iperf3 over loopback or between VMs measures the network or the host stack | none | no | no local source; not run (network rule) | none; `not checked` |
| S104-9. iperf3 version differences between releases | none | no | the host is 3.22; other families not checked | `iperf3 --version`: `iperf 3.22 (cJSON 1.7.15)` (host) |
| S104-10. sysbench defaults: `--threads=1`, `--time=10`, `--events=0`; cpu `--cpu-max-prime=10000`; memory `--memory-block-size=1K`, `--memory-total-size=100G`, `--memory-oper=write`, `--memory-access-mode=seq`; fileio `--file-num=128`, `--file-block-size=16384`, `--file-total-size=2G`, `--file-test-mode` (seqwr, seqrewr, seqrd, rndrd, rndwr, rndrw), `--file-fsync-freq=100`, `--file-fsync-end=on` | RUN-HOST `sysbench --help`, `sysbench cpu help`, `sysbench memory help`, `sysbench fileio help` (1.0.20) | yes (1.0.20) | host help | the help output lines quoted above; other versions: not checked |
| S104-11. Test commands are `prepare run cleanup help`; `fileio prepare` creates the files and `cleanup` removes them | RUN-HOST `sysbench --help` | partly | the command list is printed; that `prepare` writes the files is inferred from the defaults, not stated in the help | `sysbench --help` line `Commands implemented by most tests: prepare run cleanup help`; `prepare` NOT run here |
| S104-12. sysbench cpu run prints `events per second` and `total time` | RUN-HOST | yes (host, 1.0.20) | run | `sysbench cpu --threads=1 --time=1 run` printed `CPU speed:`, `events per second:  1466.02`, `total time:  1.0002s` (value time-dependent) |
| S104-13. No sysbench man page exists on this host | RUN-HOST | yes | `man -w sysbench`: `No manual entry for sysbench` | consequence: sysbench rows cannot be `man` even on this host |
| S104-14. Any fio claim (syntax, job options, `--filename=<DEVICE>` writes destroy data, output fields, `--readonly`) | none | no | `command -v fio`: nothing; `man -w fio`: `No manual entry for fio` | none; card POSTPONED |
| S104-15. Method statements (baseline, repeat, one variable, warm-up, caches, CPU frequency and thermal effects, record versions) | none | no | usual practice, no local text, except the documented `iperf3 -O` and the stress-ng "runs hot" sentence | write as "usual practice", no numbers; each is not a fact |
| S104-16. The probe card with `stress-ng --cpu 1 --timeout 10s` is confirmable by `tools/check-man` | MAN-CACHE | no | `tools/check-man --offline` on the probe card (12 rows): `not-checkable: no cached result for stress-ng` in all three images | all benchmark rows `unverified` |

### Fetch list (NOT APPROVED)

1. fio documentation (the `fio(1)` man page and the HOWTO): settles every S104-14 claim and the fio safety text, and unblocks the postponed card.
2. `iperf3`, `sysbench` (docs, since there is no man page) and `stress-ng` man pages per image: S104-3, S104-6, S104-10 per family (MAN-CACHE extension).
3. A benchmarking method source with attribution (for example the USE Method and Gregg's active benchmarking notes) if the human wants the method card to carry more than labelled practice: S104-15.

## T105: procfs and sysfs inspection

The host carries about 60 `proc_*(5)` pages from man-pages ("unreleased", page dates 2026-02-08 to 2026-09-09), proc(5) and a short sysfs(5). That is real local evidence for field lists, "since Linux x.y" tags and permission gates of the procfs files; it is host evidence of one man-pages build, not of any family kernel. The survey also ran `/proc/self` reads.

### Card split

| Card id | Topic | Type | Risk | Tokens | Scope |
| - | - | - | - | - | - |
| `proc-pid-stat-and-status-fields-and-state` | live-system / kernel-log | reference | read-only | 520 to 600 | `/proc/<PID>/stat` field numbers used most (`(1) pid`, `(2) comm`, `(3) state`, `(22) starttime` in clock ticks), the state letters, `/proc/<PID>/status` keys (`State`, `Tgid`, `Pid`, `Threads`, `VmRSS`, `voluntary_ctxt_switches`, `nonvoluntary_ctxt_switches`), which file to read for which question, per-thread copies under `/proc/<PID>/task/<TID>/`; no `stack` or `wchan` |
| `proc-pid-fd-limits-io-and-maps-files` | live-system / kernel-log | reference | read-only | 540 to 620 | `/proc/<PID>/fd` (symbolic links, access mode), `limits` (columns as printed), `io` (`rchar wchar syscr syscw read_bytes write_bytes cancelled_write_bytes`, access mode, counters not atomic caveat), `maps` and `smaps` (`Rss`, `Pss`, `Swap` named), `statm` in pages; link `core-dump-gates-rlimit-and-core-pattern` for the core limit |
| `proc-system-files-loadavg-stat-meminfo-and-vmstat` | live-system / kernel-log | reference | read-only | 520 to 600 | `/proc/loadavg` fields (R and D count, `runnable/total`, last PID), `/proc/stat` `cpu` line in USER_HZ and `iowait` unreliability, counters since boot so two readings, `/proc/meminfo` `MemAvailable` (since Linux 3.14: an estimate), `/proc/vmstat` counter names as listed in the page; NO slab or vmallocinfo rows (existing card); `/proc/diskstats` named only with "field list not checked; use `iostat -x`" |
| `proc-parsing-pitfalls-comm-counters-and-permissions` | live-system / kernel-log | pitfall | read-only | 500 to 580 | `comm` can contain spaces and `)` so split `stat` from the LAST `)` (RUN-HOST proof), truncated names, cumulative counters (two samples), units (ticks, pages, KiB), `hidepid` and `gid=` mount options, ptrace-mode gates (`io`, `fd`, `syscall`), "file absent" means a kernel config or version difference (per-family `not checked`), counters not atomic, a process may exit mid-read (labelled usual caution) |

POSTPONED (T105): `sysfs-block-cpu-and-node-attributes-reading`, id reserved. Reason: the host sysfs(5) is a 69-line overview with no attribute lists; meanings of `/sys/block/<DEV>/stat` and `queue/*`, `/sys/devices/system/node/`, `/sys/devices/system/cpu/` have no local source (kernel ABI documents not local; `proc_diskstats(5)` points to a kernel document that is not here). A card from memory would be the defect class "path or field meaning from memory". It needs the T100 sysfs sheet, or an approved fetch of kernel ABI documents (list below).

Why 4 written (matches INDEX). Held back inside cards: `/proc/diskstats` field list, `/proc/<PID>/sched`, `schedstat`, `numa_maps`, `mountinfo`, `ns/`, `/proc/interrupts`, `/proc/softirqs` (no man page for the last), `/proc/zoneinfo`, `/proc/buddyinfo` (pages exist; add at most one line each; not planned).

### Claims

| Claim | Source | Provable locally? | How | Exact command and result per tag |
| - | - | - | - | - |
| S105-1. `/proc/<PID>/stat` field `(2) comm` is the executable file name in parentheses, truncated at TASK_COMM_LEN 16 including the NUL; `(3) state` letters R, S, D, Z, T, t, X (and old ones); `(22) starttime` is in clock ticks | MAN-HOST proc_pid_stat(5) | yes | host man text | `man proc_pid_stat`: `grep -c -F "(2) comm"`: 1; `"(3) state"`: 1; `"(22) starttime"`: 1; `"clock ticks"`: 8 |
| S105-2. `comm` can hold spaces and `)`; a naive split on spaces breaks; split after the last `)` | RUN-HOST | yes (host) | run on the shell's own process | `bash -c 'echo "x y) z" > /proc/$$/comm; cut -c1-48 /proc/$$/stat'` printed `177239 (x y) z)` as the start of the stat line (the page says nothing about this; `grep -i "space"` on proc_pid_stat: no match) |
| S105-3. `/proc/<PID>/status` keys `Name`, `Umask` (since 4.7), `State`, `Tgid`, `Ngid` (since 3.13), `Pid`, `Threads`, `VmRSS`, `voluntary_ctxt_switches`, `nonvoluntary_ctxt_switches`; `State:` shows letter and word | MAN-HOST proc_pid_status(5) + run | yes | host man + run | `grep -c -F` counts: `State:` 1, `Tgid` 2, `Threads` 2, `VmRSS` 2, `voluntary_ctxt_switches` 4; `cat /proc/self/status` printed `State:	R (running)` |
| S105-4. `/proc/<PID>/task/<TID>/` holds the same files per thread; `/proc/thread-self/` | MAN-HOST proc_pid_task(5) | yes | host man text | `man proc_pid_task` lines 4 and 11 |
| S105-5. `/proc/<PID>/io` (since 2.6.20) keys `rchar wchar syscr syscw read_bytes write_bytes cancelled_write_bytes`; access needs PTRACE_MODE_READ_FSCREDS; counters not atomic (tearing on 64-bit-incapable systems) | MAN-HOST proc_pid_io(5) | yes | host man text | `man proc_pid_io` lines 8 to 46 and CAVEATS lines 48 to 49. Kernel config gate (CONFIG_TASK_IO_ACCOUNTING): not named in the page, `grep -c -F "CONFIG_TASK_IO_ACCOUNTING"`: 0, `not checked` |
| S105-6. `/proc/<PID>/fd` entries are symbolic links; access governed by a ptrace access mode check | MAN-HOST proc_pid_fd(5) | yes | host man text | `grep -c -F "symbolic link"`: 6; `"ptrace access mode"`: 1. The " (deleted)" suffix on a link target: `grep -c -F "(deleted)"` on the page: 0, not documented there: `unverified` |
| S105-7. `/proc/<PID>/limits` prints a table `Limit Soft Limit Hard Limit Units` with rows such as `Max cpu time`, `Max file size` | RUN-HOST | yes (host) | run | `head -3 /proc/self/limits` printed `Limit                     Soft Limit           Hard Limit           Units` then `Max cpu time ...` and `Max file size ...`; `man proc_pid_limits` has no `Max` rows (grep 0): the page is a short pointer |
| S105-8. `/proc/<PID>/maps` and `smaps` exist; `smaps` has `Rss`, `Pss`, `Swap`; `statm` is in pages | MAN-HOST proc_pid_maps(5), proc_pid_smaps(5), proc_pid_statm(5) | yes | host man text | `grep -c -F` counts: smaps `Pss` 2, `Rss` 2, `Swap` 2; statm `pages` 4; maps `pathname` 6 |
| S105-9. `/proc/loadavg`: three load averages counting R and D tasks, then `<runnable>/<existing>` kernel scheduling entities, then the last created PID | MAN-HOST proc_loadavg(5) | yes | host man text | `man proc_loadavg` DESCRIPTION |
| S105-10. `/proc/stat` `cpu` and `cpuN` lines are in USER_HZ units (1/100 s on most architectures; use `sysconf(_SC_CLK_TCK)`); `iowait` (field 5) is "not reliable" for three stated reasons; counters count since boot (`intr`, `processes`) | MAN-HOST proc_stat(5) | yes | host man text | `man proc_stat` lines 12 to 29 (`USER_HZ` 2 matches, `since boot` 2 matches) |
| S105-11. `/proc/meminfo` `MemAvailable` (since Linux 3.14) is an estimate of memory for new applications without swapping | MAN-HOST proc_meminfo(5) | yes | host man text | `man proc_meminfo` line 19 to 20; `grep -c -F "MemAvailable"`: 1 |
| S105-12. `/proc/vmstat` counters such as `nr_dirty`, `pgmajfault` | MAN-HOST proc_vmstat(5) | yes | host man text | `grep -c -F "pgmajfault"`: 1; `"nr_dirty"`: 3. Version availability of each counter: not checked |
| S105-13. `/proc/diskstats` field list | MAN-HOST proc_diskstats(5) defers to a kernel document | no | the page only points to `Documentation/admin-guide/iostats.rst` | `man proc_diskstats` lines 8 to 9; `grep -c -F "Field 10"`: 0; `"io_ticks"`: 0. Kernel source: `tools/kgrep io_ticks block/blk-core.c` present at 7/7 tags proves the counter exists, not the file layout |
| S105-14. `hidepid=n` (since Linux 3.3) values 0, 1, 2; `gid=` exempts a group; `subset=pid` since 5.8 are mount options of proc | MAN-HOST proc(5) | yes | host man text | `man proc` lines 17 to 37; `grep -c -F hidepid`: 3; `grep " proc " /proc/mounts`: `proc /proc proc rw,nosuid,nodev,noexec,relatime 0 0` (host default, no `hidepid`); other families: `not checked` |
| S105-15. `/proc/<PID>/syscall` permission and config gate | MAN-HOST proc_pid_syscall(5) | yes | see S106-3 | existing evidence; used by T106; T105 may name it in one line |
| S105-16. Reading a `/proc/<PID>/` file of an exiting process can fail or give a partial result | none | no | judgement | none; if written, label "usual caution, not checked" |
| S105-17. Which `/proc` files exist or carry which keys per kernel version or distro build | man "since Linux x.y" tags only | partly | the page tags are the only version evidence; they say nothing about backports on RHEL 8 (4.18) or others | copy the tags as written; per-family presence `n/a: not checked` |
| S105-18. `/sys/block/<DEV>/stat`, `queue/*`, `/sys/devices/system/node/*`, `/sys/devices/system/cpu/*` attribute meanings | none (sysfs(5) is an overview) | no | `man sysfs` 69 lines, 15 mentions of `/sys` in general terms | none; card POSTPONED |
| S105-19. `ps`, `lsof` or `pidstat` read the same files and agree with them | none | no | not tested | out |

### Fetch list (NOT APPROVED)

1. Kernel `Documentation/admin-guide/iostats.rst`, `Documentation/ABI/stable/sysfs-block`, `Documentation/ABI/testing/sysfs-devices-system-cpu` and the `numa` ABI files, plus `Documentation/filesystems/proc.rst`: settles S105-13, S105-18, and the per-version file and key list (S105-17); unblocks the postponed sysfs card.
2. `fs/proc/array.c`, `fs/proc/base.c`, `fs/proc/stat.c`, `fs/proc/meminfo.c` at the 7 tags: per-tag keys of `stat`, `status`, `io`, `limits` (S105-1, S105-3, S105-5, S105-7, S105-17); kernel config gates (CONFIG_TASK_IO_ACCOUNTING).
3. `procps` and `man-pages` per image (MAN-CACHE extension): the host page set is one build (S105 all).

## 4. T100 need (T102, T104, T105)

T100 is the human's task (notebooks and fact sheets for sysstat and sar, procfs and sysfs, benchmarking tools). The question per card: can it be written well without the sheets, should it wait, or is T100 essential. "Written well" means: every claim proven by a local man page, package doc or run (host only), every other statement `unverified`, `n/a: not checked` or left out, and no `man` tag.

| Card | Verdict | Reason |
| - | - | - |
| `sar-read-a-saved-sysstat-data-file` | WITHOUT T100 | claims S102-1 to S102-6, S102-9 to S102-11 proven on the host by man, FAQ and runs; per-family directory `not checked` |
| `sar-cpu-run-queue-memory-and-swap-reports` | WITHOUT T100 | option and column names from sar(1) and a real header per option (S102-12, S102-13); version column differences `not checked` |
| `sar-block-device-paging-and-network-reports` | WITHOUT T100 | same (S102-14); network keyword list from the page |
| `sadf-export-formats-and-utc-timestamps` | WITHOUT T100 | strongest card: every point proven by a run on the generated file (S102-5 to S102-8) |
| `sysstat-collection-restart-marks-and-retention` | WITHOUT T100, thinner | man and FAQ text only (S102-16 to S102-18); per-family scheduler and paths are the exact content a T100 sheet would add; acceptable as `not checked` lines. Lowest priority of the five; may follow the other four |
| `benchmark-method-baseline-repeat-and-tool-limits` | WITHOUT T100 | concept card; sourced parts are the stress-ng and iperf3 man statements; method lines labelled as practice. A T100 sheet could add a sourced method, not required |
| `iperf3-server-and-client-throughput-run` | WITHOUT T100 | host iperf3(1) 3.22 gives flags and port; not run; per-family version `not checked` |
| `stress-ng-load-generation-and-safety-limits` | WITHOUT T100 | host stress-ng(1) gives the safety statements and flags; one bounded run done |
| `sysbench-cpu-memory-and-fileio-runs` | WITHOUT T100 | host `--help` gives defaults; no man page exists; tag stays `unverified` anyway |
| `fio-job-options-and-write-test-safety` (postponed) | T100 ESSENTIAL (or an approved fio fetch) | no binary, no man page, no document here; the data-destruction warning must be sourced |
| `proc-pid-stat-and-status-fields-and-state` | WITHOUT T100 | field lists and tags from the host man pages, one `/proc/self` run |
| `proc-pid-fd-limits-io-and-maps-files` | WITHOUT T100 | same; `limits` rows shown from a run, kernel config gates `not checked` |
| `proc-system-files-loadavg-stat-meminfo-and-vmstat` | WITHOUT T100 | same; `/proc/diskstats` fields deliberately left to `iostat -x` |
| `proc-parsing-pitfalls-comm-counters-and-permissions` | WITHOUT T100 | the main trap is proven by a run (S105-2); permissions and `hidepid` from proc(5) |
| `sysfs-block-cpu-and-node-attributes-reading` (postponed) | T100 ESSENTIAL (or an approved ABI-doc fetch) | the host has no sysfs attribute documentation |

Counts: 13 of the 15 designed cards in T102, T104, T105 can be written without T100; 2 are postponed (fio, sysfs) and need T100 or an approved fetch. No card needs T100 to be started.

Overall recommendation: T100 can be postponed for the whole of E10 wave a and wave b; the host man pages, the package FAQ and runs on a generated file replace the three sheets for 13 of 15 cards. If the human wants the two postponed cards, a reduced T100 of two small sheets (fio; sysfs attributes) is enough; for T102 the sheet that would add the most is the per-family directory and scheduler table, which the cards can leave as `not checked`. The INDEX `needs: T100` of T102, T104, T105 should then be dropped for the cards listed (decision D3).

## 5. Two-pass trial candidates (T193, decision 14)

Classes: `command-heavy` = claims are runs of commands an M runner can execute and log (host tools, no root, bounded); `source-reading` = claims are greps in the kernel cache or readings of man pages and docs. The fixture kit (`tools/fixtures`) adds nothing for E10 (its programs print and exit, fault, or are cores); the runner's "fixture" is the host's own tools plus a scratch sa file made with `sar -o` under `/tmp/opencode/`. Values are time-dependent; the runner compares structure (headers, field names, error text, presence of a line), not numbers.

| Card | Class | What the runner executes or reads |
| - | - | - |
| `use-method-run-queue-and-saturation` | source-reading | proc_loadavg(5), vmstat(8) text; no run |
| `vmstat-columns-and-first-sample` | command-heavy | `vmstat 1 2`, `vmstat -y 1 1`: header and row count |
| `iostat-extended-columns-and-first-report` | command-heavy | `iostat -x 1 2`, `-y`, `-z`: header names |
| `mpstat-and-pidstat-per-cpu-and-per-task` | command-heavy | `mpstat -P ALL 1 1`, `pidstat -u -p <PID> 1 1`, `-w`, `-d` headers |
| `psi-some-and-full-pressure-files` | command-heavy | `cat /proc/pressure/*`: line shapes only; meanings unprovable (weak trial card) |
| `numa-layout-numastat-and-numactl-views` | command-heavy | `numactl --hardware`, `numastat`, `-m`: one-node host only |
| `perf-c2c-record-and-report-shared-cache-lines` | source-reading | perf-c2c(1); no run (sampling) |
| `bpftrace-privileges-list-probes-and-dry-run` | source-reading | man and help, plus the non-root error line (one run) |
| `ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities` | source-reading | kernel_lockdown(7), capabilities(7); one read of `/sys/kernel/security/lockdown` |
| `bpftrace-one-liners-vfs-read-openat-and-run-queue-wait` | source-reading | nothing runnable without root; the trial would show an `unverified` card correctly kept unverified |
| `bcc-tools-biolatency-runqlat-and-fs-slower-flags` | source-reading | bcc man pages |
| `ebpf-tracing-overhead-and-measure-before-use` | source-reading | bcc and strace man pages |
| `stuck-process-first-split-by-state-letter-and-syscall` | source-reading | ps(1), proc_pid_syscall(5); `ps` and `status` runs on a live shell are possible but no D task exists |
| `strace-attach-to-a-live-process-limits-and-cost` | command-heavy | the refusal run (`strace -p` on a non-descendant) is reproducible; success path not provable at `ptrace_scope` 1; man text for the rest |
| `lsof-and-fuser-find-holders-of-a-file-or-mount` | command-heavy | `lsof -p $$`, `lsof -t`, `fuser -v`, `fuser -vm`: headers and access letters |
| `d-state-storage-wait-causes-and-first-evidence` | source-reading | `tools/kgrep blk_io_schedule block/blk-core.c` per tag, iostat man |
| `sar-read-a-saved-sysstat-data-file` | command-heavy | `sar -o`, `sar -f`, `-t` with changed `TZ`, `sadf -H`, bad and `.xz` file |
| `sar-cpu-run-queue-memory-and-swap-reports` | command-heavy | `sar -f <FILE> -u -q -r -S -W -w` headers |
| `sar-block-device-paging-and-network-reports` | command-heavy | `sar -f <FILE> -B -b -d -p -n DEV` headers |
| `sadf-export-formats-and-utc-timestamps` | command-heavy | `sadf -d -p -j -x -T -t -U`, `-s`/`-e` window in UTC vs local |
| `sysstat-collection-restart-marks-and-retention` | source-reading | sa1, sadc, sysstat(5) man pages and FAQ |
| `benchmark-method-baseline-repeat-and-tool-limits` | source-reading | stress-ng(1), iperf3(1) text |
| `iperf3-server-and-client-throughput-run` | source-reading | iperf3(1); not run (network) |
| `stress-ng-load-generation-and-safety-limits` | command-heavy | `stress-ng --cpu 1 --timeout 1s --metrics-brief` and flag greps in the man page |
| `sysbench-cpu-memory-and-fileio-runs` | command-heavy | `sysbench --help`, `sysbench <TEST> help`, `sysbench cpu --time=1 run` |
| `proc-pid-stat-and-status-fields-and-state` | command-heavy | `cat /proc/self/stat`, `/proc/self/status` field names against the man page |
| `proc-pid-fd-limits-io-and-maps-files` | command-heavy | `ls -l /proc/self/fd`, `cat /proc/self/limits`, `/proc/self/io`, `/proc/self/smaps` keys |
| `proc-system-files-loadavg-stat-meminfo-and-vmstat` | command-heavy | `cat /proc/loadavg`, `head -1 /proc/stat`, `grep MemAvailable /proc/meminfo`, `/proc/vmstat` names |
| `proc-parsing-pitfalls-comm-counters-and-permissions` | command-heavy | the `comm` trick on the shell's own process, two readings of `/proc/stat`, `grep " proc " /proc/mounts` |

Tally: 15 command-heavy, 14 source-reading.

Recommendation: the trial suits E10 better than any earlier epic because 15 of 29 cards are command-heavy and need no root, no network, and no risk. Best lanes: B1 (T102, four cards, all command-heavy, one generated file, deterministic structure) and B2 (T105 three cards plus the collection card, mostly command-heavy), then A1 (vmstat, iostat, mpstat-pidstat plus use-method). Source-reading control lanes: A3 (T103: four cards; the runner can only read man pages, so the trial shows how a runner with nothing to execute behaves) and A4 (T106 storage and state cards use kgrep). Avoid for the trial: T104 iperf3 and stress-ng beyond 1 s (load, network), `perf c2c record`, any bpftrace run. Because T102 and T105 do not need T100 (section 4), the trial does not have to wait for the human. A prerequisite for a fair comparison: both passes use the same scratch directory rule (`/tmp/opencode/<lane>/`), non-root, host only, and the runner logs "host and tool version" with every result.

## 6. Lanes, tiers and review

Disjoint file ownership: each lane owns the card ids listed and writes only `deck/cards/<topic>/<id>.md` for them plus its own log `dev/logs/<lane>.md`; no lane edits `tools/`, `dev/AUDIT.md` (the reviewer does) or another lane's cards; no lane commits generated files (`deck/index.jsonl`, `skills/*/references/`, `dist/`). `Related` ids point only to the same lane or to existing deck cards. No lane writes a card with an id outside this table. All 29 ids are unique and none exists in the deck. Topic folders wait for decision D1.

Wave a (no T100 dependency in the INDEX): T101, T103, T106.

| Lane | Task rows | Cards owned (unique ids) | Tier | Why this tier |
| - | - | - | - | - |
| A1 | T101 (part 1) | `use-method-run-queue-and-saturation`, `vmstat-columns-and-first-sample`, `iostat-extended-columns-and-first-report`, `mpstat-and-pidstat-per-cpu-and-per-task` | M | claims in the table are host man text and short runs; tags `unverified`; caveats (`%util`, `iowait`) are written down, so no design call is left to the writer |
| A2 | T101 (part 2) and T103 (part 1) | `psi-some-and-full-pressure-files`, `numa-layout-numastat-and-numactl-views`, `perf-c2c-record-and-report-shared-cache-lines`, `bcc-tools-biolatency-runqlat-and-fs-slower-flags` | M | PSI meanings stay `not checked`; c2c and BCC rows need confirm lines; the tables settle the facts. H would not add facts |
| A3 | T103 (part 2) | `bpftrace-privileges-list-probes-and-dry-run`, `ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities`, `bpftrace-one-liners-vfs-read-openat-and-run-queue-wait`, `ebpf-tracing-overhead-and-measure-before-use` | M, with mandatory H review | security and tracing safety, but every sourced fact is already extracted; the rules of G5 forbid the risky statements. The writer must not strengthen any tag or add an overhead claim |
| A4 | T106 | `stuck-process-first-split-by-state-letter-and-syscall`, `strace-attach-to-a-live-process-limits-and-cost`, `lsof-and-fuser-find-holders-of-a-file-or-mount`, `d-state-storage-wait-causes-and-first-evidence` | M | the E5 overlap rule and the audit corrections are in section 2; the kernel claim S106-17 is a kgrep result with tags |

Wave b (needs T100 only on paper; section 4 shows it is not needed for these 13 cards): T102, T104, T105.

| Lane | Task rows | Cards owned (unique ids) | Tier | Why this tier |
| - | - | - | - | - |
| B1 | T102 (part 1) | `sar-read-a-saved-sysstat-data-file`, `sar-cpu-run-queue-memory-and-swap-reports`, `sar-block-device-paging-and-network-reports`, `sadf-export-formats-and-utc-timestamps` | M | every claim is a run on a generated file; the timestamp rules are proven; no design call |
| B2 | T102 (part 2) and T105 (part 1) | `sysstat-collection-restart-marks-and-retention`, `proc-pid-stat-and-status-fields-and-state`, `proc-pid-fd-limits-io-and-maps-files`, `proc-system-files-loadavg-stat-meminfo-and-vmstat` | M | host man pages and `/proc/self` runs; version tags copied as written |
| B3 | T105 (part 2) and T104 | `proc-parsing-pitfalls-comm-counters-and-permissions`, `benchmark-method-baseline-repeat-and-tool-limits`, `iperf3-server-and-client-throughput-run`, `stress-ng-load-generation-and-safety-limits`, `sysbench-cpu-memory-and-fileio-runs` | M | five short cards; load-changing rows need confirm lines; the writer must not run iperf3 or anything beyond 1 s |

Suggested order if the M provider is limited: A4 and A3 first (they carry the intrusive rows and need the most review), then A1, A2, then B1, B2, B3. Wave a lanes touch disjoint files and may run in parallel (4 M lanes); same for wave b (3 M lanes). T107 to T111 (skills) and T077 (questions) come after review.

Review lanes for the H reviewer (T072; at most two H lanes at once; each reviewer re-runs the host commands and the `tools/kgrep` probes from the claims tables and tests every defect class of the worker brief):

| Review lane | Cards | Notes |
| - | - | - |
| R1 | all of A1 and A2 (8 cards) | re-run `vmstat`, `iostat -x`, `mpstat`, `pidstat`, `numastat`, `numactl --hardware`; check no threshold, `%util` and `iowait` caveats present, PSI meaning left `not checked` and the cpu `full` conflict stated, `perf c2c record` behind confirm, `-F` and `-a` `unverified` |
| R2 | all of A3 and A4 (8 cards) | one-liners `unverified` and "not run", confirm lines on every probe-attaching row, no overhead number, lockdown card quotes the host man only, strace card names the two refusal lines and no 50x to 400x, `fuser -k` absent or confirmed, `lsof +D` warning present, storage card links existing cards and does not repeat `stack` or `wchan`, kgrep results quoted with tags |
| R3 | all of B1 and B2 (8 cards) | re-run `sar -o`, `sar -f`, `sadf` on a fresh scratch file; check the three timestamp rules, the `.xz` result, no `/var/log/sa` content claimed for other families; `/proc/self` runs for T105; no `diskstats` field list; no slab rows |
| R4 | B3 (5 cards) | benchmark cards: confirm lines, `risk` values (`stress-ng` disruptive), fio absent, no loopback claim, bogo-ops statement present, no unsourced numbers |

Run R1 and R2 together, then R3 and R4. The reviewer logs `approved` or `fixed` per card in the lane logs and records every corrected claim in `dev/AUDIT.md` (old claim, new claim, source). Candidates to log at review from this survey: research `biolatency -D` read/write split, "zero overhead" and "LOW" tracing, strace "50x to 400x" and "halts every thread", PSI avg10 thresholds and the cpu `full` line, NUMA latency figures, `kill -9` handling (already E5).

## 7. Retrieval questions needed (hint only; the question writer decides the text)

Every card needs 2 questions: one prose question; a card about log lines also needs one log-class question (a pasted excerpt, normalised as in card-spec). Where a card has no log line, the second hint is a second prose question. Hints are one line.

| Card | Question hint 1 | Question hint 2 |
| - | - | - |
| `use-method-run-queue-and-saturation` | how do I tell CPU saturation from high utilization | why does load average rise when tasks wait on disk |
| `vmstat-columns-and-first-sample` | what do the r and b columns of vmstat mean | why is the first vmstat line different from the rest |
| `iostat-extended-columns-and-first-report` | does 100 percent util mean the disk is saturated | what does await include in iostat -x |
| `mpstat-and-pidstat-per-cpu-and-per-task` | how to see per-CPU usage and per-process context switches | which process causes the iowait or steal percentage |
| `psi-some-and-full-pressure-files` | where to read memory pressure stall information | pasted `some avg10=... avg60=... total=...` lines (prose with pasted output) |
| `numa-layout-numastat-and-numactl-views` | how to check NUMA node layout and per-node memory | what numa_miss and other_node counters say |
| `perf-c2c-record-and-report-shared-cache-lines` | how to find false sharing with perf c2c | what HITM means in perf c2c output |
| `bcc-tools-biolatency-runqlat-and-fs-slower-flags` | which flag gives a block latency histogram per disk | how to trace slow ext4 or xfs operations |
| `bpftrace-privileges-list-probes-and-dry-run` | why bpftrace says missing capability | log: `ERROR: Missing CAP_DAC_READ_SEARCH capability, please run bpftrace as the root user.` |
| `ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities` | why does a tracing tool fail on a locked-down kernel | log: `Lockdown: <comm>: ... is restricted, see man kernel_lockdown.7` |
| `bpftrace-one-liners-vfs-read-openat-and-run-queue-wait` | how to histogram vfs_read latency with bpftrace | how to trace which files a process opens |
| `ebpf-tracing-overhead-and-measure-before-use` | is eBPF tracing safe on a production server | which BCC tools get expensive at high event rates |
| `stuck-process-first-split-by-state-letter-and-syscall` | what do D, T and Z mean in the ps state column | how to see which syscall a stuck process is in |
| `strace-attach-to-a-live-process-limits-and-cost` | is it safe to run strace -p on a live service | log: `strace: attach: ptrace(PTRACE_SEIZE, <PID>): Operation not permitted` |
| `lsof-and-fuser-find-holders-of-a-file-or-mount` | which process keeps a mount busy | why lsof hangs on a dead NFS server |
| `d-state-storage-wait-causes-and-first-evidence` | processes in D state on a slow disk but no hung task report | what to check first when tasks wait on block I/O |
| `sar-read-a-saved-sysstat-data-file` | how to read a saved sar file from a crashed host | log: `Invalid system activity file: <FILE>` |
| `sar-cpu-run-queue-memory-and-swap-reports` | which sar option shows run queue and blocked tasks | which sar option shows swapping |
| `sar-block-device-paging-and-network-reports` | how to see disk await and network throughput from a sar file | which sar option shows major page faults |
| `sadf-export-formats-and-utc-timestamps` | how to export sar data as csv or json | why sadf times differ from sar by hours |
| `sysstat-collection-restart-marks-and-retention` | what is the LINUX RESTART line in sar output | how many days of sar data are kept |
| `benchmark-method-baseline-repeat-and-tool-limits` | how to benchmark before and after a change | can stress-ng be used as a benchmark |
| `iperf3-server-and-client-throughput-run` | how to measure network throughput between two hosts | which iperf3 flags reverse direction and run parallel streams |
| `stress-ng-load-generation-and-safety-limits` | how to generate CPU or memory load for a test safely | why a stress-ng memory test froze the host |
| `sysbench-cpu-memory-and-fileio-runs` | how to run a short sysbench cpu test | what does sysbench fileio prepare write |
| `proc-pid-stat-and-status-fields-and-state` | which field of /proc/PID/stat is the state | where to read a process's context switch counts |
| `proc-pid-fd-limits-io-and-maps-files` | how to see a process's open file limit and io counters | which /proc file lists a process's memory mappings |
| `proc-system-files-loadavg-stat-meminfo-and-vmstat` | what are the fields of /proc/loadavg | which /proc/meminfo field estimates available memory |
| `proc-parsing-pitfalls-comm-counters-and-permissions` | why parsing /proc/PID/stat breaks on some process names | why a /proc file is empty or permission denied for other users |

## 8. Counts of claims by task

Counted by script from the third column of each claims table (`yes`, `partly`, `no`). A `yes` row is proven for one host, one tool version or the listed tags; no `yes` row proves a per-family or per-release statement. "Provable" = yes or partly.

| Task | Claim rows | yes | partly | no | provable (yes or partly) | not provable (no) |
| - | - | - | - | - | - | - |
| T101 | 27 | 14 | 6 | 7 | 20 | 7 |
| T102 | 21 | 13 | 5 | 3 | 18 | 3 |
| T103 | 20 | 12 | 2 | 6 | 14 | 6 |
| T104 | 16 | 9 | 1 | 6 | 10 | 6 |
| T105 | 19 | 14 | 1 | 4 | 15 | 4 |
| T106 | 22 | 16 | 1 | 5 | 17 | 5 |
| Total | 125 | 78 | 16 | 31 | 94 | 31 |

Per-card tag consequence: all command rows are `unverified` (the MAN-CACHE holds none of the E10 tools), so card-level `verified` is `unverified` for every command card; `verified: none` only for pure concept cards without a Commands table (`use-method-run-queue-and-saturation`, `benchmark-method-baseline-repeat-and-tool-limits`, `sysstat-collection-restart-marks-and-retention` if written without commands).

Cards by readiness:

| Class | Cards |
| - | - |
| Real local proof for most claims (host man plus runs on a generated file or `/proc/self`) | `sadf-export-formats-and-utc-timestamps`, `sar-read-a-saved-sysstat-data-file`, `sar-cpu-run-queue-memory-and-swap-reports`, `sar-block-device-paging-and-network-reports`, `proc-pid-stat-and-status-fields-and-state`, `proc-pid-fd-limits-io-and-maps-files`, `proc-system-files-loadavg-stat-meminfo-and-vmstat`, `proc-parsing-pitfalls-comm-counters-and-permissions`, `vmstat-columns-and-first-sample`, `iostat-extended-columns-and-first-report`, `mpstat-and-pidstat-per-cpu-and-per-task`, `lsof-and-fuser-find-holders-of-a-file-or-mount`, `strace-attach-to-a-live-process-limits-and-cost`, `stress-ng-load-generation-and-safety-limits` (14) |
| Proven for one host or some tags; per-family rows `not checked` (acceptable, labelled) | `d-state-storage-wait-causes-and-first-evidence`, `stuck-process-first-split-by-state-letter-and-syscall`, `numa-layout-numastat-and-numactl-views`, `perf-c2c-record-and-report-shared-cache-lines`, `bcc-tools-biolatency-runqlat-and-fs-slower-flags`, `ebpf-tracing-overhead-and-measure-before-use`, `ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities`, `bpftrace-privileges-list-probes-and-dry-run`, `sysbench-cpu-memory-and-fileio-runs`, `iperf3-server-and-client-throughput-run`, `sysstat-collection-restart-marks-and-retention` (11) |
| Mostly `unverified` or weakly sourced | `psi-some-and-full-pressure-files` (meanings not checked), `use-method-run-queue-and-saturation` (method has no local text), `bpftrace-one-liners-vfs-read-openat-and-run-queue-wait` (not runnable here), `benchmark-method-baseline-repeat-and-tool-limits` (practice, labelled) (4) |
| Postponed until a source exists | `fio-job-options-and-write-test-safety`, `sysfs-block-cpu-and-node-attributes-reading` (2) |

## 9. Overall fetch ranking (NOT APPROVED)

| Rank | Item | Unlocks |
| - | - | - |
| 1 | Extend the man-check cache to the E10 tools on all images: procps (vmstat, ps, free), sysstat (iostat, mpstat, pidstat, sar, sadf, sadc), strace, lsof, psmisc (fuser), perf, bpftrace, bcc-tools, numactl, iperf3, stress-ng, sysbench, fio | the `man` tag and per-family rows in about 20 of 29 cards; claims S101-3 to S101-12, S101-19 to S101-23, S102-2, S102-12 to S102-18, S103-3, S103-8 to S103-11, S103-18, S104-3, S104-6, S104-10, S105 (page set per image), S106-1, S106-6 to S106-16 |
| 2 | Kernel documents and files absent from the 7 tags: `Documentation/accounting/psi.rst`, `Documentation/admin-guide/iostats.rst`, `Documentation/filesystems/proc.rst`, `Documentation/ABI/stable/sysfs-block` and cpu and node ABI files, `kernel/sched/psi.c`, `fs/proc/*`, `security/lockdown/lockdown.c`, `kernel/bpf/*` | PSI meanings and availability (S101-14 to S101-16), `/proc/diskstats` fields (S105-13), per-tag proc keys (S105-17), sysfs card (S105-18), lockdown text and modes (S103-13 to S103-15), `/proc/<PID>/syscall` per tag (S106-3) |
| 3 | fio documentation (man page and HOWTO), or the T100 fio sheet | the postponed fio card and its safety text (S104-14) |
| 4 | Brendan Gregg's USE Method page; benchmarking method source | S101-1, S104-15 |
| 5 | Distro packaging notes for sysstat (directory and scheduler per family) and for bpftrace and bcc (packages and paths per family) | S102-2, S102-18, S103-11, S103-18 per family |
| 6 | Upstream sysstat `CHANGES` per shipped version; bpftrace and bcc release notes | version boundaries of `sar`, `sadf` options and columns (S102-6, S102-13, S102-14) |

Top three: (1) the man-check cache extension for E10 tools, (2) kernel documents and files for PSI, procfs, sysfs and lockdown, (3) fio documentation.

## 10. Not done on purpose

No card written; no change to `deck/`, `skills/`, `tools/`, ADRs, GLOSSARY, card-spec, INDEX, `dev/AUDIT.md` or any other dev file; no commit; no network; no fetch; T100 was not asked of anybody. Not run: perf record, any bpftrace probe, iperf3, fio, a long benchmark. The only write outside the two deliverables was scratch under `/tmp/opencode/e10s0/` (removed at the end).

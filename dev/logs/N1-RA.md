# N1-RA: review of the N1-A relabel (kernel-log/log -> live)

Reviewer tier H, editor lane, no card edited. Standard applied: ADR 0010, live means the output of commands run on a live host. A row counts as live when the command runs on the host (reads its state, probes it, or runs a load or probe from it); a row that reads only a saved file copied from another host would not (the sar cards in section 1d of dev/topic-recheck.md, none of them in this list).

## Checks
- git diff -U0 over the 37 paths: each file has exactly one changed line, `artifacts: [kernel-log]` -> `artifacts: [live]` (36 cards) or `artifacts: [log]` -> `artifacts: [live]` (failed-unit-triage-is-system-running-and-systemctl-failed). Nothing else changed in the 37 cards. The `live` value is in the artifacts row of dev/card-spec.md.
- python3 tools/export.py --out /tmp/opencode/N1-RA/index.jsonl: exit 0, wrote 196 records.
- cmp /tmp/opencode/N1-RA/index.jsonl deck/index.jsonl: exit 0, no output, the files are identical.
- python3 tools/eval.py --chunks /tmp/opencode/N1-RA/index.jsonl --baseline /tmp/opencode/baseline/n1v-eval.txt: exit 0; no topic below its baseline (block below).

Baseline compare block (pasted from the eval output):

```
--- baseline compare (tolerance 0.00) ---
vmcore             1.00 -> 1.00  same
kernel-log         0.94 -> 0.94  same
system-log         1.00 -> 1.00  same
process-core       1.00 -> 1.00  same
binary-analysis    1.00 -> 1.00  same
debug-artifacts    1.00 -> 1.00  same
support-bundles    1.00 -> 1.00  same
performance        0.98 -> 0.98  same
live-system        0.97 -> 0.97  same
packages           1.00 -> 1.00  same
time-dns-tls       1.00 -> 1.00  same
ha-cluster         1.00 -> 1.00  same
hardware           1.00 -> 1.00  same
--- per-question changes (printed only, not a gate) ---
```

## Per card

Rows = Commands table rows with a command (rows reading `n/a:` are not counted; the only such rows are 2 in the livepatch card). Total 154 rows over 37 cards.

| Card id | Rows read | Live |
| - | - | - |
| d-state-storage-wait-causes-and-first-evidence | 2 | yes |
| lsof-and-fuser-find-holders-of-a-file-or-mount | 5 | yes |
| proc-parsing-pitfalls-comm-counters-and-permissions | 2 | yes |
| proc-pid-fd-limits-io-and-maps-files | 3 | yes |
| proc-pid-stat-and-status-fields-and-state | 2 | yes |
| proc-system-files-loadavg-stat-meminfo-and-vmstat | 3 | yes |
| strace-attach-to-a-live-process-limits-and-cost | 3 | yes |
| stuck-process-first-split-by-state-letter-and-syscall | 4 | yes |
| livepatch-state-sysfs-directory-modules-and-taint | 3 | yes |
| package-manager-lock-holder-before-any-delete | 2 | yes |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 5 | yes |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 4 | yes |
| crypto-policy-show-check-and-openssl-handshake-probe | 7 | yes |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 4 | yes |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 3 | yes |
| bcc-tools-biolatency-runqlat-and-fs-slower-flags | 5 | yes |
| bpftrace-one-liners-vfs-read-openat-and-run-queue-wait | 4 | yes |
| bpftrace-privileges-list-probes-and-dry-run | 6 | yes |
| ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities | 3 | yes |
| iostat-extended-columns-and-first-report | 4 | yes |
| iperf3-server-and-client-throughput-run | 3 | yes |
| mpstat-and-pidstat-per-cpu-and-per-task | 5 | yes |
| numa-layout-numastat-and-numactl-views | 5 | yes |
| perf-c2c-record-and-report-shared-cache-lines | 2 | yes |
| psi-some-and-full-pressure-files | 4 | yes |
| stress-ng-load-generation-and-safety-limits | 3 | yes |
| sysbench-cpu-memory-and-fileio-runs | 5 | yes |
| vmstat-columns-and-first-sample | 4 | yes |
| hung-task-knobs-and-live-d-state-evidence | 5 | yes |
| kernel-memory-growth-slab-pagetables-kernelstack | 6 | yes |
| nfs-client-evidence-nfsstat-ss-and-rpcdebug | 8 | yes |
| nfs-hang-d-state-and-killable-waits | 3 | yes |
| oom-settings-and-cgroup-memory-counters | 3 | yes |
| support-state-facts-to-record-before-escalation | 14 | yes |
| systemd-analyze-blame-critical-chain-time-and-verify | 4 | yes |
| systemd-boot-targets-and-required-versus-wanted-units | 2 | yes |
| failed-unit-triage-is-system-running-and-systemctl-failed | 4 | yes |

## Notes on rows that are not plain reads (all still yes)
- State-changing rows run on the live host behind a CONFIRM WITH HUMAN line, so their output is live too: chrony-sources... (`chronyc makestep`, `hwclock --systohc`), crypto-policy... (`--set`), glibc-dns-timeouts... (append to `/etc/resolv.conf`), hung-task-knobs... and oom-settings... (`sysctl -w`), nfs-client-evidence... (`rpcdebug`), failed-unit-triage... (`reset-failed`), solver-conflict-evidence... (`zypper verify` without `--dry-run`), sysbench... (`fileio prepare`, `cleanup`).
- Load and probe rows run from the live host: stress-ng..., sysbench..., iperf3... (`-c` talks to a second host, `-s` listens here), bcc-tools..., bpftrace-*; the output is a measurement taken on this host.
- File-path rows with no stated origin, read as files on the live host: `openssl x509 -in <PEM>` in crypto-policy... and `systemd-analyze verify <FILE>` in systemd-analyze...; each card has other rows that read host state, and no card text says the file came from another host. If the human wants a stricter reading (a file row is not live), these two cards are the only ones in doubt.
- `perf c2c report --stdio` reads the data file written by the `record` row of the same card on the same host.

## N1-A: approved

No card is rejected. Every Commands row of the 37 cards is run on a live host (154 rows); the index is identical to a fresh export; per-topic recall equals the baseline in all 13 topics.

## Repository state
`git status --short` shows no file of this lane except `dev/logs/N1-RA.md` (new). Paths changed by other lanes, not mine: the 37 card files and their copies under `skills/*/references/`, `deck/index.jsonl`, `dev/backlog/EXECUTION.md`, `dev/decisions.md`, `dev/skeleton.md`, `tools/task`, deleted `dev/e11-fact-survey.md` and `dev/e12-fact-survey.md`, and the logs `dev/logs/N1-A.md`, `N1-B.md`, `N1-C.md`, `N1-E0.md`, `N1-V.md`.

## d-state-storage-wait-causes-and-first-evidence: approved
2 Commands rows read; live.

## lsof-and-fuser-find-holders-of-a-file-or-mount: approved
5 Commands rows read; live.

## proc-parsing-pitfalls-comm-counters-and-permissions: approved
2 Commands rows read; live.

## proc-pid-fd-limits-io-and-maps-files: approved
3 Commands rows read; live.

## proc-pid-stat-and-status-fields-and-state: approved
2 Commands rows read; live.

## proc-system-files-loadavg-stat-meminfo-and-vmstat: approved
3 Commands rows read; live.

## strace-attach-to-a-live-process-limits-and-cost: approved
3 Commands rows read; live.

## stuck-process-first-split-by-state-letter-and-syscall: approved
4 Commands rows read; live.

## livepatch-state-sysfs-directory-modules-and-taint: approved
3 Commands rows read; live.

## package-manager-lock-holder-before-any-delete: approved
2 Commands rows read; live.

## solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver: approved
5 Commands rows read; live.

## chrony-sources-symbols-makestep-and-rtc-before-stepping: approved
4 Commands rows read; live.

## crypto-policy-show-check-and-openssl-handshake-probe: approved
7 Commands rows read; live.

## dns-lookup-path-nsswitch-hosts-getent-versus-dig: approved
4 Commands rows read; live.

## glibc-dns-timeouts-resolv-conf-options-and-res-options: approved
3 Commands rows read; live.

## bcc-tools-biolatency-runqlat-and-fs-slower-flags: approved
5 Commands rows read; live.

## bpftrace-one-liners-vfs-read-openat-and-run-queue-wait: approved
4 Commands rows read; live.

## bpftrace-privileges-list-probes-and-dry-run: approved
6 Commands rows read; live.

## ebpf-tracing-blocked-by-kernel-lockdown-or-capabilities: approved
3 Commands rows read; live.

## iostat-extended-columns-and-first-report: approved
4 Commands rows read; live.

## iperf3-server-and-client-throughput-run: approved
3 Commands rows read; live.

## mpstat-and-pidstat-per-cpu-and-per-task: approved
5 Commands rows read; live.

## numa-layout-numastat-and-numactl-views: approved
5 Commands rows read; live.

## perf-c2c-record-and-report-shared-cache-lines: approved
2 Commands rows read; live.

## psi-some-and-full-pressure-files: approved
4 Commands rows read; live.

## stress-ng-load-generation-and-safety-limits: approved
3 Commands rows read; live.

## sysbench-cpu-memory-and-fileio-runs: approved
5 Commands rows read; live.

## vmstat-columns-and-first-sample: approved
4 Commands rows read; live.

## hung-task-knobs-and-live-d-state-evidence: approved
5 Commands rows read; live.

## kernel-memory-growth-slab-pagetables-kernelstack: approved
6 Commands rows read; live.

## nfs-client-evidence-nfsstat-ss-and-rpcdebug: approved
8 Commands rows read; live.

## nfs-hang-d-state-and-killable-waits: approved
3 Commands rows read; live.

## oom-settings-and-cgroup-memory-counters: approved
3 Commands rows read; live.

## support-state-facts-to-record-before-escalation: approved
14 Commands rows read; live.

## systemd-analyze-blame-critical-chain-time-and-verify: approved
4 Commands rows read; live.

## systemd-boot-targets-and-required-versus-wanted-units: approved
2 Commands rows read; live.

## failed-unit-triage-is-system-running-and-systemctl-failed: approved
4 Commands rows read; live.

Result: N1-A approved, 37 of 37 cards live, export and cmp clean, no topic below baseline.

STATUS: DONE
cost: in=62000 out=7000 (estimate)

# FU-5: FU regeneration and verification

## Results

### 1. tools/build.py
```
20 skills, 184 references: 15 written, 0 removed
```
New card `ipmi-sel-read-triage-clock-and-clear` copied into `skills/hardware-memory-evidence/references/` (new untracked file); changed card `ipmi-bmc-in-band-access-and-sel-read-first-pass` refreshed there as well.

### 2. tools/export.py
```
wrote 213 records to deck/index.jsonl
```

### 3. tools/validate.py
```
WARN  deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
WARN  deck/cards/live-system/stuck-process-first-split-by-state-letter-and-syscall.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
213 cards, 20 skills: 0 errors, 2 warnings
```
Exit 0. Exactly the two known CONFIRM heuristics; nothing else. No ANOMALY.

### 4. tools/skeleton --check
```
19 skills, up to date
```
Exit 0.

### 5. tools/eval.py (final recall lines)
```
packages           recall@1=0.90  recall@3=1.00  (10 questions)
time-dns-tls       recall@1=1.00  recall@3=1.00  (8 questions)
ha-cluster         recall@1=1.00  recall@3=1.00  (14 questions)
hardware           recall@1=0.96  recall@3=1.00  (38 questions)
overall            recall@1=0.85  recall@3=0.95  (recall over all expected ids)
```
Header: `--- recall@k by topic (402 questions, 213 records) ---`; recall@3 by class: prose 0.99 (311), log 0.90 (91), overall 0.95. The three new SEL-card questions appear in the hardware set (38 questions), e.g. `ipmitool sel info says overflow...`, `BMC event log entries show Pre-Init...`, `how do I list only the newest BMC system event log entries...`; hardware recall@3=1.00.

### 6. tools/room per card (token counts, `<tokens> <delta1> <delta2> <n> path / files <n> over 0`)
```
deck/cards/kernel-log/sysrq-letters-that-crash-sync-remount-or-reboot.md   698
deck/cards/performance/nfs-mountstats-rtt-versus-execution-time-per-operation.md  673
deck/cards/support-bundles/sosreport-collect-low-impact-archive.md         680
deck/cards/hardware/nvme-smart-log-critical-warning-bit-and-field-texts.md 686
deck/cards/debug-artifacts/debuginfo-package-per-family.md                 698
deck/cards/performance/sar-block-device-paging-and-network-reports.md      693
deck/cards/hardware/ipmi-bmc-in-band-access-and-sel-read-first-pass.md     682
deck/cards/hardware/ipmi-sel-read-triage-clock-and-clear.md                696
```
Raw lines:
```
698 -138 -98 2 deck/cards/kernel-log/sysrq-letters-that-crash-sync-remount-or-reboot.md
673 -113 -73 27 deck/cards/performance/nfs-mountstats-rtt-versus-execution-time-per-operation.md
680 -120 -80 20 deck/cards/support-bundles/sosreport-collect-low-impact-archive.md
686 -126 -86 14 deck/cards/hardware/nvme-smart-log-critical-warning-bit-and-field-texts.md
698 -138 -98 2 deck/cards/debug-artifacts/debuginfo-package-per-family.md
693 -133 -93 7 deck/cards/performance/sar-block-device-paging-and-network-reports.md
682 -122 -82 18 deck/cards/hardware/ipmi-bmc-in-band-access-and-sel-read-first-pass.md
696 -136 -96 4 deck/cards/hardware/ipmi-sel-read-triage-clock-and-clear.md
```
All within the 120-700 token range.

### 7. tools/state
```
cards 213
topics 13
questions 402
skills 20
test-files 24
```

### 8. git status --short
```
 M deck/cards/debug-artifacts/debuginfo-package-per-family.md
 M deck/cards/hardware/ipmi-bmc-in-band-access-and-sel-read-first-pass.md
 M deck/cards/hardware/nvme-smart-log-critical-warning-bit-and-field-texts.md
 M deck/cards/kernel-log/sysrq-letters-that-crash-sync-remount-or-reboot.md
 M deck/cards/performance/benchmark-method-baseline-repeat-and-tool-limits.md
 M deck/cards/performance/ebpf-tracing-overhead-and-measure-before-use.md
 M deck/cards/performance/nfs-mountstats-rtt-versus-execution-time-per-operation.md
 M deck/cards/performance/sadf-export-formats-and-utc-timestamps.md
 M deck/cards/performance/sar-block-device-paging-and-network-reports.md
 M deck/cards/performance/sar-cpu-run-queue-memory-and-swap-reports.md
 M deck/cards/performance/sar-read-a-saved-sysstat-data-file.md
 M deck/cards/performance/sysstat-collection-restart-marks-and-retention.md
 M deck/cards/performance/use-method-run-queue-and-saturation.md
 M deck/cards/support-bundles/sosreport-collect-low-impact-archive.md
 M deck/eval/questions.jsonl
 M deck/index.jsonl
 M dev/AUDIT.md
 M skills/benchmarking/references/benchmark-method-baseline-repeat-and-tool-limits.md
 M skills/bpftrace-bcc-tracing/references/ebpf-tracing-overhead-and-measure-before-use.md
 M skills/hardware-memory-evidence/SKILL.md
 M skills/hardware-memory-evidence/references.txt
 M skills/hardware-memory-evidence/references/ipmi-bmc-in-band-access-and-sel-read-first-pass.md
 M skills/kernel-crash-analysis/references/debuginfo-package-per-family.md
 M skills/kernel-hang-analysis/references/sysrq-letters-that-crash-sync-remount-or-reboot.md
 M skills/nfs-analysis/references/nfs-mountstats-rtt-versus-execution-time-per-operation.md
 M skills/performance-measurement/references/sadf-export-formats-and-utc-timestamps.md
 M skills/performance-measurement/references/sar-block-device-paging-and-network-reports.md
 M skills/performance-measurement/references/sar-cpu-run-queue-memory-and-swap-reports.md
 M skills/performance-measurement/references/sar-read-a-saved-sysstat-data-file.md
 M skills/performance-measurement/references/sysstat-collection-restart-marks-and-retention.md
 M skills/performance-measurement/references/use-method-run-queue-and-saturation.md
 M skills/support-archive-reading/references/sosreport-collect-low-impact-archive.md
 M skills/vendor-escalation-package/references/sosreport-collect-low-impact-archive.md
?? deck/cards/hardware/ipmi-sel-read-triage-clock-and-clear.md
?? dev/logs/FU-1.md
?? dev/logs/FU-2.md
?? dev/logs/FU-3.md
?? dev/logs/FU-4.md
?? dev/logs/FU-8.md
?? skills/hardware-memory-evidence/references/ipmi-sel-read-triage-clock-and-clear.md
```
(`deck/cards/hardware/ipmi-sel-read-triage-clock-and-clear.md` and the modified card copies under `skills/*/references/` are the expected outputs of steps 1-2; the deck card edits and `dev/AUDIT.md`, `deck/eval/questions.jsonl`, `skills/hardware-memory-evidence/SKILL.md`, `references.txt` modifications are from earlier FU tasks, not from this run.)

## State

tools/state:
```
cards 213
topics 13
questions 402
skills 20
test-files 24
```

git status: recorded in step 8 above.

STATUS: DONE
cost: in=~45k out=~6k (estimate)

# FU-3: T068 fixes (nvme, debuginfo, sar; artifacts batch)

## Changes

### deck/cards/hardware/nvme-smart-log-critical-warning-bit-and-field-texts.md
- Summary: replaced "usage fields below" with "spare, wear and error fields" and named the 3.0+ form; removed the internal pointer.
- Commands: kept `all | nvme log smart <DEVICE> | unverified`; added `all | nvme smart-log <DEVICE> | unverified` for the pre-3.0 form. Family is `all` because the release mapping is not checked; the version split is stated in Pitfalls.
- Pitfalls: first bullet states the version split and links the sibling card `nvme-cli-smart-log-critical-warning-and-command-names`; the release mapping is marked not checked.
- Pitfalls: the field-name bullet now says Details use the SMART/Health header names and that the nvme 3.2 binary on one host prints `available_spare` and `percentage_used`. Details names were not renamed.
- Tags: unchanged (`log smart` row unverified; new row unverified).

### deck/cards/debug-artifacts/debuginfo-package-per-family.md
- Details: removed the CONFIRM line from above `## Commands`.
- Commands: CONFIRM line placed directly above the rhel9 repository-enable row, and another directly above the rhel9 `dnf install` row. The sles15sp6 `zypper install` and debian `apt install` rows follow that second line and are not given their own line, to keep the card under 700 tokens. The validator treats a CONFIRM line as covering the rows after it.
- Summary: reworded to state what the card holds: query rows for rhel, sles and debian; enable and install rows only for rhel9, sles15sp6 and debian. No new claims.
- Front matter `symptoms`: "install vmlinux" replaced by "vmlinux file not found" (a searchable phrase; no path definition added, which would cost more tokens).
- Pitfalls: Debian/Ubuntu line shortened to the same facts (`-dbg` in main archive; Ubuntu `-dbgsym` from ddebs, unverified). The RHEL AlmaLinux pitfall is kept as is.
- Details: shortened the `<VERSION>` bullet to the same meaning (size).
- risk: `intrusive` verified, unchanged (the CONFIRM lines require at least intrusive).

### deck/cards/performance/sar-block-device-paging-and-network-reports.md
- Summary: expanded from one to two sentences (original wording; no new facts).
- Details: removed the example parenthetical "(run: `-d` on a `-S SNMP` file, `-n IP` on a `-S DISK` file)" to hold the size under 700 tokens; the rule it illustrates stays in the same line.
- Pitfalls: the existing evidence line now also says column names were checked on one host only.
- Tags: no row tag changed.

### Artifacts batch (performance topic)
Files changed (only the front-matter `artifacts` line, `[kernel-log]` to `[live]`):
- deck/cards/performance/benchmark-method-baseline-repeat-and-tool-limits.md
- deck/cards/performance/ebpf-tracing-overhead-and-measure-before-use.md
- deck/cards/performance/sadf-export-formats-and-utc-timestamps.md
- deck/cards/performance/sar-block-device-paging-and-network-reports.md
- deck/cards/performance/sar-cpu-run-queue-memory-and-swap-reports.md
- deck/cards/performance/sar-read-a-saved-sysstat-data-file.md
- deck/cards/performance/sysstat-collection-restart-marks-and-retention.md
- deck/cards/performance/use-method-run-queue-and-saturation.md

Old value `artifacts: [kernel-log]`; new value `artifacts: [live]`.
Justification: dev/card-spec.md, `artifacts` row: `kernel-log` is kernel ring buffer text such as dmesg; `live` is output of commands run on a live host. Sysstat reports are output of sar/sadf run against sysstat data (ADR 0010 defines `live` for this). Note: `sar-read-a-saved-sysstat-data-file` reads a binary archive, so `live` is the nearest fit on the enum, not an exact match; a human may prefer another value, but no enum value names sysstat files.

The ipmi card was not touched. No card outside deck/cards/performance/ and the three named cards was edited by this lane.

## Checks
- tools/room before: nvme 586 tokens; debuginfo 694 tokens; sar 688 tokens (all under 700; debuginfo at 694 with 6 to spare).
- tools/room after: nvme 669; debuginfo 684; sar 690. All three within the 120 to 700 token rule.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `212 cards, 20 skills: 14 errors, 2 warnings`. The 14 errors are 13 "differs from its source card; run tools/build.py" stale generated copies (skills/*/references) plus `deck/index.jsonl: out of date; run tools/export.py`. Expected until the build/export lane. The 2 warnings (kernel-module-identity..., stuck-process-first-split...) are not in this lane's files.
- No validator error is attributed to the three edited cards or to the eight artifacts files.
- Other modified files in the working tree (sysrq, nfs-mountstats, sosreport) belong to other lanes and were not touched here.

STATUS: DONE
cost: in=90000 out=12000 (estimate)

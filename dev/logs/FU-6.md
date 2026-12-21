# FU-6: FU review of the artifacts batch (7 cards)

## Verdicts
- benchmark-method-baseline-repeat-and-tool-limits: approved
- ebpf-tracing-overhead-and-measure-before-use: approved
- sadf-export-formats-and-utc-timestamps: approved
- sar-cpu-run-queue-memory-and-swap-reports: approved
- sar-read-a-saved-sysstat-data-file: approved (with the known compromise noted below)
- sysstat-collection-restart-marks-and-retention: approved
- use-method-run-queue-and-saturation: approved

Each `git diff -U0` shows exactly one hunk, 1 insertion and 1 deletion: line 10 `artifacts: [kernel-log]` -> `artifacts: [live]`. No other character changed.

## Basis
Card-spec (`dev/card-spec.md`, `artifacts` row): `live` = output of commands run on a live host; `kernel-log` is reserved for kernel ring buffer text such as dmesg. ADR 0010 (`artifact-value-live`) is the source of the `live` value.

- benchmark-method-baseline-repeat-and-tool-limits: iperf3, stress-ng, sysbench and fio are run on a live host, and none reads kernel-log text. `live` fits.
- ebpf-tracing-overhead-and-measure-before-use: bpftrace and the bcc tools produce live command output. `live` fits.
- sadf-export-formats-and-utc-timestamps: sadf output is produced by commands run on a host. `live` fits.
- sar-cpu-run-queue-memory-and-swap-reports: sar reports are command output, run live or against sysstat data. `live` fits.
- sar-read-a-saved-sysstat-data-file: the card reads a saved binary sa file. `live` is only the nearest enum value, not an exact one. This is a known compromise, already logged by FU-3. The card does not work on kernel-log text, so `kernel-log` was wrong.
- sysstat-collection-restart-marks-and-retention: sar, sadc, sa1 and sa2 are live-host commands. `live` fits.
- use-method-run-queue-and-saturation: vmstat is live-host command output. `live` fits.

Scope: only these seven cards were judged. The other modified cards in `deck/cards/performance/` (nfs-mountstats..., sar-block-device-paging...) are out of scope.

STATUS: DONE
cost: in=25000 out=1500 (estimate)

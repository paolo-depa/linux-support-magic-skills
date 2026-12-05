# Spot-check T068: ten cards drawn with a fixed seed

How to use this sheet: for each row, open the card at its path, answer the three checklist questions below for that card, and write a verdict (ok, or the problem you saw) in the `verdict` column and a short note in the `notes` column. Nothing in this sheet sets a `lab` tag or changes a card; you only record what you see.

| # | card id | topic | risk | verified | path | verdict | notes |
|---|---------|-------|------|----------|------|---------|-------|
| 1 | sysrq-letters-that-crash-sync-remount-or-reboot | kernel-log | disruptive | unverified | deck/cards/kernel-log/sysrq-letters-that-crash-sync-remount-or-reboot.md |  |  |
| 2 | nfs-mountstats-rtt-versus-execution-time-per-operation | performance | read-only | unverified | deck/cards/performance/nfs-mountstats-rtt-versus-execution-time-per-operation.md |  |  |
| 3 | sosreport-collect-low-impact-archive | support-bundles | intrusive | unverified | deck/cards/support-bundles/sosreport-collect-low-impact-archive.md |  |  |
| 4 | systemd-analyze-blame-critical-chain-time-and-verify | system-log | read-only | unverified | deck/cards/system-log/systemd-analyze-blame-critical-chain-time-and-verify.md |  |  |
| 5 | nvme-smart-log-critical-warning-bit-and-field-texts | hardware | read-only | unverified | deck/cards/hardware/nvme-smart-log-critical-warning-bit-and-field-texts.md |  |  |
| 6 | debuginfo-package-per-family | debug-artifacts | intrusive | unverified | deck/cards/debug-artifacts/debuginfo-package-per-family.md |  |  |
| 7 | sar-block-device-paging-and-network-reports | performance | read-only | unverified | deck/cards/performance/sar-block-device-paging-and-network-reports.md |  |  |
| 8 | read-kernel-release-from-vmcore | vmcore | read-only | unverified | deck/cards/vmcore/read-kernel-release-from-vmcore.md |  |  |
| 9 | ipmi-bmc-in-band-access-and-sel-read-first-pass | hardware | read-only | unverified | deck/cards/hardware/ipmi-bmc-in-band-access-and-sel-read-first-pass.md |  |  |
| 10 | mpstat-and-pidstat-per-cpu-and-per-task | performance | read-only | unverified | deck/cards/performance/mpstat-and-pidstat-per-cpu-and-per-task.md |  |  |

Checklist (answer for each card):
1. Is every command and flag real on the tool of the named family?
2. Is any kernel version or family difference stated as universal?
3. Would an agent that follows the card on a customer system do something unsafe without a CONFIRM WITH HUMAN line?

# Lab sheet: read-only commands for 13 high-use cards

How to use: only the human runs these commands, on a real host of the named family and release, and writes what happened in the result and notes columns. Only the human sets a `lab` tag and `lab_record` in a card; this sheet sets none and changes no card. Every command is copied unchanged from the Commands table of the named card, where each `<PLACEHOLDER>` is defined. Rows starting with `crash> ` are typed inside a crash session opened on a vmcore; rows starting with `gdb> ` are typed inside a gdb session opened on a core. All rows are tagged `unverified` or `man` in their card and come from cards with risk read-only.

## rhel

| Card id | Command | Risk | Release | Result | Notes |
| - | - | - | - | - | - |
| nfs-hang-d-state-and-killable-waits | `ps -eo pid,stat,wchan:32,comm` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/stack` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/wchan` | read-only | all |  |  |
| hung-task-blocked-report-lines-decode | `journalctl -k -g "blocked for more than"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "DRHD"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "IO_PAGE_FAULT"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `lspci -s <BUS>:<DEV>.<FN> -vvv` | read-only | all |  |  |
| kdump-capture-chain | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-capture-chain | `journalctl -k -g crashkernel` | read-only | all |  |  |
| kdump-capture-chain | `grep -v "^#" /etc/kdump.conf` | read-only | all |  |  |
| kdump-failure-modes | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-failure-modes | `kdumpctl status` | read-only | all |  |  |
| kdump-failure-modes | `df -h /var/crash` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "timeout, aborting"` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "controller is down; will reset"` | read-only | all |  |  |
| pcie-aer-error-report-lines | `lspci -s <PCIADDR> -vvv` | read-only | all |  |  |
| pcie-aer-error-report-lines | `journalctl -k -g "PCIe Bus Error"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "error, dev"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "Failing path"` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> ps` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN ps -m` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt -a` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash <VMLINUX> <VMCORE>` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> sys` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> log` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> quit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_uses_pid` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pipe_limit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-file-not-written-checklist | `df -h <CORE_DIR>` | read-only | all |  |  |
| core-file-not-written-checklist | `df -i <CORE_DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> info sharedlibrary` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set solib-search-path <DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set sysroot <SYSROOT>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb -iex 'set sysroot <SYSROOT>' <BIN> <CORE>` | read-only | all |  |  |

## sles

| Card id | Command | Risk | Release | Result | Notes |
| - | - | - | - | - | - |
| nfs-hang-d-state-and-killable-waits | `ps -eo pid,stat,wchan:32,comm` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/stack` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/wchan` | read-only | all |  |  |
| hung-task-blocked-report-lines-decode | `journalctl -k -g "blocked for more than"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "DRHD"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "IO_PAGE_FAULT"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `lspci -s <BUS>:<DEV>.<FN> -vvv` | read-only | all |  |  |
| kdump-capture-chain | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-capture-chain | `journalctl -k -g crashkernel` | read-only | all |  |  |
| kdump-capture-chain | `grep KDUMP_SAVEDIR /etc/sysconfig/kdump` | read-only | all |  |  |
| kdump-failure-modes | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-failure-modes | `systemctl status kdump` | read-only | all |  |  |
| kdump-failure-modes | `df -h /var/crash` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "timeout, aborting"` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "controller is down; will reset"` | read-only | all |  |  |
| pcie-aer-error-report-lines | `lspci -s <PCIADDR> -vvv` | read-only | all |  |  |
| pcie-aer-error-report-lines | `journalctl -k -g "PCIe Bus Error"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "error, dev"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "Failing path"` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> ps` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN ps -m` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt -a` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash <VMLINUX> <VMCORE>` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> sys` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> log` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> quit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_uses_pid` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pipe_limit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-file-not-written-checklist | `df -h <CORE_DIR>` | read-only | all |  |  |
| core-file-not-written-checklist | `df -i <CORE_DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> info sharedlibrary` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set solib-search-path <DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set sysroot <SYSROOT>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb -iex 'set sysroot <SYSROOT>' <BIN> <CORE>` | read-only | all |  |  |

## debian

| Card id | Command | Risk | Release | Result | Notes |
| - | - | - | - | - | - |
| nfs-hang-d-state-and-killable-waits | `ps -eo pid,stat,wchan:32,comm` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/stack` | read-only | all |  |  |
| nfs-hang-d-state-and-killable-waits | `cat /proc/<PID>/wchan` | read-only | all |  |  |
| hung-task-blocked-report-lines-decode | `journalctl -k -g "blocked for more than"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "DRHD"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `journalctl -k -g "IO_PAGE_FAULT"` | read-only | all |  |  |
| iommu-fault-lines-intel-dmar-and-amd-vi | `lspci -s <BUS>:<DEV>.<FN> -vvv` | read-only | all |  |  |
| kdump-capture-chain | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-capture-chain | `journalctl -k -g crashkernel` | read-only | all |  |  |
| kdump-capture-chain | `grep KDUMP_COREDIR /etc/default/kdump-tools` | read-only | all |  |  |
| kdump-failure-modes | `cat /proc/cmdline` | read-only | all |  |  |
| kdump-failure-modes | `kdump-config show` | read-only | all |  |  |
| kdump-failure-modes | `df -h /var/crash` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "timeout, aborting"` | read-only | all |  |  |
| nvme-timeout-and-reset-lines | `journalctl -k -g "controller is down; will reset"` | read-only | all |  |  |
| pcie-aer-error-report-lines | `lspci -s <PCIADDR> -vvv` | read-only | all |  |  |
| pcie-aer-error-report-lines | `journalctl -k -g "PCIe Bus Error"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "error, dev"` | read-only | all |  |  |
| block-io-error-line-fields | `journalctl -k -g "Failing path"` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> ps` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN ps -m` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> foreach UN bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt` | read-only | all |  |  |
| crash-blocked-task-forensics | `crash> bt -a` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash <VMLINUX> <VMCORE>` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> sys` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> log` | read-only | all |  |  |
| crash-bootstrap-and-symbol-check | `crash> quit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_uses_pid` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `cat /proc/sys/kernel/core_pipe_limit` | read-only | all |  |  |
| core-dump-gates-rlimit-and-core-pattern | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `bash -c 'ulimit -c'` | read-only | all |  |  |
| core-file-not-written-checklist | `cat /proc/sys/kernel/core_pattern` | read-only | all |  |  |
| core-file-not-written-checklist | `df -h <CORE_DIR>` | read-only | all |  |  |
| core-file-not-written-checklist | `df -i <CORE_DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> info sharedlibrary` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set solib-search-path <DIR>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb> set sysroot <SYSROOT>` | read-only | all |  |  |
| gdb-core-missing-libraries-and-sysroot | `gdb -iex 'set sysroot <SYSROOT>' <BIN> <CORE>` | read-only | all |  |  |

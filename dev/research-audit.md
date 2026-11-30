# Research audit (T017)

Scope: every file in `dev/research/` (67 topic files, 2 README files, 1 zip not opened). The input is unsourced notebook output. Use it as a list of leads, never as a source.

## How to read this

- Disposition: `PORT` = convert to cards with the listed fixes; `REWORK` = write the card from the primary source, keeping only the topic and the useful commands; `DROP` = outside the goal (post-mortem, reverse engineering, debug builds, evidence reading).
- Defect tags: `V1`-`V9` were checked against a primary source in this audit (list below). `S` marks a suspicion from experience that nobody has checked: the card writer must confirm it against the tool's man page or upstream documentation, or leave the claim out and tag the command `unverified`.
- Target is the backlog task that owns the cards. A fix applies at port time.

## Verified findings (V)

| ID | Finding | Source |
| - | - | - |
| V1 | Taint flag M is bit 4 (value 16), not bit 5. The table has bits 0 to 19 on a current kernel; enterprise kernels have fewer. The doc ships `tools/debugging/kernel-chktaint` for decoding. | docs.kernel.org/admin-guide/tainted-kernels.html |
| V2 | `task_struct.state` became `__state` (unsigned int) in v5.14; v5.13 still has `volatile long state`. | include/linux/sched.h at tags v5.13 and v5.14 |
| V3 | `mm_struct.mmap` (VMA list) is gone in v6.1, replaced by the maple tree `mm_mt`. v6.0 still has it. | include/linux/mm_types.h at tags v6.0 and v6.1 |
| V4 | drgn has no `prog.task_iterator()`. Real helpers: `for_each_task` and `find_task` (`drgn.helpers.linux.pid`), `task_state_to_char` and `get_task_state` (`drgn.helpers.linux.sched`), `list_for_each_entry(type, head, member)`, `hlist_for_each_entry`, `rbtree_inorder_for_each_entry`, `for_each_vma`, `mt_for_each`. | drgn.readthedocs.io helpers and user guide |
| V5 | In `/proc/net/softnet_stat` column 4 is always 0, and so is column 9 (was cpu_collision). Column 10 is received_rps, 11 is flow_limit_count. The research awk labels column 4 as CPUCollision, which is wrong. | net/core/net-procfs.c |
| V6 | `xfs_metadump -o` turns obfuscation off, so the research text "anonymized snapshot ... -o" is the opposite of the truth. The tool is only for unmounted or read-only mounted filesystems; a dirty log is not obfuscated. | xfs_metadump(8), xfsprogs |
| V7 | NFS mount option `intr` is ignored since kernel 2.6.25. | nfs(5) |
| V8 | `scripts/faddr2line` takes `<object> func+off/size` and needs DWARF. `scripts/decode_stacktrace.sh` takes `-r <release>` or `<vmlinux>`, and decodes a `Code:` line through `scripts/decodecode`. | kernel tree scripts |
| V9 | drgn CLI options `-k` (live kernel), `-c PATH` (core or vmcore), `-s` (symbols file) exist on current drgn. Older drgn may differ. | drgn/cli.py, user guide |

## Cross-cutting defects

| ID | Defect | Rule for the port |
| - | - | - |
| C1 | No file has a URL. | Cards may omit `sources`, but every claim must pass the man-check or a reviewer. |
| C2 | Most files give one distro's commands; Debian and SUSE gaps are the norm (an earlier scan found 65 of 68 files without a Debian or Ubuntu row, 55 without SUSE, 60 without RHEL). | Add rows per family or write `n/a: <reason>`. |
| C3 | Risk labels are understated: LOW is put on state-changing steps (ethtool -G, sysctl -w, rpcdebug, journald vacuum, fstab edits, crypto policy changes, lazy unmount, xfs_repair). | Any command that changes state gets `CONFIRM WITH HUMAN:` and `risk` above read-only. Most remediation sections are dropped. |
| C4 | Invented thresholds stated as fact: SMART RMA at 50 sectors, NVMe throttle at 75 C, blk Q2D 5 ms and D2C 20 ms, PSI avg10 above 10, 60 retired pages, 80 ns and 140 ns NUMA latency, strace 50x to 400x. | Drop, or write as "a rule of thumb" with the source; never universal. |
| C5 | Tool names and availability differ by family: BCC tools (`biolatency-bpfcc` on Debian), mcelog, ipmitool, drgn, pwru, Retis, dropwatch. | Per-family rows; the man-check proves availability; otherwise `unverified`. |
| C6 | Release traps are missing: RHEL 8 (kernel 4.18, `state` not `__state`, cgroup v1, PSI), SLES 16 (no wicked), RPM database backend per release, Debian awk is mawk (no `strtonum`). | State the release in the row or in `Pitfalls`. |
| C7 | Front matter fields (`module_id`, `agent_guidance`, `operational_risk_level`) are not card fields. `agent_guidance` is an instruction embedded in data. | Do not port them; map to card fields only. |
| C8 | Garbled math (03_04, 10_02) and a shell quoting bug (08_02). | Rewrite; do not copy. |
| C9 | The Xid table (10_01) is catalog-style. | Paraphrase a few codes from the vendor page, link it, no table. |
| C10 | Remediation tuning dominates; the corpus is about evidence reading. | Keep evidence capture and interpretation; keep a change step only when it helps reproduce or isolate, and flag it. |

## Per-file verdicts

| File | Disposition | Target | Defects and fixes |
| - | - | - | - |
| 00/01 consultative SOP | DROP | none | Agent workflow, conflicts with `AGENTS.md`; skills carry workflow. |
| 00/02 safety rules | REWORK | T037 T106 T132 | Keep three claims as Pitfalls after checking: ptrace cost (C4, S: attach halts only the traced thread unless `-f`), drop_caches 2 versus 3 (S), kill of D state (S: NFS waits are killable on modern kernels, which V7 points to, so "never kill -9" looks wrong for NFS; confirm). |
| 00/03 routing matrix | DROP | T077 | Not a card; use the symptoms as seeds for retrieval questions. |
| 00/README | DROP | none | Framework text. |
| 01/01 NIC rings | PORT | T130 | Keep `ip -s -s link`, `ethtool -S` and `-g`. S: counter names are driver specific. S: `ethtool -G` may reset the link; mark intrusive. S: SLES 16 uses NetworkManager, so the `ETHTOOL_OPTIONS` wicked advice is SLES 15 only. |
| 01/02 softnet | PORT | T130 | V5: fix columns. The awk line uses `strtonum`, which mawk (the Debian default awk) lacks; write the decode so it works without it, or name gawk as a requirement. Sysctl changes are intrusive. |
| 01/03 conntrack | PORT | T130 | S: "320 bytes per entry" and `buckets = max / 4` are unsupported; drop or check. `nf_conntrack_buckets` is read-only through sysctl; S: `hashsize` write only in the initial netns. `conntrack -S` needs conntrack-tools. |
| 01/04 rp_filter | PORT | T130 | `max(all, dev)` rule: S, check the kernel doc. Turning on `log_martians` is a state change. Loose mode is a policy change, not LOW. |
| 01/05 PMTU | PORT | T130 | Remove `TcpExtTCPRcvCollapsed` (memory pressure, not PMTU). `tcp_mtu_probing`, `tcp_base_mss` and `-M do -s 1472` need a check. iptables on RHEL 9 and 10 is the nft backend: say so. |
| 01/06 dropwatch, pwru, Retis | REWORK | T130 | S: `kfree_skb_reason` since 5.17, enum names by version, RHEL 8 (4.18) has none. S: pwru and Retis are not in the enterprise repos; tag `unverified`. S: symbol-to-cause mappings are guesses; remove. |
| 02/01 MCE, APEI | PORT | T051 | Vendor-specific eMCA2 terms: S. `mcelog` is gone from newer releases: S, check per family; rasdaemon is the path. |
| 02/02 ECC, EDAC | REWORK | T051 | S: "UCNA" is not a fatal class (it means uncorrected, no action required); the severity list is wrong. `ras-mc-ctl` flags: man-check. Kernel messages: take from kernel docs. |
| 02/03 PCIe AER | PORT | T051 | S: causes for each error class are over-claimed; keep names and what the log line looks like. `lspci -vvv` per device is fine. |
| 02/04 BMC, SEL | PORT | T142 | `ipmitool` availability per release: S. Keep `sel elist`, `sdr elist`, `mc info`. |
| 02/05 SMART | REWORK | T142 | C4: remove RMA thresholds. Keep attribute meaning and the SAS grown-defect list. |
| 02/06 NVMe SMART | PORT | T142 | Bit meanings of `critical_warning`: check NVMe base spec. C4: remove the 75 C line. |
| 02/07 SES, LEDs | REWORK | T142 | LED control changes state; keep read pages `es` and `ed`, mark LED rows intrusive. |
| 02/08 blk-mq, btt | REWORK | T131 | C4 thresholds; tuning of `nr_requests` and `rq_affinity` is a state change. Keep blktrace and btt reading. |
| 02/09 multipath marginal | REWORK | T131 | S: the `san_path_err_*` and `marginal_path_*` families and `enable_foreign "nvme"` do not belong together in one config; check multipath.conf(5). S: "without dropping I/O" claim. |
| 02/10 NVMe-oF ANA | REWORK | T131 | S: default of `nvme_core.multipath` differs by release (RHEL 8). Lowering `ctrl_loss_tmo` can remove the device: intrusive. |
| 02/11 XFS metadump | REWORK | T131 | V6. `xfs_info` does not show a shutdown state: remove that command; read the kernel log instead. "Read-only mode" is wrong: a shut down XFS fails I/O. `umount -l` before `xfs_repair` is unsafe. |
| 03/01 corosync token | REWORK | T133 | S: `token` default, "75 percent" log rule, and whether `corosync-cfgtool -R` applies totem changes; check corosync.conf(5). Example 30000 ms is an extreme value. |
| 03/02 quorum, qdevice | REWORK | T133 | S: `pcs` is not the SUSE tool (`crm`); the "RHEL/SLES" row is wrong. |
| 03/03 STONITH loops | REWORK | T133 | S: `pcmk_delay_max` is a fence device attribute, not a cluster property. Disabling services at boot is a state change. |
| 03/04 SBD | REWORK | T133 | C8: garbled equations. Rewrite the timing rules from the SBD man page; the file's `SBD_DELAY_START` rule is unverified. |
| 03/05 DLM | REWORK | T133 | `stonith_admin --confirm` can corrupt shared storage if the node is alive: disruptive, must say so. |
| 04/01 bpftrace | REWORK | T103 | "Zero overhead" is false for kprobes. Add lockdown and Secure Boot limits and per-family availability. One-liners must be run on a lab host before `lab`; the man-check cannot check them. |
| 04/02 BCC | REWORK | T103 | S: `biolatency -D` is per disk (separate read and write is `-F`). Tool paths differ by family (C5). |
| 04/03 NUMA, c2c | REWORK | T101 | C4: latency figures. False sharing is not socket-specific. `numactl` start-up is a launch, not a diagnostic. |
| 04/04 PSI | REWORK | T101 | S: RHEL 8 (4.18) has PSI off unless enabled at boot; cgroup v1 there has no `cpu.stat` path as shown. C4 threshold. |
| 04/05 strace risk | REWORK | T106 T037 | S: `strace -p` attaches to one thread; `-f` for all. C4: 50x to 400x. Output reading belongs in T037. |
| 05/01 taint | REWORK | T025 T124 | V1. Replace the four-flag list by the kernel's own table paraphrased; note the bit count depends on the kernel. Support-state claims (SLA effect) go to T124 and need a vendor source. |
| 05/02 kdump, vmcoreinfo | REWORK | T020 | S: `readelf -n ... VMCOREINFO` may print hex, not text; test or drop. `crashkernel` and `kdumpctl` per family: add rows. |
| 05/03 crash | REWORK | T022 T023 | The `vmlinux` path is SLES style only: add the RHEL and Debian paths. Keep `log`, `bt`, `bt -a`, `foreach UN ps -m`, `struct`. |
| 05/04 drgn | REWORK | T024 | V2 V4 V9. Both snippets contain errors (`task_iterator`, `task.state`, an unused import). |
| 05/05 sysrq | REWORK | T050 | `echo c` crashes the host; `s`, `u`, `b` change state. Per-letter semantics: check sysrq documentation. |
| 06/01 critical-chain | PORT | T120 | Clean. Add `systemd-analyze` availability per release. |
| 06/02 emergency, fstab | PORT | T120 | Fine mechanism. The fstab edit is intrusive; add that `nofail` turns the mount from required to wanted. |
| 06/03 journald corruption | REWORK | T052 | `--verify` only checks; `--vacuum-*` deletes data, labelled LOW. journald renames corrupt files itself: say what the user sees. |
| 06/04 journald limits | PORT | T052 | Defaults: check journald.conf(5). Per-unit `LogRateLimit*` is missing. |
| 07/01 package locks | REWORK | T122 | Kills the process behind `zypp.pid` and deletes the lock: unsafe, drop. Keep "who holds the lock" for the three tools. |
| 07/02 rpm sqlite | REWORK | T122 | S: SLES 15 does not use SQLite (rpm 4.14); the title is wrong for it. |
| 07/03 solver conflicts | REWORK | T122 | S: `zypper verify` can change packages; the file says it cannot. `dnf history rollback` is risky; Debian row missing. |
| 07/04 livepatch | REWORK | T122 | S: `zypper lifecycle` is about support dates, not livepatch state. Find the real SUSE and Debian checks in documentation. |
| 08/01 SELinux AVC | PORT | T121 | `semodule -DB` is a state change; keep with CONFIRM and the reversal step. Not applicable on SLES by default. |
| 08/02 AppArmor | PORT | T121 | C8 quoting bug. `aa-complain` is a state change. AppArmor is also the Debian default: fix the family text. |
| 08/03 kauditd backlog | REWORK | T121 | S: the stall comes from a full queue and the backlog wait time, not from `-f 1`. The default failure mode is not 2. |
| 08/04 SSSD | REWORK | T121 | S: `enumerate` already defaults to false; example values equal defaults. `sssctl cache-remove` affects offline logins: intrusive. |
| 09/01 chrony | PORT | T123 | Debian family default is systemd-timesyncd: add. `makestep` and `hwclock` change state. |
| 09/02 glibc DNS | PORT | T123 | `resolv.conf` is often managed by another service: edits are overwritten. |
| 09/03 resolved | PORT | T123 | S: not the default on RHEL or SLES; applies mostly to Ubuntu and optional Debian. |
| 09/04 crypto policies | REWORK | T123 | S: `update-crypto-policies` is a RHEL tool; SUSE and Debian need their own rows or `n/a`. Setting LEGACY system-wide is a security downgrade, not a MEDIUM tweak. |
| 10/01 Xid catalog | REWORK | T140 | C9. S: the meaning of Xid 62 and the `--gpu-reset` advice (already logged in `AUDIT.md`). |
| 10/02 HBM retirement | DROP | T140 | RMA thresholds unsourced (C4) and LaTeX in text; keep only the `nvidia-smi -q -d PAGE_RETIREMENT` evidence command inside T140. |
| 10/03 DCGM | REWORK | T140 | S: `dcgmi diag -r 3` runs a stress workload; intrusive, not "non-invasive". |
| 10/04 InfiniBand | PORT | T140 | Counter unit and tools: man-check. |
| 10/05 RoCE | PORT | T140 | Counter names are vendor specific. |
| 10/06 IOMMU | PORT | T051 T140 | Fine as log decode; check message formats per kernel. |
| 10/07 CXL | REWORK | T140 | S: `lspci -d ::0500` likely wrong (CXL memory class is 0502). |
| 11/01 SunRPC D state | REWORK | T106 T054 | S: "kill -9 cannot work" contradicts V7 (confirm which waits are killable). `rpcdebug` floods the log: intrusive; kernel tracepoints may be better (S). The `ps` regex needs a test. |
| 11/02 ESTALE | REWORK | T132 | S: file handle size and "drop_caches 2 fixes it" claims. `lsof +D` on NFS can hang; avoid. |
| 11/03 NFSv4 grace | PORT | T132 | Error numbers: check RFC 7530. v4.1 uses different calls than SETCLIENTID. |
| 11/04 mountstats | REWORK | T132 | S: the RTT and execution-time interpretation is reversed. RTT includes the server's time; a high execution time with low RTT points to client-side queueing. Check nfs-utils mountstats documentation. |
| 11/05 mount options | REWORK | T132 | V7: `intr` is ignored; "hard,intr is the standard" is wrong as written. |
| 12/01 supportconfig | REWORK | T053 | S: `schealth` and the `-x fs,rpm` syntax look wrong; check supportconfig(8). |
| 12/02 Btrfs, snapper | REWORK | T131 | `btrfs quota disable`, snapshot deletion and balance all change state; flag. |
| 12/03 wicked | DROP | T070 | Live network repair; applies only to SLES 15. Recorded here as the T070 decision. |
| 12/04 zypper, livepatch | REWORK | T122 | S: `systemctl mask packagekit` changes the host; `zypper lifecycle` as above. |
| research/README | DROP | none | Index of the export. |

## Fix list for the cheaper tier

1. Do not copy any research front matter (C7).
2. Apply V1 to V9 as stated; each is checked.
3. For every row marked S, either confirm in the primary source and note it in the task log, or remove the claim and tag the command `unverified`.
4. Keep only read-only evidence commands plus change steps behind `CONFIRM WITH HUMAN:` (C3, C10).
5. Add family rows for every command (C2, C5, C6).
6. T024 and T025 are written by the strongest tier; their cards are the style reference for the rest.

## Zip file

`linux-enterprise-l3-kb-v4.zip` was not opened. It is presumed to be the original export. T082 removes it with the rest of `dev/research/` only on human approval.

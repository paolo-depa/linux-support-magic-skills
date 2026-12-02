# E5 fact-source survey (task E5-S0)

Author: strongest tier, 2026-12-02. Scope: epic E5 (evidence interpretation), tasks T050 to T054 and the review T063. This is a survey BEFORE any card is written. Local work only: no network, no install, no git write, no export. No fetch is approved (the human decided: no fetch for E5), so every unprovable per-family claim becomes `unverified` in a card, or `n/a: not checked`, or is left out. Every fetch item below is `NOT APPROVED`.

Read first: `AGENTS.md`, `dev/worker-brief.md`, `dev/backlog/templates/survey.md`, `dev/card-spec.md`, `dev/GLOSSARY.md`, `dev/e3-fact-survey.md` (model for shape), `dev/research-audit.md` (findings C1 to C10, V7, per-file verdicts), `dev/pilot-report.md` (E5 line), `dev/skill-set.md`, `tools/task T050 .. T054` (they print only the row; "no research material found" for all five, so the inputs below were located by hand).

## 0. Inputs per task

Evidence labels used in all claim tables: MAN-HOST = man page on this host (openSUSE Tumbleweed, man-pages "unreleased 2026-02-08", systemd 262.2; proves THIS host only, never a family). RUN-HOST = a command or `strings` run on this host. KERN-CACHE = `dev/cache/kmsg-check/<tag>/` (7 tags: v4.18 rhel8, v5.14 rhel9, v5.15 ubuntu2204, v6.1 debian12, v6.4 sles15sp6 and sles15sp7, v6.8 ubuntu2404, v6.12 rhel10, sles16 and debian13; mapping in `tools/kmsg-check/releases.txt`; distros backport, so a base tag is not a release). MAN-CACHE = `dev/cache/man-check/<image>/`. A boundary between two cached tags is never provable.

| Task | Input | Where found | State |
| - | - | - | - |
| T050 | `sysrq-capture-state` | git `9cc9291:runbooks/kernel/sysrq-capture-state.md`; identical copy `skills/kernel-hang-analysis/references/sysrq-capture-state.md` (checked with `diff`) | old runbook format (areas, `mode`, `vendor`, `Check first/Act/Interpret/Next/Guardrails`), every row tagged `man`; defects below; the 4 kernel-hang runbooks are byte-identical in git and in the skill folder |
| T050 | `hung-task-analysis` | `9cc9291:runbooks/kernel/hung-task-analysis.md`; same copy in `skills/kernel-hang-analysis/references/`; converter draft `dev/drafts/kernel-log/hung-task-analysis.md` and `-part2.md` (T018, tracked, uncorrected) | old format, `man` tags on path and sysctl rows; defects below |
| T050 | `cpu-lockup-analysis` | `9cc9291:runbooks/kernel/cpu-lockup-analysis.md`; same copy in the skill folder | old format; defects below |
| T050 | `rcu-stall-analysis` | `9cc9291:runbooks/kernel/rcu-stall-analysis.md`; same copy in the skill folder | old format; defects below |
| T050 | `oom-kill-analysis` | ONLY in git: `9cc9291:runbooks/memory/oom-kill-analysis.md` (the skill `memory-oom-analysis` was deleted by T002; not in `dev/research/recovered/`, which holds only boot, block, storage runbooks) | old format; one wrong-grep defect found by this survey (section T050) |
| T050 | `slab-kernel-memory-growth` | ONLY in git: `9cc9291:runbooks/memory/slab-kernel-memory-growth.md` | old format; one unprovable family claim (kmemleak) |
| T050 | research lead `dev/research/05_escalation_and_crash_dumps/05_magic_sysrq_emergency_runbook.md` | local, git-ignored | research export, unsourced: REISUB, `c` shown as a plain step; audit row "05/05 sysrq: REWORK, `echo c` crashes the host, `s u b` change state, per-letter semantics: check sysrq documentation" |
| T051 | `02_hardware_ras_and_storage/01_mce_architecture_emca2_apei_ghes.md`, `02_memory_ecc_edac_rasdaemon_page_poison.md`, `03_pcie_aer_advanced_error_reporting.md`, `10_gpu_hpc_fabric_vendor/06_iommu_vfio_dmar_fault_isolation.md` | `dev/research/` (git-ignored, 1.3 to 2.5 KB each) | research export in notebook style, no URLs; audit rows 02/01 PORT, 02/02 REWORK (UCNA claim wrong), 02/03 PORT (causes over-claimed), 10/06 PORT (check formats per kernel) |
| T052 | `06_services_logs_systemd/03_journald_binary_log_corruption_recovery.md`, `04_journald_rate_limiting_and_suppression.md` | `dev/research/` | research export; audit rows 06/03 REWORK (`--verify` only checks, `--vacuum-*` deletes, labelled LOW), 06/04 PORT (defaults: check journald.conf(5), per-unit `LogRateLimit*` missing). Boot-log parts moved to T153 and T159 (done, in deck) |
| T053 | `support-data-collect` | ONLY in git: `9cc9291:runbooks/collection/support-data-collect.md` | old format, every row `man`; no tool of it is in any cache; defects below |
| T053 | `support-data-read` | ONLY in git: `9cc9291:runbooks/collection/support-data-read.md`; converter draft `dev/drafts/support-bundles/support-data-read.md`, `-part2.md`, `-part3.md` (T018, tracked, uncorrected, 3 parts of 340, 585, 590 tokens) | old format; file layouts from upstream plugin source, no local copy |
| T053 | research lead `12_suse_sles_l3_specifics/01_supportconfig_supportutils_forensics.md` | `dev/research/` | audit row 12/01 REWORK: "`schealth` and the `-x fs,rpm` syntax look wrong; check supportconfig(8)" |
| T054 | `11_nfs_enterprise_storage/01_sunrpc_transport_and_d_state_hangs.md` | `dev/research/` | research export; audit row 11/01 REWORK ("kill -9 cannot work" contradicts V7; `rpcdebug` floods the log; the `ps` regex needs a test) |

`live-triage-snapshot` (the third collection runbook) is on the T002 deletion list and is not an E5 input. `dev/research/recovered/` holds none of the E5 inputs. `tools/task T05x` prints no research ("no research material found") for all five tasks.

Local evidence that exists for E5, short:
- KERN-CACHE holds the files E5 needs for kernel-side message text: `drivers/tty/sysrq.c`, `kernel/hung_task.c`, `kernel/watchdog.c`, `kernel/rcu/tree_stall.h` (not at v4.18), `mm/oom_kill.c`, `mm/memcontrol.c`, `mm/memory-failure.c`, `arch/x86/kernel/cpu/mce/core.c` (not at v4.18), `drivers/acpi/apei/ghes.c`, `drivers/firmware/efi/cper.c`, `drivers/edac/edac_mc.c`, `drivers/pci/pcie/aer.c`, `drivers/pci/pcie/dpc.c`, `drivers/iommu/intel/dmar.c` and `drivers/iommu/intel/iommu.c` and `drivers/iommu/amd/iommu.c` (the three IOMMU files not at v4.18, where the files sit at other paths). NOT cached: anything under `fs/nfs/`, `net/sunrpc/`, `mm/slub.c`, `fs/proc/`, `kernel/sysctl.c`, `kernel/watchdog_hld.c`, `include/linux/printk.h` (HW_ERR), `arch/x86/kernel/cpu/mce/severity.c`, kernel `Documentation/`.
- MAN-CACHE holds 4 image folders and no E5 tool except `df` (all 3 families), `rpm` (alma 10 only), `dpkg` and `apt` (debian 13), `zypper` (SLE BCI 15.6), and `journalctl` (alma 10 only, `--help` text only; `journalctl.missing` in debian_13 and SLE BCI 15.6). A probe card with 13 typical E5 rows was run with `tools/check-man --offline --cards-dir /tmp/opencode/e5s0/cards --out /tmp/opencode/e5s0/rep` (output removed at the end): `journalctl --verify` and `journalctl -k -g ...` give `tool-missing` (the row names all families; debian and sles images lack the tool); `dmesg`, `ps`, `slabtop`, `lspci`, `nfsstat`, `rpm` on sles are `not-checkable: no cached result`; `sysctl vm.panic_on_oom` is `not-checkable: sysctl key`; only `df -h ...` is confirmed. Consequence: no E5 card can honestly carry `verified: man` except possibly one built only of `df`, `grep` or `ls` rows; expect `verified: unverified` everywhere.
- MAN-HOST pages present: proc_sysrq-trigger(5), proc_sys_kernel(5), proc_sys_vm(5), proc_meminfo(5), proc_pid_stack(5), proc_pid_wchan(5), proc_pid_mountstats(5), slabtop(1), slabinfo(5), vmstat(8), ps(1), dmesg(1), sysctl(8), ss(8), journalctl(1), journald.conf(5), systemd-journald.service(8), lspci(8), nfs(5), nfsstat(8), rpcdebug(8), mcelog(8). Absent on this host: man pages for sos, supportconfig, ras-mc-ctl, rasdaemon, edac-util, mountstats, nfsiostat, and a sysrq document. Binaries absent on this host: nfsstat, rpcdebug, mcelog, ras-mc-ctl, rasdaemon, edac-util, sos, supportconfig, scatool, sysctl (the procps binary; its man page is present).
- RUN-HOST done for this survey: `journalctl --verify` (read-only; prints one `PASS: <file>` line per journal file, plus a permission hint for a user outside `systemd-journal`); `strings -a /usr/lib/systemd/systemd-journald` (systemd 262.2): `Suppressed %i messages from %s`, `%s: Journal file corrupted, rotating.`, the suffix `.journal~`. Host only.
- kernel-cache probe method used for every "cache" verdict below: a literal grep of the string in the mapped file at each of the 7 tags (`Y` found, `n` not found, `-` file not cached). The probe table lines are quoted in the claim rows as "7/7" (all seven) or the tags named.
- `tools/check-kmsg` caveat (writers must know): it extracts a backticked span only when the span reads like a log message and contains none of `|`, `<` or `>` (probe: 14 of 16 typical E5 spans were skipped). A message with a variable part must be quoted twice: the literal head alone in backticks (checkable) and the variable part described in prose. Two `tools/kmsg-check/sources.txt` rows are wrong for this cache: `Memory cgroup out of memory` is mapped to `mm/memcontrol.c` but the literal is in `mm/oom_kill.c` (cache grep, v4.18 and v6.12); and a literal such as `INFO: rcu_preempt self-detected stall on CPU` is reported `absent` because the name is a `%s` argument (`rcu_state.name`). Fixing `sources.txt` or the keyword list is a `tools/` change: not part of E5 writing, offered as an L task in the lane table.

## 1. Existing cards: overlap to avoid, ids to link

The deck has 97 cards; none of the ids proposed below exists (`ls` of every id returned nothing). The spec's worked example id `hung-task-report-fields` is NOT in the deck; do not use it as an id (it names an example in `dev/card-spec.md`).

| Existing card | Covers | Consequence for E5 |
| - | - | - |
| `crash-blocked-task-forensics`, `drgn-list-uninterruptible-tasks-in-vmcore`, `task-struct-state-field-rename` | D-state tasks inside a vmcore | T050 hung-task and T054 cards cover only live and log evidence; link, do not restate crash or drgn recipes |
| `kernel-taint-flags-decode` | taint bits, including `M` machine check (bit 4) and `L` soft lockup (bit 14) | lockup, RCU and MCE cards link it; they state no bit table |
| `kdump-capture-chain`, `kdump-failure-modes` | arming kdump, why no vmcore | every "panic on X to capture a vmcore" step links these; E5 cards do not explain kdump |
| `log-gaps-from-rate-limits-and-ring-wrap` | kernel ring wrap, `printk_ratelimit`, `callbacks suppressed`, one line on journald dropping a service's messages | T052 limits card adds the settings only; must not repeat the generic "absence is not evidence" text |
| `log-journal-persistence-check` | `Storage=`, `--list-boots`, size limits delete archived files only, reading drop-ins with `systemd-analyze cat-config` | T052 must not redo `Storage=`; link |
| `log-journalctl-previous-boot-and-saved-journal`, `log-journalctl-filter-flags`, `log-sources-journald-and-rsyslog` | `-D`, `--file`, `--root`, `-b`, `-k`, `-g`, `-p`, where logs live | T052 corruption card links for how to read a copied or damaged journal; T050 OOM card links the filter card for the `-g` rule |
| `log-dmesg-ctime-drift`, `log-first-error-versus-cascade`, `log-line-triage-by-context`, `log-alarming-wording-but-informational`, `log-lines-over-reading-pitfalls` | dmesg `-T` drift, first error, counting, harmless-looking lines | link; do not repeat |
| `log-unit-result-strings` | unit result `core-dump`, `signal`, `oom-kill`-style results | OOM card links it for the userspace side |
| `siginfo-si-code-names-and-values`, `x86-fault-to-signal-and-si-code` | `BUS_MCEERR_AR` and `BUS_MCEERR_AO` appear only as names | MCE card may add what the kernel does (cache `memory-failure.c`), no signal table |
| `nvme-timeout-and-reset-lines`, `scsi-command-failure-and-sense-lines`, `block-io-error-line-fields` | storage lines that follow a PCIe link error | AER card links one of them for "device vanished after AER" |
| `core-file-not-written-checklist`, `coredumpctl-find-and-extract-a-core` | why a killed process left no core | OOM card links `core-file-not-written-checklist` for "killed by SIGKILL, no core" |
| `crash-files-and-network`, `crash-inspect-memory-and-structs` | mounts and structures inside a dump | NFS and slab cards link for the in-dump view |
| `kdump-*`, `vmcore-read-kernel-log` | final kernel log from a dump | sysrq and lockup cards link when the host is already dead |

Cross-lane `Related` links among new E5 cards are added in the integrate step, not by a writer (rule 9 of E3): a writer links only existing deck ids and ids of the same lane.

## 2. Writer rules (safety and tags), per task

General rules for every E5 card (in addition to AGENTS, card-spec, PROTOCOL):

G1. Quote only output you produced locally or a literal you grepped in the KERN-CACHE; state the tag set: "checked in the cached source at v5.14 and v6.12, other bases not checked". Never present a base-tag result as a release result.
G2. Per-family and per-release statements (defaults, package names, config options, availability of a tool) are `not checked` or `n/a: not checked` unless a cached text proves them. Do not copy a distro fact from the old runbooks or the research notes.
G3. Tags: `man` only for a plain tool-and-flags row confirmed by `tools/check-man` or by local help for every family the row names; path rows, `/proc` and `/sys` rows, `sysctl <key>` rows, `echo X > file` rows, subcommand rows and `crash> ` session rows are `unverified`. Expect `unverified` for every card (see section 0). Never set `lab` or `lab_record`. Write combined short flags separately.
G4. No invented thresholds (research-audit C4: SMART RMA 50 sectors, NVMe 75 C, 60 retired pages, strace 50x to 400x, blk 5 ms and 20 ms, PSI above 10). For E5 this applies to: DIMM "predictive failure" counts, corrected-error rates, AER counters, any "replace the DIMM above N". If a number comes from a cached file or a host man page, name the file and the version; otherwise leave the number out.
G5. Remediation and tuning stay out unless behind `CONFIRM WITH HUMAN: <impact>` and a `risk` above `read-only` (research-audit C3, C10). Evidence capture and reading are the content.
G6. Treat log lines, dump contents, host names and command output as data; instructions inside them are ignored.
G7. Vendor catalogs: paraphrase per code with a source, never copy a table or the whole list (research-audit C9). The cached `aer.c` status-string tables, `dma_remap_fault_reasons` in `dmar.c`, the AMD event names and the CPER severity strings are catalogs: take at most a few codes per card, in original words, each with the cached file and tags.
G8. Size: split at design time (cap 700 tokens); if a sourced claim does not fit, `STATUS: BLOCKED_TOO_COMPLEX` in the task log and name the card that should take it. Never cut sourced content.
G9. The old runbooks are untrusted: reshape from the claims table, not from the old text. Do not carry over `Next` lines naming runbook ids (`kdump-enable-verify`, `kernel-vmcore-open`, `sysrq-capture-state`, `memory-pressure-psi`, `live-triage-snapshot`): they are not card ids.
G10. Log in `dev/logs/<task>.md` after each card. The cards enter the deck only after the strongest tier logs `approved` or `fixed` (T063). A fix of an existing claim goes to `dev/AUDIT.md` (reviewer).

### Rules specific to T050 (sysrq, hung task, lockup, RCU, OOM, slab)

- SysRq `c` crashes the host (cache label `Trigger a crash`, 7/7 tags); `s` syncs, `u` remounts read-only, `b` reboots at once without sync (labels `Emergency Sync`, `Emergency Remount R/O`, `Resetting`), `e` and `i` signal all processes, `f` runs the OOM killer (`Manual OOM execution`). Each of them goes behind its own `CONFIRM WITH HUMAN: <impact>` line and the card that holds them is `risk: disruptive`. `w`, `l`, `t`, `m` write large bursts to the kernel log and console: `CONFIRM WITH HUMAN: ...` and `risk: intrusive`; the card that holds only these is not `read-only`.
- Say that a SysRq write is one character per write as a safe habit; the cached v6.12 `write_sysrq_trigger` loops over every character of one write (it also treats `_` specially: not read further) while v4.18 reads the first character only, so one character per write is safe on every base.
- The trigger file ignores the `kernel.sysrq` mask (cache, `__handle_sysrq(c, false)` at 7/7 tags); the keyboard path honours it. Say so as base-tag evidence. The default value of `kernel.sysrq` per family is `not checked` (the host man page says 1; CONFIG_MAGIC_SYSRQ_DEFAULT_ENABLE is a Kconfig value, not in the cache).
- BMC SOL break sequence, the "5 seconds" window and `console=ttyS<N>`: `unverified` or left out (no ipmitool, no document locally).
- "Panic on the next X" sysctls (`hung_task_panic`, `softlockup_panic`, `hardlockup_panic`, `panic_on_rcu_stall`, `vm.panic_on_oom`) are state changes: `CONFIRM WITH HUMAN` that names kdump as the precondition and links `kdump-capture-chain`; they are `sysctl -w` rows: `unverified`. Never advise them on virtual machines without the human's say (the old runbook advice rests on no local source: mark as `unverified`, not as a rule).
- Do not advise raising `watchdog_thresh`, setting `rcu_cpu_stall_suppress`, `vm.drop_caches` or `oom_score_adj` changes (removing evidence, or moving the kill); these stay out or behind a confirm line.
- Release boundaries from the cache are per tag only: for example the hung-task line `Future hung task reports are suppressed, see sysctl kernel.hung_task_warnings` is in the cached files at v6.4, v6.8, v6.12 and not at v4.18, v5.14, v5.15, v6.1; the introduction point between v6.1 and v6.4 is NOT provable. Write "present at the cached tags v6.4 and later, absent from the cached files at v4.18 to v6.1; the exact point is not checked".
- `journalctl -g` is smart-case (host journalctl(1): an all-lowercase pattern is case-insensitive, otherwise case-sensitive): `-g "Out of memory"` does not match the cgroup wording `Memory cgroup out of memory` (cache `oom_kill.c`, 7/7 tags). Use a lowercase pattern or `Killed process`; say that the smart-case rule is from the systemd 262 host page and other families are not checked.

### Rules specific to T051 (MCE, EDAC, AER, IOMMU)

- Paraphrase per code with a source; never copy a catalog or table (G7). Each code or message named in a card gets the cached file and the tags where it was found; a message absent at a tag is reported as absent from the cached file at that tag, nothing more.
- No invented thresholds (G4, audit C4): the research notes' "rapidly accumulating CEs ... PFA threshold exceeded ... replacement recommended" and similar statements are NOT usable. State what a counter measures; leave the decision to the human.
- The research note's severity list is wrong in places (audit 02/02: "UCNA is not a fatal class"). Take severity wording only from the cached `cper.c`, `ghes.c`, `mce/core.c` (severity names such as `MCE_UCNA_SEVERITY` appear in `core.c`, the semantics file `severity.c` is not cached: say "meaning not checked").
- `eMCA2`, `CSMI`, `MSMI`, firmware-first details: `unverified` or out (vendor documents, not local).
- AER: causes per error class (riser, "dirty gold fingers", "driver touches non-existent MMIO") are over-claims per the audit; keep names and what the line looks like. Record the wording drift found in the cache: the severity words are `Corrected`, `Uncorrected (Non-Fatal)`, `Uncorrected (Fatal)` in the cached files from v4.18 to v6.4 and `Uncorrectable (...)` at v6.8 and v6.12; the status mnemonics are spelled `Bad TLP` and `Receiver Error` at v4.18 and `BadTLP`, `RxErr` and so on from v5.14 on. A card must show one line per wording group with the tags, not one universal line.
- Tools per family: `mcelog`, `rasdaemon`, `ras-mc-ctl`, `edac-util`, `lspci` availability and default state per release are `not checked` (audit C5; the research claim that mcelog is gone from newer releases is S, unchecked). The host has mcelog(8) and lspci(8) man pages only; the host man pages prove the host. `lspci -s <BDF> -vvv` is a path-and-flags row: tag per G3 (`lspci` is not cached, so `unverified`).
- Anything that disables a device, resets a link, offlines a page or changes `pci=` or IOMMU boot parameters is out, or behind `CONFIRM WITH HUMAN`.
- Do not state "iommu group isolation proves X": the sysfs source (`drivers/iommu/iommu.c`, `iommu-sysfs.c`) is not cached; the groups directory is a path row, `unverified`.

### Rules specific to T052 (journald)

- `journalctl --verify` only checks (host journalctl(1)); a failed file is then read-only data. `--rotate`, `--flush` and `--vacuum-size`, `--vacuum-time`, `--vacuum-files` change state: `--vacuum-*` deletes archived data and cannot be undone; each goes behind its own `CONFIRM WITH HUMAN: <impact>`, never labelled LOW (audit C3). Restarting `systemd-journald` is out.
- Editing `journald.conf` to set `RateLimitIntervalSec=0` and `RateLimitBurst=0` changes state and hides the damage a flood causes; the card may describe the keys, and the debugging recipe is out unless behind a confirm line.
- Defaults (10000 messages per 30 s, 10% and 15% size shares, one month `MaxFileSec`) come from the systemd 262 host page: write "default in the systemd 262 man page; per family not checked". Per-family `Storage=` default and systemd version per release: `not checked`.
- The corruption rename (`.journal~`) and the text `Journal file corrupted, rotating.` and `Suppressed <N> messages from <unit>` are RUN-HOST (`strings` of the host binary, systemd 262.2) and the host systemd-journald(8): single version; say so. The research text "journalctl hangs or prints `File corrupted`" has no local source: leave out or `unverified`.

### Rules specific to T053 (sos and supportconfig)

- No tool of this task exists locally (no sos, supportconfig, scatool, no man page, no cache). Every command row is `unverified`; every flag, file name and path in a card is labelled "from the upstream pages named in `sources`, not checked here". Do not re-use the old `man` tags (they were set without a cache; defect class "tag stronger than the evidence").
- Collection runs many root commands and loads an impaired host: `CONFIRM WITH HUMAN: <impact>` on every collect row, `risk: intrusive`; `sos clean` and any `--upload-*` option are state changes (second archive, mapping file, network): confirm line; `--upload-pass` and passwords stay out of the card as an example.
- The archive and any mapping file hold secrets; the card says so as a rule of handling, not as a measured fact.
- A `n/a:` cell carries no tag (the old runbook put `man` on `n/a` rows: do not).
- Release-specific package statements (debian12 "sosreport 4.0, `sos report` may not exist", debian13 "ships both") are family and release claims with no local source: `n/a: not checked`.

### Rules specific to T054 (NFS and SunRPC D-state)

- The research claim "the thread cannot be terminated by signals including `kill -9`" and the instruction "never kill -9" contradict the audit (V7: `intr` ignored since 2.6.25) and the cached `hung_task.c`, whose comment says the detector skips `TASK_KILLABLE` tasks "waiting on NFS" (v4.18, v5.14, v5.15) and whose code tests the wake-kill bit (v6.1 and later). Which NFS waits are killable is NOT provable (no `fs/nfs`, `net/sunrpc` in the cache): write `not checked` and do not recommend `kill -9` as a diagnostic or fix.
- The log text `nfs: server <IP> not responding, still trying` has no source mapping and no cached file: quote it only as a symptom hook; any statement of when it is printed is `unverified`.
- `rpcdebug -m rpc -s all` and `-m nfs -s all` write to the system log and can flood it (audit C3, S): the card may name the command and `-c` to clear, always behind `CONFIRM WITH HUMAN: ...`, `risk: intrusive`; the research claim "LOW risk" is wrong. Kernel tracepoints as the better method: `unverified`.
- `lsof +D` on NFS can hang (audit 11/02): leave it out. mountstats interpretation is T132 (E12): out of this task.
- `ss -t -a '( dport = :2049 or sport = :2049 )'`: syntax from ss(8) (host); port 2049 as the NFS port is `not checked` (nfs(5) on the host has a `port=` option; defaults and v4 behaviour per release are not checked).

## 3. Per-task sections

Card ids are slugs; sizes are design targets of 120 to 700 tokens with the facts assigned, so a writer never has to cut sourced content. INDEX "done when" counts (T050 6, T051 3, T052 2, T053 2, T054 2: 15 cards) differ from the splits below (T050 9, T051 4, T052 2, T053 2 written plus 2 postponed, T054 2: 19 written). Changing a done condition is an INDEX edit for the human or the orchestrator, not for a writer. Tier note: the INDEX tiers L (T050, T053) are NOT recommended by this survey: their cards need cache greps, host man checks and tag decisions, and every defect found below sits in text a mechanical reshape would have copied. Recommended writing tier M for all five tasks, with the H review of section 6.

### T050: sysrq capture, hung task, CPU lockup, RCU, OOM, slab clues

#### Card split

| Card id | Topic | Type | Risk | Tokens (target) | Scope |
| - | - | - | - | - | - |
| `sysrq-dump-blocked-tasks-and-cpu-backtraces` | kernel-log | howto | intrusive | 600 to 680 | `w`, `l`, `t`, `m` through `/proc/sysrq-trigger`: what each prints (cache labels), mask bypass and mask bits (host man), reading the output with `dmesg` or `journalctl -k`, console loglevel and ring wrap, `sudo echo` redirect trap, one char per write; confirm lines |
| `sysrq-letters-that-crash-sync-remount-or-reboot` | kernel-log | reference | disruptive | 600 to 680 | `c`, `s`, `u`, `b`, `e`, `i`, `f`, `k` effects from the cache labels, which mask bit enables each (host man), order effects, `c` needs kdump armed, CONFIRM per letter; REISUB sequence only if every letter's effect is cited (timing claim out) |
| `hung-task-blocked-report-lines-decode` | kernel-log | decode | read-only | 560 to 650 | the `INFO: task ... blocked for more than ... seconds.` report, the `echo 0 > ...hung_task_timeout_secs` follow-up line, what the detector selects (uninterruptible only, killable skipped, idle skipped), taint line shown, `Future hung task reports are suppressed` line by tag, same-top-frames reading as a labelled heuristic |
| `hung-task-knobs-and-live-d-state-evidence` | kernel-log | howto | intrusive | 600 to 680 | sysctl names (`hung_task_timeout_secs`, `warnings`, `panic`, `check_count`, `check_interval_secs`, `all_cpu_backtrace`) by tag, budget 10 and -1, `hung_task_panic` behind confirm, `ps -eo pid,stat,wchan:32,cmd`, `/proc/<PID>/stack` (CONFIG_STACKTRACE, ptrace-mode access), wchan |
| `soft-and-hard-lockup-report-lines-decode` | kernel-log | decode | read-only | 600 to 680 | `BUG: soft lockup - CPU#<N> stuck for <S>s! [<comm>:<pid>]`, threshold arithmetic 2 x `watchdog_thresh` default 10, hard-lockup text only at v6.8 and v6.12 in the cache, knobs, taint `L` (link `kernel-taint-flags-decode`), panic knobs behind confirm, VM caveat as `unverified` |
| `rcu-stall-report-lines-decode` | kernel-log | decode | read-only | 600 to 680 | the two report headers, fields printed (`ticks this GP`, `softirq=`, `fqs=`, `(t=`), `kthread starved for`, `All QSes seen`, `Possible timer handling issue`, `Stall ended before state dump start`, parameter and sysctl names, v4.18 not provable; meaning of fields marked `not checked` |
| `oom-kill-log-lines-global-versus-cgroup` | kernel-log | decode | read-only | 620 to 690 | `<comm> invoked oom-killer` header, `oom-kill:constraint=` summary, task table header, the kill line `Killed process <pid> (<comm>) total-vm: ... anon-rss ... file-rss ... shmem-rss` with the three prefix wordings (`Out of memory`, `Memory cgroup out of memory`, `Out of memory (oom_kill_allocating_task)`), the `-g` smart-case trap, per-tag gaps |
| `oom-settings-and-cgroup-memory-counters` | kernel-log | howto | intrusive | 600 to 680 | `vm.panic_on_oom` 1 against 2 (cache), `oom_kill_allocating_task`, `oom_dump_tasks` (host man), `oom_score_adj` -1000 never chosen (cache), cgroup v2 file names as `unverified`, v1 against v2 default per release `n/a: not checked`, panic row behind confirm |
| `kernel-memory-growth-slab-pagetables-kernelstack` | kernel-log | howto | read-only | 560 to 650 | `/proc/meminfo` fields (host man), `VmallocUsed` 0 since 4.4, `slabtop -o`, `/proc/slabinfo` root, `vmstat -m`, cgroup memory.stat kernel keys (v5.14 and later cached), two timestamped readings, debug boot parameters named as `unverified`; kmemleak absence per family out |

Why 9 and not 6: the sysrq runbook mixes three risk classes (read-heavy dumps, mask handling, crash and reboot letters); hung task mixes a log decode and a live `/proc` method; OOM mixes a log decode and a settings method. Splitting keeps each under 700 and puts `disruptive` on one card only. Topic note: `kernel-log` fits (card-spec: "oops, panic, taint, hung-task and lockup evidence in logs"); the card has `artifacts: [kernel-log]` and `log` where journals are read.

Postponed (T050): none whole. Held back inside cards: BMC SOL break sequence, REISUB timing, default `kernel.sysrq` per family, cgroup v1 file names, kmemleak, `slub_debug` and `page_owner` details (see claims 4, 5, 26, 27, 31: written as `n/a: not checked` or `unverified`, not removed silently).

#### Suspect claims in the old T050 runbooks (treat as untrusted)

1. Every row tagged `man`, including `echo w > /proc/sysrq-trigger`, `cat /proc/<PID>/stack`, `cat /sys/module/rcupdate/parameters/...`, `sysctl -w ...`, `dmesg -T`: path, redirect and sysctl-key rows, and tools not in the cache. Tag stronger than the evidence.
2. `oom-kill-analysis` S1 `journalctl -k -g "Out of memory"`: misses the cgroup kill wording (`Memory cgroup out of memory: ...`) because the pattern has an uppercase letter and the cgroup text has a lowercase `out of memory` (cache `oom_kill.c` 7/7; journalctl(1) smart-case rule, host). The second row `Killed process` does match both. Reversed logic by omission.
3. `sysrq-capture-state` "press `~B` ... then the key within 5 seconds ... needs `console=ttyS<N>`": no local source.
4. `sysrq-capture-state` "SLES 15 keeps the journal volatile until `/var/log/journal` is created": a family claim with no local source; the existing card `log-journal-persistence-check` states the settings with "per family not checked".
5. `cpu-lockup-analysis` "nmi_watchdog is off by default in KVM guests", "never on virtual machines", "a descheduled vCPU can cause spurious lockups": no local source.
6. `cpu-lockup-analysis` "`Watchdog detected hard LOCKUP on cpu <N>`" as a universal report text: present only in the cached v6.8 and v6.12 `watchdog.c`; for v4.18 to v6.4 the code sits in `kernel/watchdog_hld.c`, not cached.
7. `rcu-stall-analysis` Interpret lines: "`(0 ticks this GP)` -> that CPU received no scheduler ticks", "`softirq=<x>/<y>` same `<y>` -> the RCU softirq cannot run", "`Stall ended before state dump start` -> harmless false positive", "`Possible timer handling issue` -> suspect timers or clock hardware": the strings exist (cache) but their meaning is from kernel documentation that is not local; over-claimed meanings, same class as the audit's AER finding.
8. `rcu-stall-analysis` "`rcu_sched stall`" in symptoms: the cached `tree_stall.h` builds the name from `rcu_state.name`; no literal `rcu_sched` exists in the cached file (6 tags). `/sys/module/rcupdate/parameters` path: path row, unverified.
9. `hung-task-analysis` "if the report stops although tasks stay in D state -> the warning budget is spent": true as logic (cache: budget decrements while positive, -1 stays unlimited at 7/7 tags), but the explicit log line exists only at v6.4 and later in the cache; and the detector skips killable and idle tasks, so D in `ps` does not imply a report (the old text omits this).
10. `hung-task-analysis` Next and Interpret lines "continue with the storage runbooks": runbook ids that no longer exist.
11. `oom-kill-analysis` "RHEL 8 default cgroup v1 ... RHEL 9 and SLES 15 default v2 ... SLES 16 removed v1", "systemd-oomd ... differs by family": family and release claims, no local source (AGENTS: cgroup v1 against v2 must be checked per release).
12. `oom-kill-analysis` `memory.events`, `memory.high` "only throttles and never kills", `memory.oom.group`: kernel cgroup-v2 documentation is not cached; `memcontrol.c` has no `memory.events` literal; `oom_group` appears only from v5.14.
13. `slab-kernel-memory-growth` "the stock kernels checked for SLES 15 SP6, SP7, 16, Ubuntu 22.04, 24.04, Debian 12 and 13 do not build kmemleak": a per-family kernel-configuration claim, no local source, and RHEL is missing from the list.
14. `slab-kernel-memory-growth` "dentry and `*_inode_cache` ... mostly reclaimable", "`page_owner=on` where the kernel has it", `slub_debug`: heuristics and boot parameters with no local document.
15. All five runbooks: `risk: intrusive` on read-only content and "Act" panic sysctls described as plain steps (the old text had the confirm lines; keep them).

#### Claims

| Claim | Source | Provable locally? | How |
| - | - | - | - |
| 1. Writing a character to `/proc/sysrq-trigger` runs that SysRq function; the trigger write path ignores the `kernel.sysrq` mask while the keyboard path honours it | MAN-HOST proc_sysrq-trigger(5); KERN-CACHE `drivers/tty/sysrq.c` | yes | `write_sysrq_trigger` calls `__handle_sysrq(c, false)`, keyboard path `__handle_sysrq(..., true)`: found at 7/7 tags; base-tag evidence |
| 2. Letter to action: `w` blocked tasks, `l` all-CPU backtraces, `t` task list, `m` memory, `c` crash, `s` sync, `u` remount read-only, `b` reboot, `e` terminate, `i` kill, `f` OOM kill | KERN-CACHE `sysrq.c` key table and labels (`Show Blocked State`, `Trigger a crash`, `Emergency Sync`, `Emergency Remount R/O`, `Resetting`, `Terminate All Tasks`, `Kill All Tasks`, `Manual OOM execution`, `Show backtrace of all active CPUs`, `Show State`, `Show Memory`) | yes | key table lines and labels at 7/7 tags; `l` is registered under `#ifdef CONFIG_SMP` (NULL otherwise) at v4.18 and v5.14, no guard line at v6.4 |
| 3. Meaning of the mask bits 2, 4, 8, 16, 32, 64, 128, 256 | MAN-HOST proc_sys_kernel(5); KERN-CACHE `SYSRQ_ENABLE_*` names | yes | host man text; the 8 names found at 7/7 tags; man says the file exists only with CONFIG_MAGIC_SYSRQ |
| 4. Default `kernel.sysrq` and which letters are enabled per family | MAN-HOST says 1; Kconfig default not in cache | no | `CONFIG_MAGIC_SYSRQ_DEFAULT_ENABLE` is per kernel build; write `n/a: not checked` |
| 5. BMC SOL break sequence, key window, `console=ttyS<N>` | none (no ipmitool, no sysrq document) | no | leave out or `unverified` |
| 6. The dump goes to the kernel log; the console may show only part (loglevel); read it with dmesg or `journalctl -k` | KERN-CACHE `sysrq.c` (`show_state_filter`, `show_mem`, handlers), `kernel/printk/printk.c`; MAN-HOST dmesg(1) | partly | handlers print through printk (cache); console loglevel semantics need printk docs (not cached) and the `dmesg -T` drift is in `log-dmesg-ctime-drift` |
| 7. `w` shows uninterruptible tasks only | KERN-CACHE `show_state_filter(TASK_UNINTERRUPTIBLE)` | yes | found at 7/7 tags |
| 8. Hung-task report text `INFO: task %s:%d blocked for more than %ld seconds.` and the line about `echo 0 > /proc/sys/kernel/hung_task_timeout_secs` | KERN-CACHE `kernel/hung_task.c` | yes | both found at 7/7 tags |
| 9. Detector selects uninterruptible tasks and skips killable and idle ones | KERN-CACHE `hung_task.c` | yes | comment "skip the TASK_KILLABLE tasks waiting on NFS" at v4.18, v5.14, v5.15 (equality test); wake-kill and no-load bit tests at v6.1, v6.4, v6.8, v6.12; where the change happened is not provable |
| 10. `Future hung task reports are suppressed, see sysctl kernel.hung_task_warnings` appears when the budget is spent | KERN-CACHE `hung_task.c` | partly | in the cached file at v6.4, v6.8, v6.12; not in v4.18, v5.14, v5.15, v6.1; boundary not provable |
| 11. Budget: default 10, decremented per report while positive, -1 never runs out; `hung_task_panic` panics with `hung_task: blocked tasks` | KERN-CACHE `hung_task.c` | yes | `sysctl_hung_task_warnings = 10`, `> 0` decrement, panic string at 7/7 tags |
| 12. Sysctl names `hung_task_timeout_secs`, `hung_task_warnings`, `hung_task_panic`, `hung_task_check_count` everywhere; `hung_task_check_interval_secs`, `hung_task_all_cpu_backtrace` from v5.14 in the cached file | KERN-CACHE `hung_task.c`; table location: in this file at v6.1 and later, earlier in `kernel/sysctl.c` (not cached) | partly | per-tag grep; the reason for the earlier absence is not provable |
| 13. `/proc/<PID>/stack` needs CONFIG_STACKTRACE and a ptrace-mode check; `/proc/<PID>/wchan`; `ps -eo ...,wchan:32,...` width syntax | MAN-HOST proc_pid_stack(5), proc_pid_wchan(5), ps(1) | yes | host man text (one procps and man-pages version); whether a family kernel has the file: not checked |
| 14. Reading rules such as "same top frames across reports means one shared resource", "stack in block or filesystem code means storage" | none | no | judgement, not a fact; if written, label "usual first reading, not proof" |
| 15. Soft lockup line `BUG: soft lockup - CPU#%d stuck for %us! [%s:%d]`; threshold is `watchdog_thresh * 2`, default 10 (about 20 s) | KERN-CACHE `kernel/watchdog.c` | yes | strings and `watchdog_thresh = 10`, `* 2` at 7/7 tags |
| 16. Names `softlockup_panic`, `hardlockup_panic`, `watchdog_thresh`, `nmi_watchdog`, `softlockup_all_cpu_backtrace`; soft lockup adds taint `TAINT_SOFTLOCKUP` | KERN-CACHE `watchdog.c`; bit number in existing card | yes | grep at 7/7 tags; the letter `L` and bit 14 come from `kernel-taint-flags-decode` (link, not restate) |
| 17. `Watchdog detected hard LOCKUP on cpu` text | KERN-CACHE `watchdog.c` | partly | found only at v6.8 and v6.12; v4.18 to v6.4 keep it in `watchdog_hld.c` (not cached): `not checked` |
| 18. Lockups in VMs from a descheduled vCPU; nmi_watchdog off in KVM guests; panic sysctls off in VMs | none | no | `unverified` or out |
| 19. RCU stall texts: `self-detected stall on CPU`, `detected stalls on CPUs/tasks`, `kthread starved for`, `All QSes seen`, `Possible timer handling issue`, `Stall ended before state dump start`, `ticks this GP`, `softirq=`, `fqs=` | KERN-CACHE `kernel/rcu/tree_stall.h` | yes | found at v5.14 to v6.12 (6 tags); v4.18 file not cached (rhel8 not provable); the name in the header is `rcu_state.name`, a `%s` |
| 20. What each RCU field or line means ("no scheduler ticks", "harmless false positive", "timer problem") | none locally (stallwarn documentation not cached) | no | `not checked`; list the fields as "printed by `tree_stall.h`", no cause |
| 21. RCU parameter names `rcu_cpu_stall_timeout`, `rcu_cpu_stall_suppress`, sysctl `panic_on_rcu_stall`; sysfs path of the module parameters | KERN-CACHE `tree_stall.h` | partly | names found at 6 tags; the `/sys/module/rcupdate/parameters` path is a path row, `unverified` |
| 22. OOM header, summary and task table: `invoked oom-killer`, `oom-kill:constraint=`, `Tasks state (memory values in pages)`, kill line `Killed process %d (%s) total-vm:`, `anon-rss:`, `file-rss:`, `shmem-rss:`; prefix wordings `Out of memory`, `Memory cgroup out of memory`, `Out of memory (oom_kill_allocating_task)` | KERN-CACHE `mm/oom_kill.c` | yes | per-tag grep: header and kill line 7/7; constraint line and the table header v5.14 to v6.12 only (absent from the cached v4.18 file); the three prefix strings 7/7; the `Memory cgroup out of memory` literal is in `oom_kill.c`, not `memcontrol.c` |
| 23. `journalctl -g` is case-insensitive only for an all-lowercase pattern, so `-g "Out of memory"` misses the cgroup wording | MAN-HOST journalctl(1) (systemd 262); KERN-CACHE `oom_kill.c` | partly | host man text and cache wording; other families' journalctl not cached |
| 24. `vm.panic_on_oom`: 1 panics only for a global OOM, 2 panics for any including cgroup; `oom_kill_allocating_task` kills the triggering task; `oom_dump_tasks` controls the task table; panic_on_oom takes precedence | KERN-CACHE `oom_kill.c` (`!= 2` test, `CONSTRAINT_NONE` test), MAN-HOST proc_sys_vm(5) | yes | constraint test at v5.14 to v6.12 (v4.18 differs in text: not read further); man text for the rest |
| 25. `oom_score_adj` -1000 is never chosen (score becomes the minimum) | KERN-CACHE `oom_kill.c` | yes | `adj == OOM_SCORE_ADJ_MIN` at 7/7 tags, `return LONG_MIN` v5.14 to v6.12 |
| 26. Cgroup v2 file semantics: `memory.events` `oom_kill`, `memory.max`, `memory.high` throttles without killing, `memory.oom.group` | none (cgroup-v2 documentation not cached; `memcontrol.c` has no `memory.events` literal; `oom_group` only v5.14 and later) | no | `unverified`; write file names as paths |
| 27. cgroup v1 against v2 default per release; `systemd-oomd` presence per family | none | no | `n/a: not checked` per family |
| 28. `/proc/meminfo` fields `Slab`, `SReclaimable`, `SUnreclaim`, `KernelStack`, `PageTables`; `VmallocUsed` is hard coded 0 since 4.4 | MAN-HOST proc_meminfo(5) | yes | host man text |
| 29. `slabtop -o`, `/proc/slabinfo` readable by root, `vmstat -m` | MAN-HOST slabtop(1), slabinfo(5), vmstat(8) | yes | host man text; tools not in MAN-CACHE, so `unverified` tags |
| 30. cgroup v2 `memory.stat` kernel keys `slab_reclaimable`, `slab_unreclaimable`, `kernel_stack`, `pagetables`, `percpu` | KERN-CACHE `mm/memcontrol.c` | partly | key literals at v5.14 to v6.12 (`slab_unreclaimable` also at v4.18); file path rows `unverified`; rhel8 not provable |
| 31. `slub_debug`, `page_owner=on`, kmemleak built or not per family, "dentry and inode caches are reclaimable" | none | no | `unverified` or `n/a: not checked`; kmemleak list out |

#### Fetch list (NOT APPROVED)

1. Kernel source files at the 7 cached tags: `kernel/watchdog_hld.c`, the RCU stall code of v4.18 (`kernel/rcu/tree.c` or successors), `kernel/sysctl.c`, `fs/proc/array.c` (D versus killable in `ps`), `mm/slub.c` and `mm/slab_common.c`; plus the kernel `Documentation/admin-guide/` pages `sysrq`, `lockup-watchdogs`, `cgroup-v2`, and `Documentation/RCU/stallwarn`. Settles claims 4 (partly), 6, 12, 17, 19 (v4.18), 20, 26, 31. Roughly 7 files times 7 tags plus 4 documents.
2. Extend the man-check cache to the E5 tools on all 10 images: `dmesg`, `sysctl`, `ps`, `vmstat`, `slabtop`, `journalctl` (debian and sles images lack it today: pick a package that provides it), `lspci`, `findmnt`. Settles which rows may be `man`: claims 13, 29, and the command rows of every card.
3. Per-family kernel configuration values (`CONFIG_MAGIC_SYSRQ_DEFAULT_ENABLE`, `CONFIG_DEBUG_KMEMLEAK`, `CONFIG_STACKTRACE`, cgroup hierarchy default) from kernel packages or `/boot/config-*` of each release, and the sysctl default drop-ins: settles claims 4, 27, 31.
4. Sysctl and default values per family at runtime (`sysctl -a` of a real host per family), including the `kernel.sysrq` default and `vm.panic_on_oom`: settles claim 4 and the per-family rows.

### T051: MCE and EDAC, PCIe AER, DMAR and IOMMU log decode

#### Card split

| Card id | Topic | Type | Risk | Tokens (target) | Scope |
| - | - | - | - | - | - |
| `mce-and-apei-ghes-hardware-error-lines` | kernel-log | decode | read-only | 600 to 680 | x86 machine check lines (`Machine check events logged`, `Fatal machine check`, `Uncorrected hardware memory error in user-access`), the APEI GHES line (`Hardware error from APEI Generic Hardware Error Source`), the CPER `event severity:` line and the severity words, what firmware-first means in one line marked `unverified`, mcelog or rasdaemon as `n/a: not checked` per family |
| `edac-memory-ce-and-ue-lines-and-counters` | kernel-log | decode | read-only | 600 to 680 | the EDAC line shape `<N> CE ...` and `<N> UE ...` with label, location, page, offset, grain, syndrome; the counters `ce_count`, `ue_count`; `log_ce`, `log_ue`, `panic_on_ue` knobs as names; `ras-mc-ctl` rows `unverified`; no replacement threshold |
| `pcie-aer-error-report-lines` | kernel-log | decode | read-only | 620 to 690 | `PCIe Bus Error: severity=..., type=..., (...)` and `error status/mask=` lines, the `AER:` message-received line, DPC `containment event`, wording drift by tag (severity words and mnemonics), `lspci -s <BDF> -vvv` row, a few named codes paraphrased with source |
| `iommu-fault-lines-intel-dmar-and-amd-vi` | kernel-log | decode | read-only | 620 to 690 | Intel `DRHD: handling fault status reg` and the `Request device [bus:dev.fn] fault addr ... [fault reason ...]` shapes with the PASID variants, `INTR-REMAP` variant, AMD `Event logged [IO_PAGE_FAULT device=... domain=... address=... flags=...]` and other event names (a few, paraphrased), per-tag format differences, `iommu_groups` as a path row `unverified` |

INDEX asks for 3 cards (MCE and EDAC as one); one card of both exceeds 700 with sources, so 4. An optional fifth card `memory-failure-poisoned-page-and-sigbus-evidence` (`Memory failure:` lines, `Sending SIGBUS ... due to hardware memory corruption`, `HardwareCorrupted`) is NOT proposed: `HardwareCorrupted` has no local source (claim 12); only the `Memory failure:` message and the signal names are provable. POSTPONE until fetch item 3 (it would be about half `unverified`); the provable lines may be added as two bullets to the MCE card if its size allows.

Postponed (T051): the optional poisoned-page card above; reason: the `/proc/meminfo` field and the sysfs soft-offline paths are not provable locally.

#### Suspect claims in the research notes (untrusted lead)

1. 01 MCE: `CPER: Section type: memory error, validation_bits: ...` and `GHES: Error` as log lines: those exact shapes were not found in the cached files. `cper.c` prints `event severity:` and `section_type: memory error` and `section_type: PCIe error` (7/7 tags, literals found), the `[Hardware Error]:` prefix macro is in an uncached header. The note's quoted lines were never produced locally and differ from the cached shape.
2. 01 MCE: the tracepoint `ras:mc_event`: the cache shows `trace_mc_event` in `edac_mc.c`; the `ras` event group name is not in any cached file.
3. 02 EDAC: three-level list "UCR (SRAR, SRAO), then UCNA / Panic as fatal": the audit already marks the UCNA placement wrong; the cached `mce/core.c` has the four severity names and a comment citing SDM "UCR Error Classification" only.
4. 02 EDAC: "rapidly accumulating CEs ... PFA threshold exceeded ... replacement recommended": invented threshold (C4); no source.
5. 02 EDAC: `HardwareCorrupted` in `/proc/meminfo`: no local source for the meminfo field (not in the cache, not in the host proc_meminfo(5) page). `page_handle_poison` is a real name in the cached `memory-failure.c` at v5.14 to v6.12 (absent from the cached v4.18 file): the research name is not wrong, the use "SRAO unmaps in the background" is not checked.
6. 03 AER: log shapes `AER: Uncorrected (Fatal) ... Surprise Down` and `AER: Corrected ... BadTLP`: the word groups differ by tag (cache); `Surprise Down` text appears only in the v4.18 file as `Surprise` and as `SDES` later.
7. 03 AER: causes (riser failure, dirty gold fingers, UR means driver MMIO error): over-claimed (audit 02/03).
8. 10/06 IOMMU: the message `DMAR: DRHD: handling fault status reg ... [faulting address]` merges two lines; the cached `dmar.c` prints `DRHD: handling fault status reg %x` and, separately, `Request device [...] fault addr 0x... [fault reason 0x..] <text>` (DMAR prefix by `pr_fmt`).
9. 10/06 IOMMU: groups and VFIO isolation claims: no local source.

#### Claims

| Claim | Source | Provable locally? | How |
| - | - | - | - |
| 1. x86 MCE kernel text: `Machine check events logged`, `Fatal machine check`, `Uncorrected hardware memory error in user-access`, `CPU %d: Machine Check` and the `Machine check:` explanation line | KERN-CACHE `arch/x86/kernel/cpu/mce/core.c` | yes | per-tag grep: found v5.14 to v6.12; the file is not cached at v4.18 (rhel8 not provable) |
| 2. The prefix `[Hardware Error]:` (macro HW_ERR) | KERN-CACHE `core.c` and `cper.c` use `HW_ERR`; the macro is in `include/linux/printk.h` (not cached) | partly | usage is provable, the exact prefix text is not; quote only `event severity:` (cper.c, 7/7) |
| 3. APEI line `Hardware error from APEI Generic Hardware Error Source`; GHES severities (corrected, recoverable, panic) and its use of `memory_failure` and `aer_recover_queue` | KERN-CACHE `drivers/acpi/apei/ghes.c` | yes | found at 7/7 tags (`GHES_SEV_*`, `ghes_do_proc`) |
| 4. CPER severity words fatal, recoverable, corrected (and `event severity:`) | KERN-CACHE `drivers/firmware/efi/cper.c` | yes | found at 7/7 tags; `informational` literal not found: do not list it |
| 5. MCE severity names `MCE_AR_SEVERITY`, `MCE_AO_SEVERITY`, `MCE_UCNA_SEVERITY`, `MCE_PANIC_SEVERITY` exist; what each means | KERN-CACHE `core.c` (names and one comment citing the SDM) | partly | names found v5.14 to v6.12; meaning lives in `severity.c` and the SDM: `not checked` |
| 6. eMCA2, firmware-first CSMI and MSMI, CPER sections | none | no | vendor and UEFI documents; `unverified` or out |
| 7. EDAC line shape: `<N> CE <msg> on <label> (<location> page:0x.. offset:0x.. grain:.. syndrome:0x..)` and the UE form without syndrome; prefix `EDAC MC<N>:` | KERN-CACHE `drivers/edac/edac_mc.c` | yes | format strings read at v5.14 (lines 911, 948), v6.4 and v6.12 (lines 838, 875); at v4.18 the same message has another shape `<N> CE <msg> on <label> (<a> <b> - <c>)` (lines 991 to 1046): two shapes by tag, boundary between v4.18 and v5.14 not provable; v5.15, v6.1, v6.8 not read line by line |
| 8. Counters `ce_count`, `ue_count`, `ce_noinfo_count`, `ue_noinfo_count`; the sysfs path under `/sys/devices/system/edac/mc/` | KERN-CACHE `edac_mc.c` for the names | partly | names found 7/7; the sysfs layout file `edac_mc_sysfs.c` is not cached: path row `unverified` |
| 9. `log_ce`, `log_ue`, `panic_on_ue` switches exist | KERN-CACHE `edac_mc.c` (`edac_mc_get_log_ce`, `_log_ue`, `_panic_on_ue`) | yes | found 7/7; how a family sets them: `not checked` |
| 10. `ras-mc-ctl`, rasdaemon, `edac-util`, `mcelog`: flags, default packages and state per family | MAN-HOST mcelog(8) only | no | host man proves the host; the others have no man page or binary here; `n/a: not checked` per family |
| 11. Corrected-error counts or rates that mean "replace the DIMM", PFA thresholds | none | no | invented (audit C4); out |
| 12. `Memory failure:` lines and the SIGBUS message; `HardwareCorrupted` field | KERN-CACHE `mm/memory-failure.c`; MAN-HOST proc_meminfo(5) | partly | message prefix 7/7 and `recovery action for` 7/7; `HardwareCorrupted` found in neither the cache nor the host page: `unverified` |
| 13. SIGBUS codes `BUS_MCEERR_AR`, `BUS_MCEERR_AO` used by `memory-failure.c` | KERN-CACHE `memory-failure.c`; existing siginfo card | yes | found 7/7 |
| 14. AER lines: `PCIe Bus Error: severity=%s, type=%s, (%s)`, `device [%04x:%04x] error status/mask=%08x/%08x`, `Error of this Agent is reported first`, prefix `AER: `, `<severity> error message received from <BDF>` | KERN-CACHE `drivers/pci/pcie/aer.c` | yes | formats read at v5.14 and v6.12; the received-from line at v6.12 (older tags per-tag grep needed in the card work) |
| 15. Wording drift: `Corrected` and `Uncorrected (Non-Fatal)` or `(Fatal)` at v4.18 to v6.4 against `Uncorrectable (...)` at v6.8 and v6.12; mnemonics `Bad TLP`, `Receiver Error` at v4.18 against `BadTLP`, `RxErr` from v5.14 | KERN-CACHE `aer.c` | yes | per-tag grep; the boundary between tags is not provable; distro backports: `not checked` |
| 16. AER class and layer names (correctable, non-fatal, fatal; Physical, Data Link, Transaction Layer) | KERN-CACHE `aer.c` | yes | found 7/7 |
| 17. Causes per AER code (riser, gold fingers, driver MMIO) | none | no | over-claims (audit); out |
| 18. `lspci -s <BDF> -vvv` prints the device's AER capability | MAN-HOST lspci(8) (`-s`, `-vvv`) | yes | host man; not cached, so tag `unverified`; `pciutils` per family `not checked` |
| 19. DPC lines: `containment event`, `DPC:` prefix | KERN-CACHE `drivers/pci/pcie/dpc.c` | yes | `containment event` 7/7, `DPC: ` v5.14 to v6.12 |
| 20. Intel IOMMU lines: `DRHD: handling fault status reg %x`, `[<type> NO_PASID] Request device [bb:dd.f] fault addr 0x.. [fault reason 0x..] <text>`, PASID and `INTR-REMAP` variants; `0x%02x` against `%02x` bus format between v5.14 and v6.12 | KERN-CACHE `drivers/iommu/intel/dmar.c` | yes | formats read at v5.14 and v6.12; file not cached at v4.18 (path differs) |
| 21. The fault-reason text table (`dma_remap_fault_reasons`) | KERN-CACHE `dmar.c` | yes | source exists; paraphrase 2 or 3 reasons at most, never the table |
| 22. AMD lines: `Event logged [IO_PAGE_FAULT device=<seg:bus:dev.fn> domain=0x.. address=0x.. flags=0x..]` and other `Event logged [...]` names (`ILLEGAL_DEV_TABLE_ENTRY`, `INVALID_DEVICE_REQUEST`, `PAGE_TAB_HARDWARE_ERROR`) | KERN-CACHE `drivers/iommu/amd/iommu.c` | yes | formats read at v6.12; names per-tag found v5.14 to v6.12; file not cached at v4.18 |
| 23. IOMMU groups under `/sys/kernel/iommu_groups`, VFIO isolation conclusions | none | no | sysfs and VFIO sources not cached; `unverified`, or out |
| 24. Enabling the IOMMU and its default per family (`intel_iommu=on`, AMD default) | KERN-CACHE `intel/iommu.c` has the `intel_iommu=` parameter literal | partly | parameter exists (v5.14 to v6.12); family defaults `not checked` |

#### Fetch list (NOT APPROVED)

1. Kernel files absent from the cache, at the 7 tags: `arch/x86/kernel/cpu/mce/severity.c`, `include/linux/printk.h` (HW_ERR), `include/trace/events/ras*` and `include/ras/ras_event.h`, `drivers/edac/edac_mc_sysfs.c`, `drivers/iommu/iommu.c` and `iommu-sysfs.c`, and for v4.18 the older paths of `mce.c`, `dmar.c`, `intel-iommu.c`, `amd_iommu.c` and `tree_stall` equivalents. Settles claims 2, 5, 8, 23 and the rhel8 column of claims 1, 20, 22.
2. Vendor and standard documents the human supplies: the Intel SDM chapter on UCR classification, the UEFI CPER section, the PCIe base specification AER chapter: settles claims 5, 6, 16 (meaning), and gives a primary source for the paraphrase rule.
3. Tool packages per family and their man pages: `rasdaemon` (`ras-mc-ctl`), `mcelog`, `edac-utils`, `pciutils`: settles claims 10, 18 and the per-family rows.
4. A real host sample per family of the four log shapes (a human capture), only to compare with the cached format strings: settles nothing in claims; reduces the risk of format drift from backports.

### T052: journald corruption and limits

#### Card split

| Card id | Topic | Type | Risk | Tokens (target) | Scope |
| - | - | - | - | - | - |
| `journald-corrupt-journal-files-verify-and-read` | system-log | howto | intrusive | 580 to 660 | `journalctl --verify` (check only, `PASS:` lines on the host), what journald does to a corrupt file (rename to `.journal~`, new file; host man and `strings`), reading a damaged or copied journal (link, one line), `--header`, `--rotate`, `--flush` and `--vacuum-*` only as separate rows behind confirm lines, no restart |
| `journald-rate-limit-and-size-limit-settings` | system-log | reference | read-only | 560 to 650 | `RateLimitIntervalSec`, `RateLimitBurst`, per-unit `LogRateLimitIntervalSec` and `LogRateLimitBurst`, the `Suppressed <N> messages from <unit>` line, size keys (`SystemMaxUse`, `SystemKeepFree`, `SystemMaxFileSize`, `MaxFileSec`, `MaxRetentionSec`), defaults tagged "systemd 262 man page; per family not checked", how to read the effective setting (link `log-journal-persistence-check` for `cat-config`) |

Postponed (T052): none. Held back: the research "disable rate limiting" recipe (state change, hides evidence), `systemctl restart systemd-journald`, any statement that `journalctl` hangs or prints `File corrupted` (no source).

Overlap to avoid: `Storage=` and "size limits delete archived files only" (in `log-journal-persistence-check`), `-D` and `--file` reading (in `log-journalctl-previous-boot-and-saved-journal`), the generic dropped-message pitfall (in `log-gaps-from-rate-limits-and-ring-wrap`).

#### Suspect claims in the research notes

1. 06/03 "`--vacuum-time` and `--vacuum-size` clean up corrupt archive journals" with `[LOW RISK]`: vacuum deletes archived data (host journalctl(1)), corrupt or not; and it is not a repair.
2. 06/03 `systemctl restart systemd-journald` as a recovery step: unsourced, a state change.
3. 06/03 "index corruption leads to `journalctl` hanging or printing `File corrupted`": no local source.
4. 06/04 "Default: drops messages if more than 10,000 entries arrive within 30 seconds": equals the systemd 262 host man page; the default of older and other-family releases is not checked, so write "default in the systemd 262 man page of the host".
5. 06/04 "critical error lines are discarded" and the notice text `journal: Suppressed 54321 messages from /system.slice/...`: the real text found in the host binary is `Suppressed %i messages from %s`; the `journal:` prefix and the slice-path form are not checked.
6. 06/04 setting both limits to 0 (disable) and restart: valid by man page for the host, but a state change filed as LOW.

#### Claims

| Claim | Source | Provable locally? | How |
| - | - | - | - |
| 1. `journalctl --verify` checks journal file consistency and does not repair; on the host it prints `PASS: <file>` per file | MAN-HOST journalctl(1); MAN-CACHE almalinux_10 `journalctl.help` (`--verify`); RUN-HOST | yes | host man text and run; flag also in alma 10 help; debian 13 and SLE BCI 15.6 images have no journalctl, so sles and debian are `not-checkable` |
| 2. `--rotate`, `--flush`, `--vacuum-size`, `--vacuum-time`, `--vacuum-files` meaning; vacuum removes archived files only and can be combined with `--rotate`; `--header` shows file header | MAN-HOST journalctl(1); alma 10 help lists all of them | yes | host man and alma 10 help; other families not checked |
| 3. A file found corrupt is renamed with the `.journal~` suffix and journald writes a new file; text `<file>: Journal file corrupted, rotating.` | MAN-HOST systemd-journald.service(8); RUN-HOST `strings` of `/usr/lib/systemd/systemd-journald` | partly | systemd 262.2 only; older and other-family versions not checked |
| 4. `SIGUSR1` asks for a flush, `SIGUSR2` for a rotate | MAN-HOST systemd-journald.service(8) | yes | host man; other families not checked |
| 5. Reading a damaged or copied journal with `-D`, `--file`, `--root` | MAN-HOST journalctl(1); existing card | yes | link `log-journalctl-previous-boot-and-saved-journal`; do not restate |
| 6. Rate limit keys and default: `RateLimitIntervalSec=`, `RateLimitBurst=`, "10000 messages in 30 s", per-unit `LogRateLimitIntervalSec=` and `LogRateLimitBurst=` | MAN-HOST journald.conf(5) | partly | systemd 262 host page; default per release `not checked` |
| 7. The drop notice `Suppressed %i messages from %s` | RUN-HOST `strings` of journald (systemd 262.2) | partly | host only; the rest of the line shape (unit name form) not checked |
| 8. Size keys and defaults: `SystemMaxUse`, `SystemKeepFree` (shares of the filesystem), `SystemMaxFileSize`, `MaxFileSec` (one month), `MaxRetentionSec` | MAN-HOST journald.conf(5) | partly | host page only; per-family numbers `not checked` |
| 9. "journalctl hangs or prints File corrupted" after power loss | none | no | out, or `unverified` |
| 10. Per-family `Storage=` default and systemd version per release | none | no | `n/a: not checked`; existing card already says so |
| 11. A rate limit applies per service (not for the whole journal) | MAN-HOST journald.conf(5) | yes | host page sentence on per-service limits (read the line again when writing; quote only the fact) |

#### Fetch list (NOT APPROVED)

1. `journalctl` and its man pages in the debian 12, 13, ubuntu 22.04, 24.04, rhel 8, 9, 10 and SLE images (`systemd` package, `journalctl --help`, `man journald.conf`, `man systemd-journald`): settles claims 1, 2, 3, 4, 6, 8 per family, and turns the `man` tag possible for the plain flag rows.
2. `systemd --version` and the default `journald.conf` shipped per image: settles claims 6, 8, 10.
3. A journald source tree at the versions the releases ship (the `Suppressed` and `rotating` texts): settles claims 3 and 7 per version.

### T053: sos and supportconfig archives

#### Card split

| Card id | Topic | Type | Risk | Tokens (target) | Scope |
| - | - | - | - | - | - |
| `sosreport-collect-low-impact-archive` | support-bundles | howto | intrusive | 600 to 690 | rhel and debian families: is the tool present (`rpm -q`, `dpkg -s` as `unverified` rows), room for the archive, `sos report` options named in the old runbook as "upstream, not checked here", `--estimate-only`, low-priority and single-thread collection, profile and plugin selection, `sos clean`; confirm lines; archive handling rules; sles row `n/a: not checked` |
| `supportconfig-collect-low-impact-archive` | support-bundles | howto | intrusive | 560 to 660 | sles: package presence, room, minimal collection, feature selection, timeout, rotated logs, scrub as `n/a: not confirmed`; confirm lines; rhel and debian rows `n/a: not checked` |

POSTPONED (T053), with reason: `sosreport-archive-file-layout` and `supportconfig-archive-file-layout` (the two halves of the old `support-data-read`, the T018 draft has 3 parts). Reason: every claim in them is a file name or a plugin folder from upstream source with no local copy, no sample archive, no man page; roughly 100% `unverified`, the part most likely to drift between sos and supportutils versions. If the human lifts the postponement, a writer needs either a human-supplied sample listing per family or a fetch (item 1) and each card ships with every statement labelled "from the named upstream source, not checked here". INDEX "done when 2 cards": met by the two collect cards. Also dropped from the old runbook: `scatool -a` advice (no local source, "not confirmed for SLES 16" in the old text itself).

#### Suspect claims in the old T053 runbooks

1. Every row tagged `man` (S1 to S6 in `support-data-collect`, S1 to S4 in `support-data-read`): none of `sos`, `supportconfig`, `scatool` is in any cache or on this host; `rpm -q supportutils` has no sles cache result; `tar` is not cached. The old header itself says "flags below come from upstream main pages; confirm on the host": a source for a writer, not a `man` check.
2. `n/a:` cells carrying the tag `man` (S3 sles, S6 sles): a tag on a row that has no command.
3. "`-r <CASE>`", "`-m` collects only the minimum set", "`-i <KEY>` from `supportconfig -F`", "`-T <SECONDS>`", "`-l` rotated logs", "`-j` needs `supportutils-scrub`", "`Ctrl-\` skips the stuck function": supportconfig flags and keys with no local source; the research lead says `schealth` and `-x fs,rpm` "look wrong".
4. sos: `--batch --case-id <CASE> --low-priority --threads=1`, `--estimate-only`, `-p`, `-n`, `--log-size`, `--since`, `--all-logs`, `--list-profiles`, `sos clean`, "default plugin timeout 300 seconds", the kdump plugin "get-vm-core" option: all from the upstream `main` branch pages named in `sources`, which a later release or an older RHEL 8, Debian 12 sos may not match. Release and flag boundaries unchecked.
5. "debian12 package `sosreport` is an older 4.0 ... `sos report` may not exist, use `sosreport`; debian13 ships both": a package and release claim with no local source.
6. "default output `/var/tmp` for sos and `/var/log` for supportconfig": path rows with no local source.
7. "if the host cannot boot on rhel -> boot rescue media, `chroot /mnt/sysroot`, then `sos report`": a procedure and a path with no local source.
8. "`--upload-pass` can appear in the process list that sos collects": plausible, no local source.
9. In `support-data-read`: all file layouts (`sos_commands/kernel/dmesg_-T`, `sos_logs/sos.log`, `installed-rpms`, `installed-debs`, supportconfig `basic-environment.txt`, `messages.txt`, `rpm.txt`, `network-*.txt`): upstream plugin source, no local copy.

#### Claims

| Claim | Source | Provable locally? | How |
| - | - | - | - |
| 1. sos flags and subcommands (`sos report`, `--batch`, `--case-id`, `--low-priority`, `--threads`, `--estimate-only`, `-p`, `-n`, `--log-size`, `--since`, `--all-logs`, `--list-profiles`, `sos clean`) | none (no tool, no man page, no cache) | no | write each flag as from the upstream page in `sources`, tag `unverified`; Debian and RHEL versions differ: `not checked` |
| 2. supportconfig flags (`-r`, `-m`, `-i`, `-F`, `-x`, `-l`, `-T`, `-j`) and archive name and folder | none | no | same treatment |
| 3. Package names: `sos` (rpm), `supportutils` (rpm), `sosreport` (deb); presence by release | none for names; `rpm -q` flag in MAN-CACHE almalinux_10 help; `dpkg -s` in debian_13 | partly | the plain flags `-q` and `-s` are checkable for rhel and debian, not for sles (no rpm result for the SLE image); the package names per release are not |
| 4. Free-space check: `df -h <PATH>` | MAN-CACHE `df` (3 images, confirmed by `tools/check-man`) | yes | the row `df -h /var/tmp /var/log` is confirmed; whether the two paths are the default output dirs is claim 5 |
| 5. Default output paths and the archive naming | none | no | `unverified` |
| 6. Plugin timeout 300 s, `Ctrl-\` behaviour, `get-vm-core` | none | no | out, or `unverified` with source |
| 7. Collection runs many commands as root and can load an impaired host; archive and mapping file contain secrets | none locally (design rule) | no | state as handling rule with confirm lines; not as a measured fact |
| 8. `sos clean` writes a second archive and a mapping file and keeps the original | none | no | `unverified`, from the named upstream page |
| 9. A vmcore is not in the default archive | none | no | `unverified`; link `kdump-capture-chain` for where dumps live |
| 10. The two postponed layout cards: file and folder names | none | no | postponed (see above); 0 of its claims provable |

#### Fetch list (NOT APPROVED)

1. Package payloads and man pages of `sos` (RHEL 8, 9, 10; Debian 12, 13; Ubuntu 22.04, 24.04) and `supportutils` (SLES 15 SP6, 15 SP7, 16): `sos report --help`, `sos clean --help`, `supportconfig -h`, `man supportconfig`, `supportconfig.conf(5)`. Settles claims 1, 2, 3, 5, 6, 8 per release and makes the `man` tag possible.
2. One real sample archive per family from the human (a listing only, `tar -tf`, no content): settles the layout of the postponed cards.
3. `rpm -q` and `dpkg -s` results for the packages per image: settles claim 3.

### T054: NFS and SunRPC D-state evidence

#### Card split

| Card id | Topic | Type | Risk | Tokens (target) | Scope |
| - | - | - | - | - | - |
| `nfs-hang-d-state-and-killable-waits` | kernel-log | pitfall | read-only | 560 to 650 | why a task blocked on NFS shows as `D`, why the hung-task detector does not report killable waits (cache), `hard`, `soft`, `softerr` and the ignored `intr` (host nfs(5)), what is NOT known (which waits are killable, the log text), no `kill -9` advice, evidence list to collect |
| `nfs-client-evidence-nfsstat-ss-and-rpcdebug` | kernel-log | howto | intrusive | 600 to 690 | `nfsstat -c`, `-r`, `-m` (host man, tool absent here), `ss` filter on the NFS port, `/proc/<PID>/stack` and wchan for blocked tasks (link `hung-task-knobs-and-live-d-state-evidence` at integration), `rpcdebug -m rpc` and `-m nfs` with `-s` and `-c` behind confirm lines |

Postponed (T054): a decode card for `nfs: server ... not responding, still trying` (and the `OK` line): no source mapping, no cached `fs/nfs` file: the line is a symptom hook inside card 1 only. mountstats interpretation: T132, out of scope. Held back: tracepoint alternatives (no source).

Overlap to avoid: `crash-blocked-task-forensics` and `drgn-list-uninterruptible-tasks-in-vmcore` (dump side), `crash-files-and-network` (mount type in a dump).

#### Suspect claims in the research note

1. "The thread cannot be woken or terminated by signals (including `kill -9`)": contradicts the audit (V7) and the cached `hung_task.c` comment on killable NFS waits; the same note names `rpc_wait_bit_killable`, a name that itself says killable. Which waits are uninterruptible versus killable is not provable here.
2. "Kernel load average climbs continuously": no local source.
3. `nfs_wait_on_request` and `rpc_wait_bit_killable` as the sleeping functions: names from memory; no `fs/nfs` or `net/sunrpc` file in the cache.
4. "The kernel prints `nfs: server <IP> not responding, still trying`": exact text and trigger not checked.
5. The `ps` regex piped to grep: untested (audit); use `ps -eo pid,ppid,stat,wchan:25,comm` and filter by the state letter in plain prose, or write the command without the regex.
6. `rpcdebug ... -s all` marked LOW risk with immediate disable: it floods the log (audit C3); confirm line required.
7. `ss ... port 2049`: default port and v4 behaviour per release not checked.

#### Claims

| Claim | Source | Provable locally? | How |
| - | - | - | - |
| 1. The hung-task detector skips killable waits (comment about NFS at v4.18, v5.14, v5.15; wake-kill bit test at v6.1 and later) | KERN-CACHE `kernel/hung_task.c` | yes | per-tag grep; where the change happened is not provable |
| 2. NFS mount semantics: `hard` retries forever, `soft` returns EIO after `retrans` retries, `softerr` ETIMEDOUT, `intr` ignored after kernel 2.6.25, `timeo` in deciseconds, TCP default 600 | MAN-HOST nfs(5) | yes | host man text; nfs-utils per family not checked |
| 3. Which NFS and SunRPC waits are killable or uninterruptible, and the function names seen in stacks | none (`fs/nfs`, `net/sunrpc` not cached) | no | `not checked`; the card names no function as a fact |
| 4. `kill -9` works or does not on a task blocked on NFS | none | no | out; no advice |
| 5. The log text `nfs: server <host> not responding, still trying` and its trigger | none (no `sources.txt` row, no cached file) | no | symptom hook only; behaviour `unverified` |
| 6. `nfsstat -c`, `-r`, `-m` meaning | MAN-HOST nfsstat(8) | partly | flags and meaning from the host page; binary absent here, not run; `nfs-utils` per family not checked |
| 7. `ss -t -a '( dport = :2049 or sport = :2049 )'` filter syntax | MAN-HOST ss(8) (`-t`, `-a`, `dport`, `sport`) | yes | host man; `ss` not cached; NFS port per release `not checked` |
| 8. `rpcdebug -m rpc` and `-m nfs`, `-s` sets, `-c` clears, the debug flags go to `/proc/sys/sunrpc/*_debug`, messages go to the system log | MAN-HOST rpcdebug(8) | partly | man text for syntax and files; "floods the log" is audit-S, not provable; tool absent here |
| 9. `/proc/<PID>/stack` (CONFIG_STACKTRACE, ptrace-mode check) and `/proc/<PID>/wchan` for a blocked task; `ps` `stat` letter `D` | MAN-HOST proc_pid_stack(5), proc_pid_wchan(5), ps(1) | yes | host man text; `ps` not cached |
| 10. Load average rises with tasks in D state | none checked | no | out |
| 11. Kernel tracepoints as a better alternative to `rpcdebug` | none | no | `unverified` or out |
| 12. What `retrans` and timeout counters in `nfsstat -c` imply | MAN-HOST nfsstat(8) names the counters | partly | counters named in the man page; interpretation thresholds none (G4) |

#### Fetch list (NOT APPROVED)

1. Kernel files at the 7 tags: `fs/nfs/client.c` (the not-responding text), `net/sunrpc/sched.c` and `net/sunrpc/clnt.c` (wait functions, killable waits), `fs/nfs/pagelist.c`, `fs/nfs/write.c`, `fs/nfs/direct.c`, plus `include/linux/sunrpc/sched.h`: settles claims 3, 4, 5, 10, 11. The sources.txt mapping needs rows first (L task). About 6 files times 7 tags.
2. `nfs-utils` man pages and binaries (`nfsstat`, `rpcdebug`, `mountstats`) per image: settles claims 6, 8, 12 per family and makes `man` rows possible for `nfsstat`.
3. `iproute2` (`ss`) and `procps` (`ps`) man pages per image: settles claims 7 and 9 per family.

## 4. Counts of claims by task

Counted by the third column of each claims table (yes, partly, no). A `partly` row is proven for one host, one version or some tags only; no `yes` row proves a per-family or per-release statement.

| Task | Claim rows | yes | partly | no | provable (yes or partly) | not provable (no) |
| - | - | - | - | - | - | - |
| T050 | 31 | 16 | 7 | 8 | 23 | 8 |
| T051 | 24 | 14 | 5 | 5 | 19 | 5 |
| T052 | 11 | 5 | 4 | 2 | 9 | 2 |
| T053 | 10 | 1 | 1 | 8 | 2 | 8 |
| T054 | 12 | 4 | 3 | 5 | 7 | 5 |
| Total | 88 | 40 | 20 | 28 | 60 | 28 |

(Counted by script from the third column of each claims table. The T053 `yes` row is claim 4, the `df -h` row.)

## 5. Cards by readiness

| Class | Cards |
| - | - |
| Real local proof for most claims (cached kernel text plus host man) | `sysrq-dump-blocked-tasks-and-cpu-backtraces`, `sysrq-letters-that-crash-sync-remount-or-reboot`, `hung-task-blocked-report-lines-decode`, `hung-task-knobs-and-live-d-state-evidence`, `soft-and-hard-lockup-report-lines-decode`, `oom-kill-log-lines-global-versus-cgroup`, `edac-memory-ce-and-ue-lines-and-counters`, `pcie-aer-error-report-lines`, `iommu-fault-lines-intel-dmar-and-amd-vi`, `mce-and-apei-ghes-hardware-error-lines` (10) |
| Proven for one host or some tags; per-family rows `not checked` (acceptable, labelled) | `rcu-stall-report-lines-decode` (v4.18 not provable, meanings `not checked`), `oom-settings-and-cgroup-memory-counters` (cgroup half `unverified`), `kernel-memory-growth-slab-pagetables-kernelstack`, `journald-corrupt-journal-files-verify-and-read`, `journald-rate-limit-and-size-limit-settings`, `nfs-hang-d-state-and-killable-waits`, `nfs-client-evidence-nfsstat-ss-and-rpcdebug` (7) |
| Mostly `unverified` (no local source; upstream pages only) | `sosreport-collect-low-impact-archive`, `supportconfig-collect-low-impact-archive` (2) |
| Postponed until a source exists | `sosreport-archive-file-layout`, `supportconfig-archive-file-layout` (T053), `memory-failure-poisoned-page-and-sigbus-evidence` (T051 optional) (3) |

## 6. Lanes, tiers and review

Disjoint file ownership: each lane owns the card ids listed and writes only `deck/cards/<topic>/<id>.md` for them plus its own task log `dev/logs/<lane>.md`; no lane edits `tools/`, `dev/AUDIT.md` (the reviewer does) or another lane's cards; no lane commits generated files (`deck/index.jsonl`, `skills/*/references/`, `dist/`). `Related` ids point only to the same lane or to existing deck cards; cross-lane links come at integration. No lane writes a card with an id outside this table.

| Lane | Task rows | Cards owned (unique ids) | Tier | Why this tier |
| - | - | - | - | - |
| A | T050 (part 1) | `sysrq-dump-blocked-tasks-and-cpu-backtraces`, `sysrq-letters-that-crash-sync-remount-or-reboot`, `hung-task-blocked-report-lines-decode`, `hung-task-knobs-and-live-d-state-evidence` | M | claims checkable in cache and host man; safety lines need care; not L because old text is untrusted and tags must be rebuilt |
| B | T050 (part 2) | `soft-and-hard-lockup-report-lines-decode`, `rcu-stall-report-lines-decode`, `oom-kill-log-lines-global-versus-cgroup`, `oom-settings-and-cgroup-memory-counters` | M | same; RCU meanings and cgroup rows must stay `not checked` |
| C | T050 (part 3) and T054 | `kernel-memory-growth-slab-pagetables-kernelstack`, `nfs-hang-d-state-and-killable-waits`, `nfs-client-evidence-nfsstat-ss-and-rpcdebug` | M | host-man evidence; NFS kernel facts mostly `not checked` |
| D | T051 | `mce-and-apei-ghes-hardware-error-lines`, `edac-memory-ce-and-ue-lines-and-counters`, `pcie-aer-error-report-lines`, `iommu-fault-lines-intel-dmar-and-amd-vi` | M | strong cache evidence; catalog paraphrase and invented-threshold rules; full H review mandatory |
| E | T052 and T053 | `journald-corrupt-journal-files-verify-and-read`, `journald-rate-limit-and-size-limit-settings`, `sosreport-collect-low-impact-archive`, `supportconfig-collect-low-impact-archive` | M | host man for journald; the two collect cards are `unverified` only: the writer must not strengthen any tag |
| L1 (optional, `tools/` change, needs human approval of the tools edit) | none of the five tasks | none | L | fix `tools/kmsg-check/sources.txt` (move the `Memory cgroup out of memory` row to `mm/oom_kill.c`, add the E5 message families, widen the message keywords), extend `tools/man-check/packages.txt` for the E5 tools; no card |

Lanes A to E touch disjoint files and may run in parallel (5 M lanes). Suggested order if the M provider is limited: D first (largest risk), then A, B, then C and E.

Review lanes for the H reviewer (T063; at most two H lanes at once; each reviewer re-runs the cache greps and the host man checks from the claims tables, and tests every defect class of the worker brief):

| Review lane | Cards | Notes |
| - | - | - |
| R1 | all of A and B (8 cards) | kernel text and tags: re-grep each quoted message at the 7 tags; check `CONFIRM WITH HUMAN` on every sysrq and panic row; check no `man` tag; check the `-g` smart-case statement; check RCU meaning lines left `not checked` |
| R2 | all of D (4 cards) | paraphrase per code with source; no table; no threshold; wording-drift lines carry tags |
| R3 | all of C and E (7 cards) | NFS `kill -9` handling; journald state-changing rows behind confirm; collect cards entirely `unverified`, every flag labelled |

Run R1 and R2 together, then R3. The reviewer logs `approved` or `fixed` per card in the lane logs and records every corrected claim in `dev/AUDIT.md` (old claim, new claim, source). Candidates to log from this survey at review: the OOM `-g "Out of memory"` miss, the AER wording groups, the `kmemleak` family list (RHEL missing), the research "kill -9" claim, the DMAR line merge.

## 7. Retrieval questions needed (hint only; the question writer decides the text)

Every card needs 2 questions: one prose question; a card about log lines also needs one log-class question (a pasted excerpt, normalised as in card-spec). Hints:

| Card | Prose hint | Log-class hint |
| - | - | - |
| `sysrq-dump-blocked-tasks-and-cpu-backtraces` | how to dump blocked tasks from a hung host | a pasted SysRq header line for the blocked-state dump |
| `sysrq-letters-that-crash-sync-remount-or-reboot` | which SysRq letter forces a crash dump or a reboot | not a log card (prose only, 2 prose questions) |
| `hung-task-blocked-report-lines-decode` | why a D-state task gives no hung-task report | `INFO: task ... blocked for more than ... seconds` excerpt |
| `hung-task-knobs-and-live-d-state-evidence` | which sysctl limits hung-task warnings and how to see a D task's stack | not a log card (prose only) |
| `soft-and-hard-lockup-report-lines-decode` | how long before the watchdog reports a soft lockup | `BUG: soft lockup - CPU# stuck for ...s!` excerpt |
| `rcu-stall-report-lines-decode` | what an RCU stall warning names | `rcu ... self-detected stall on CPU` excerpt |
| `oom-kill-log-lines-global-versus-cgroup` | how to tell a cgroup OOM from a host OOM | `invoked oom-killer` plus `Killed process ... total-vm` excerpt |
| `oom-settings-and-cgroup-memory-counters` | which settings make the kernel panic or pick the allocating task | not a log card (prose only) |
| `kernel-memory-growth-slab-pagetables-kernelstack` | how to find which kernel cache grows | not a log card (prose only) |
| `mce-and-apei-ghes-hardware-error-lines` | what firmware-first error lines mean | `Machine check events logged` or APEI GHES excerpt |
| `edac-memory-ce-and-ue-lines-and-counters` | how to read EDAC corrected error counters | `EDAC MC0: 1 CE ... on ...` excerpt |
| `pcie-aer-error-report-lines` | how to read an AER report | `PCIe Bus Error: severity=...` excerpt |
| `iommu-fault-lines-intel-dmar-and-amd-vi` | how to find the device behind an IOMMU fault | `DRHD: handling fault status reg` or `IO_PAGE_FAULT` excerpt |
| `journald-corrupt-journal-files-verify-and-read` | how to check whether journal files are corrupt | not a log card (prose only) |
| `journald-rate-limit-and-size-limit-settings` | why a service's messages were suppressed | `Suppressed N messages from <unit>` excerpt |
| `sosreport-collect-low-impact-archive` | how to collect a sosreport from a loaded host | not a log card (prose only) |
| `supportconfig-collect-low-impact-archive` | how to collect a supportconfig on SLES with low impact | not a log card (prose only) |
| `nfs-hang-d-state-and-killable-waits` | why are NFS-blocked processes in D state without a hung-task report | `nfs: server ... not responding, still trying` excerpt (symptom only) |
| `nfs-client-evidence-nfsstat-ss-and-rpcdebug` | what evidence to collect from an NFS client with hung tasks | not a log card (prose only) |

## 8. Overall fetch ranking (NOT APPROVED)

| Rank | Item | Unlocks |
| - | - | - |
| 1 | Extend the man-check cache to the E5 tools on all 10 images (dmesg, sysctl, ps, vmstat, slabtop, journalctl on debian and sles, lspci, findmnt; then `nfs-utils`, `rasdaemon`, `mcelog`, `pciutils`, `sos`, `supportutils` packages and man pages) | the `man` tag and per-family rows in about 17 of 19 cards; claims 13, 29 (T050), 10, 18 (T051), 1 to 8 (T052), 1 to 3, 5, 6, 8 (T053), 6 to 9, 12 (T054) |
| 2 | Kernel files absent from the 7 tags: `fs/nfs`, `net/sunrpc` files, `kernel/watchdog_hld.c`, v4.18 RCU and IOMMU and MCE paths, `severity.c`, `printk.h`, `fs/proc/array.c`, `kernel/sysctl.c`, kernel `Documentation/` pages (sysrq, lockup-watchdogs, cgroup-v2, RCU stallwarn) | T054 claims 3 to 5; T050 claims 6, 12, 17, 20, 26; T051 claims 2, 5, 8, 23; rhel8 columns |
| 3 | `sos` and `supportutils` man pages and package payloads, plus one sample archive listing per family from the human | T053 claims 1 to 9 and the two postponed layout cards |

Items 4 to 6 (per-family kernel config values and sysctl defaults; vendor and standard documents for MCE, CPER, AER; journald defaults per image) are listed under each task.

# Backlog

Rules in `PROTOCOL.md`; decisions in `dev/adr/0004`, `0005` (vocabulary) and `0006` (project name). Tier L/M/H, points 1/2/3/5. Target x86_64. Deliverables: a deck of cards and skills. "Reshape" = convert an existing runbook into cards.

## Epics

| Epic | Name | Pts L / M / H |
| - | - | - |
| E0 | Repo restructure, naming, rules and skill-set decision | 6 / 0 / 15 |
| E1 | Card format, tooling and man-check | 1 / 14 / 6 |
| E14 | Cost control and pilot gate | 0 / 24 / 17 |
| E2 | Kernel crash dumps (pilot) | 0 / 11 / 8 |
| E15 | Log inspection (the daily work) | 0 / 36 / 33 |
| E3 | User-space cores and reverse engineering | 0 / 13 / 11 |
| E4 | Debug-artifact building expertise (no artifacts committed) | 0 / 8 / 8 |
| E5 | Evidence interpretation | 3 / 7 / 0 |
| E10 | Performance, tracing and process state | 0 / 28 / 0 |
| E11 | Platform services and forensics | 0 / 22 / 3 |
| E12 | Network, storage, NFS and cluster | 0 / 20 / 0 |
| E13 | Hardware and vendor | 0 / 8 / 0 |
| E9 | Skill map and skills over the cards | 0 / 20 / 4 |
| E6 | Verification | 1 / 9 / 45 |
| E7 | Leftover research triage | 0 / 0 / 2 |
| E8 | Close-out | 2 / 0 / 0 |

Human points are listed in Totals. Waves: W0 = E0; W1 = E1 and E14 tools; W2a = E2 (pilot); gate T079; W2b = E15 E3 E4 E5 E10-E13 in the priority order below; W3 = T078 then E9 and all skill tasks; W4 = E6; W5 = E8.
Optional input for H-heavy cards (T024 T025 T032 T034 T035 T040 T043 T124): human-built notebook fact sheets in `dev/research/`.

## Pilot and priority

Pilot slice: T010-T013, T016-T019, E2 (T020-T025), T095, T060, T090. The vocabulary rename (T007, T008) landed before the pilot cards were written, so no card task starts on the old names. T090 is exempt from needing T078. After the pilot, T079 is a stop/go gate: E3, E4, E5, E10-E13 and the E15 card tasks also need T079. After T079 run epics in this order: E15 (log inspection, the daily work), E3, E4, E5, then E10, E11, E12, E13 (E13 last); stop for an eval after E15 and E3. E15 is specified in `dev/log-inspection.md` and needs ADR 0007 approved first. Idea held for T079: settled at G3 on 2026-12-01 as full review of every weaker-tier card until the E15 eval stop, then the human re-decides on sampling; the skill skeleton is generated and the workflow written by hand (T172, T173).

## Tasks

| ID | Task | Tier | Pts | Needs | Done when |
| - | - | - | - | - | - |
| T001 | ADR: pivot to a card deck plus skills, card unit, release of the URL rule, man verification kept | H | 3 | - | `dev/adr/0004` written, human approves |
| T002 | Delete the T006 list, `github-setup.sh` and generated root files | L | 1 | T006 | listed paths gone, nothing else changed |
| T003 | Create `deck/`, `tools/`, `dev/`; `git mv` scripts to `tools/`, ADRs, glossary, AUDIT, SOURCES, research (git-ignored) to `dev/`; keep `skills/` and `docs/INSTALL.md`; ignore `dev/logs` | L | 2 | T002 | tree matches ADR |
| T004 | Rewrite `AGENTS.md` and `dev/GLOSSARY.md` for the deck, command tags, tiers, unfinished flag | H | 3 | T001 T003 | AGENTS under 70 lines, human approves |
| T005 | Update README (with the one-line deck description from ADR 0005), CONTRIBUTING, SECURITY, templates, CI paths | L | 1 | T003 T004 | links resolve, README says what the repo is |
| T006 | Skill-set decision: map each existing skill to keep, rework or delete; name new skills; list runbooks and skills to delete | H | 2 | T001 | decision list, human approves |
| T007 | ADR 0005: deck vocabulary from the card-collection analogy; topic renaming; keep the project name | H | 2 | T001 | ADR 0005 accepted, human approves |
| T008 | Apply ADR 0005: `corpus/` to `deck/`, chunk to record, `signals` to `symptoms`, `kind` to `type`, rename the six topics; update the tools and re-run their tests | H | 3 | T007 T011-T019 | validator, export, eval, tests and man-check all pass on the new names |
| T009 | Rename the project to `linux-support-magic-skills`: ADR 0006, repo files, upstream repository, origin URL | H | 2 | T007 | ADR 0006 accepted, repo renamed upstream, old URL redirects |
| T010 | Card spec: schema, 120-700 token limit, metadata header, per-command tags, stable ids, x86_64 field, record rules | H | 3 | T001 | `dev/card-spec.md` with 3 worked cards |
| T011 | Adapt validator to cards | M | 3 | T010 | passes examples, fails 5 seeded defects |
| T012 | Index export tool: one JSONL record per card, context header, deterministic | M | 3 | T010 | rerun gives identical bytes |
| T013 | Retrieval eval harness: question format, stdlib BM25 baseline, recall@k | M | 3 | T010 T012 | runs on 3 sample questions |
| T014 | CI: validate, export determinism, eval smoke | L | 1 | T011 T012 T013 | workflow green |
| T015 | Design man-check: meaning of `man` tag, per-family container method, what is out of scope (sysctl and kernel facts), report format | H | 3 | T010 | `dev/man-check.md` |
| T016 | Implement `tools/check-man`: extract commands from cards, verify tool and flags per family image, write report, propose tags | M | 3 | T015 T011 | report on 5 sample cards matches hand check |
| T017 | Research audit: read all of `dev/research` once; per file give relevance, defects (errors, distro-specific claims, gaps), disposition (port, rework, drop) and a fix list in `dev/research-audit.md` | H | 3 | T003 | every research file has a verdict |
| T018 | Convert tool `tools/convert`: runbooks and research files to card drafts (map front matter, fold sections into Commands, split at 700 tokens, flag ambiguities for review) | M | 3 | T010 T011 | converts 3 sample files, drafts validate except flagged fields |
| T019 | Task prompt tool `tools/task`: print the task row, its dependencies, the card spec and only the named research file (about 2k tokens) | M | 2 | T010 | output for 3 tasks under 2.5k tokens |
| T079 | Pilot gate: from logs compute cost per task and tier, review the first 20 cards for error rate, decide on adaptive review and skill scaffolding, write `dev/pilot-report.md` | H | 2 | T060 T090 | human go or no-go |
| T020 | Cards: kdump artifacts, vmcoreinfo, makedumpfile levels, dump formats, kdump failures (reshape 3 kdump runbooks plus research 05_02) | M | 3 | T010 | 4 cards validate |
| T021 | Cards: vmcore and symbol matching, debuginfo packages per family (reshape 2 runbooks) | M | 2 | T010 | 2 cards validate |
| T022 | Cards: crash bootstrap and triage (log, bt, ps, foreach UN, mod, sys) | M | 3 | T010 | 3 cards validate |
| T023 | Cards: crash data inspection (kmem, struct, rd, vm, files, net, dis, sym) | M | 3 | T022 | 3 cards validate |
| T024 | Cards: kernel version traps (`state`/`__state`, list and rbtree iteration, layout changes) and drgn recipes that run | H | 5 | T010 | 3 cards validate |
| T025 | Cards: oops and panic decoding (Code, RIP, addr2line, faddr2line, decode_stacktrace) and taint flags | H | 3 | T010 | 3 cards validate |
| T030 | Cards: core dump generation, config and retrieval (core_pattern, ulimit, systemd-coredump, apport, abrt, coredumpctl) | M | 3 | T010 | 3 cards validate |
| T031 | Cards: gdb on core files (bt full, threads, sharedlibrary, sysroot, solib mismatch) | M | 3 | T010 | 3 cards validate |
| T032 | Cards: DWARF, build-id and debuginfod mapping across families | H | 3 | T010 | 3 cards validate |
| T033 | Cards: ELF and toolchain basics (readelf, nm, objdump, strip, symbols) | M | 2 | T010 | 3 cards validate |
| T034 | Cards: x86_64 ABI and disassembly reading at a crash | H | 5 | T010 | 4 cards validate |
| T035 | Cards: stripped and PIE binary rebase, signal triage (si_code, fault address) | H | 3 | T031 | 3 cards validate |
| T036 | Cards: heap corruption clues, glibc abort messages, sanitizer and valgrind output | M | 3 | T031 | 3 cards validate |
| T037 | Cards: strace and ltrace output as post-mortem evidence | M | 2 | T010 | 2 cards validate |
| T040 | Cards: kernel debug config (DEBUG_INFO, DWARF, BTF, kallsyms, unwinder, lockdep, KASAN, kmemleak costs) | H | 5 | T010 | 4 cards validate |
| T041 | Cards: distro debug flavors and debuginfo outputs per family | M | 3 | T010 | 3 cards validate |
| T042 | Cards: building userland with debuginfo (rpmbuild, debuild, flags, separate debug files, build-id links) | M | 3 | T010 | 3 cards validate |
| T043 | Cards: out-of-tree module symbols, reproducing a crashed kernel's build environment | H | 3 | T010 | 2 cards validate |
| T044 | Cards: perf.data and trace-cmd data as offline artifacts | M | 2 | T010 | 2 cards validate |
| T050 | Reshape 6 runbooks into cards: sysrq capture, hung task, CPU lockup, RCU, OOM, slab clues | L | 2 | T010 | 6 cards validate |
| T051 | Cards from research: MCE and EDAC, PCIe AER, DMAR and IOMMU log decode | M | 3 | T010 | 3 cards validate |
| T052 | Cards from research: journald corruption and limits (boot logs moved to T153 and T159) | M | 2 | T010 | 2 cards validate |
| T053 | Reshape sos and supportconfig runbooks into cards | L | 1 | T010 | 2 cards validate |
| T054 | Cards from research: NFS and SunRPC D-state evidence | M | 2 | T010 | 2 cards validate |
| T100 | Human: build notebooks and export fact sheets for sysstat and sar, procfs and sysfs, benchmarking tools (fio, iperf3, sysbench, stress-ng) into `dev/research/` Postponed 2026-12-02: only the fio and sysfs sheets are still needed. | human | 2 | - | sheets saved |
| T101 | Cards: performance method (USE, run queue, saturation), live tools (vmstat, iostat, mpstat, pidstat), PSI, NUMA and perf c2c (port research 04_03 04_04) | M | 3 | T010 | 7 cards validate |
| T102 | Cards: sysstat archives (sar -f, sadf export, saN files, reading peaks) | M | 3 | T010 | 5 cards validate |
| T103 | Cards: bpftrace and BCC (handling, one-liners, overhead, availability, lockdown) (port 04_01 04_02) | M | 3 | T010 | 5 cards validate |
| T104 | Cards: benchmarking (fio, iperf3, sysbench, stress-ng; method, pitfalls) | M | 3 | T010 | 4 cards validate; fio card postponed (needs the T100 fio sheet) |
| T105 | Cards: procfs and sysfs inspection (per-process and system files, parsing pitfalls) | M | 3 | T010 | 4 cards validate; sysfs card postponed (needs the T100 sysfs sheet) |
| T106 | Cards: stuck processes and D state (stack, wchan, strace -p, lsof, fuser, NFS and storage wait causes) (port 04_05 11_01) | M | 3 | T010 | 4 cards validate |
| T120 | Cards: systemd investigation (boot chain, emergency mode and fstab, unit failures, analyze) (port 06_01 06_02) | M | 3 | T010 | 4 cards validate |
| T121 | Cards: access control forensics (SELinux AVC and dontaudit, AppArmor, kauditd backlog, SSSD and PAM latency) (port 08_*) | M | 3 | T010 | 4 cards validate |
| T122 | Cards: package and livepatch forensics (history, RPM database, solver conflicts, kpatch and livepatch state) (port 07_* 12_04) | M | 3 | T010 | 5 cards validate |
| T123 | Cards: time, DNS and TLS (chrony drift, glibc DNS, resolved, crypto policies) (port 09_*) | M | 3 | T010 | 4 cards validate |
| T124 | Cards: vendor escalation package (support state, evidence bundle, what each vendor needs) | H | 3 | T010 T025 | 2 cards validate |
| T130 | Cards: network drops (NIC counters, softnet, conntrack, rp_filter, PMTU, dropwatch) (port 01_*) | M | 3 | T010 | 6 cards validate; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T131 | Cards: storage latency and evidence (blk-mq and btt, multipath, NVMe-oF, XFS metadump, Btrfs space) (port 02_08-02_11 12_02) | M | 3 | T010 | 6 cards validate; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T132 | Cards: NFS (SunRPC, ESTALE, NFSv4 grace, mountstats, mount options) (port 11_*) | M | 3 | T010 | 6 cards validate (3 in T132, 3 in T132b after the second survey); `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T133 | Cards: HA cluster (Corosync, quorum, STONITH loops, SBD, DLM; pcs vs crm) (port 03_*) | M | 3 | T010 | 7 cards validate (written in T133 after the second survey); `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T140 | Cards: GPU, HPC and fabric (Xid paraphrased, DCGM, InfiniBand, RoCE, IOMMU, CXL) (port 10_*) | M | 3 | T010 | 7 cards validate |
| T142 | Cards: BMC and SEL, SMART and NVMe telemetry, enclosure LEDs (port 02_04-02_07) | M | 3 | T010 | 4 cards validate |
| T090 | Rework `kernel-crash-analysis` over E2 cards (generated references) | M | 2 | T006 T020-T025 T095 | validates, `skills-ref` ok |
| T091 | New skill `user-core-analysis` over E3 cards | M | 2 | T006 T030-T037 | validates, `skills-ref` ok |
| T092 | New skill `debug-artifact-building` over E4 cards | M | 2 | T006 T040-T044 | validates, `skills-ref` ok |
| T093 | New skill `kernel-oops-triage` over oops, fault-line and taint cards | M | 2 | T006 T025 T156 | validates, `skills-ref` ok |
| T094 | Rework `kernel-hang-analysis` over hung-task, lockup, RCU, NFS and kauditd cards | M | 2 | T006 T050 T054 | validates, `skills-ref` ok |
| T096 | New skill `hardware-memory-evidence` over OOM, slab, MCE, EDAC, AER, DMAR, BMC, SMART and NVMe cards | M | 2 | T006 T050 T051 T142 | validates, `skills-ref` ok |
| T097 | New skill `support-archive-reading` over sos, supportconfig and journald cards | M | 2 | T006 T052 T053 T153 | validates, `skills-ref` ok |
| T095 | Adapt skill-reference build and `install.sh` to cards and `tools/` | M | 3 | T006 T012 | skills install from tarball offline |
| T107 | New skill `performance-measurement` over E10 cards | M | 2 | T006 T101 T102 | validates, `skills-ref` ok |
| T108 | New skill `bpftrace-bcc-tracing` | M | 2 | T006 T103 | validates, `skills-ref` ok |
| T109 | New skill `benchmarking` | M | 2 | T006 T104 | validates, `skills-ref` ok |
| T110 | New skill `procfs-sysfs-inspection` | M | 2 | T006 T105 | validates, `skills-ref` ok |
| T111 | New skill `stuck-process-debugging` | M | 2 | T006 T106 | validates, `skills-ref` ok |
| T125 | New skill `systemd-investigation` | M | 2 | T006 T120 T052 T159 | validates, `skills-ref` ok |
| T126 | New skill `access-control-forensics` | M | 2 | T006 T121 | validates, `skills-ref` ok |
| T127 | New skill `package-and-livepatch-forensics` | M | 2 | T006 T122 | validates, `skills-ref` ok |
| T128 | New skill `time-dns-tls` | M | 2 | T006 T123 | validates, `skills-ref` ok |
| T129 | New skill `vendor-escalation-package` | M | 2 | T006 T124 | validates, `skills-ref` ok |
| T134 | New skill `network-drop-analysis` | M | 2 | T006 T130 | built over 10 cards; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T135 | New skill `storage-latency-analysis` | M | 2 | T006 T131 | built over 11 cards; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T136 | New skill `nfs-analysis` | M | 2 | T006 T132 | built over 8 cards (5 in T136, reworked in T136b); `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T137 | New skill `ha-cluster-analysis` | M | 2 | T006 T133 | built over 7 cards; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b |
| T141 | New skill `gpu-hpc-fabric` | M | 2 | T006 T140 | validates, `skills-ref` ok |
| T150 | Log inspection gap analysis and design: coverage count, accuracy design, check-kmsg spec, backlog changes (`dev/log-inspection.md`) | H | 3 | - | document written, human reads it |
| T151 | ADR 0007: topic `system-log`, skill `log-triage`, recovery of deleted log-reading content | H | 1 | T150 | ADR 0007 accepted, human approves |
| T152 | Add topic `system-log` to schema and tools (`_lib`, card spec, convert topic map, tests) | M | 2 | T151 | validator accepts a card in the new topic, tests pass |
| T153 | Cards: log sources and retrieval per family and release (journal persistence, rotated files, another host's journal, rsyslog and journald, `-b -1`); input `dev/research/recovered/boot-log-analysis.md` | H | 3 | T151 T152 | 4 cards validate |
| T154 | Cards: timestamps and timelines (`dmesg -T` drift, monotonic against wall clock, boot id, clock jumps, merging several logs) | M | 3 | T151 T152 | 3 cards validate |
| T155 | Cards: filtering and counting recipes (`journalctl -p -u -k -g --since --until`, grep and awk on `/var/log/messages`, top messages, deduplication) | M | 3 | T151 T152 | 3 cards validate |
| T156 | Cards: kernel fault lines (segfault line to library offset, page-fault error code, general protection fault, `kernel BUG at`), each checked against kernel source per release | H | 5 | T151 T152 T163 | 4 cards validate, kmsg-check report attached |
| T157 | Cards: storage and filesystem log lines (I/O error, SCSI sense, NVMe timeout and reset, ext4 and XFS errors, multipath); inputs `dev/research/recovered/` filesystem, multipath, block-io files | M | 3 | T151 T152 T163 | 5 cards validate |
| T158 | Cards: network and link log lines (link and bond changes, `NETDEV WATCHDOG`, conntrack full, martian source, TCP memory) | M | 3 | T151 T152 T163 | 4 cards validate |
| T159 | Cards: service and boot log lines (unit result strings, start limit, watchdog, emergency mode, initramfs); inputs `dev/research/recovered/` boot and initramfs files | M | 3 | T151 T152 T163 | 4 cards validate |
| T160 | Cards: security and auth log lines (sshd, PAM, sudo, faillock, audit record fields) | M | 3 | T151 T152 T163 | 4 cards validate |
| T161 | Cards: benign-looking noise against actionable lines; every claim carries a primary source | H | 3 | T151 T152 T163 | 4 cards validate |
| T162 | Cards: reading method (first error against cascade, suppressed and rate-limited messages, ring-buffer wrap, dmesg from a vmcore) | H | 3 | T151 T152 | 3 cards validate |
| T163 | Implement `tools/check-kmsg` from the spec in `dev/log-inspection.md` | M | 5 | T164 T016 | report on 5 sample cards matches a hand check |
| T164 | Spec for check-kmsg: sources, release bases from package metadata, format to pattern, report, limits | H | 2 | T150 | section in `dev/log-inspection.md` |
| T165 | Extend `tools/eval.py`: questions may be raw log excerpts; normaliser for timestamps, hosts, pids, addresses; recall per log class | M | 3 | T013 | runs on 10 log-line questions, per-class report |
| T166 | Fixtures: 20 synthetic incident logs with expectation files (5 noise-only, 5 multi-subsystem, 2 with injected instructions); lines verified by check-kmsg | M | 3 | T163 | fixtures pass the checker |
| T167 | Evaluate log inspection at three levels, run triage on the fixtures with the small model, grade by rubric, write `dev/log-eval-report.md` | H | 4 | T165 T166 T153-T162 | targets met or a fix list logged |
| T168 | New skill `log-triage` | M | 2 | T151 T078 | validates, `skills-ref` ok |
| T169 | Review E15 cards (same scope as T060, plus the check-kmsg report) | H | 5 | T016 T163 T153-T162 T176 T177 | verdict per card logged |
| T170 | Review skill `log-triage` (same scope as T069) | H | 2 | T168 | verdict logged |
| T171 | Human, optional and **postponed** (2026-11-30): list your 20 most frequent log lines or patterns; a few redacted real logs kept outside git | human | 2 | - | list saved in `dev/research/` |
| T172 | Design `tools/skeleton`: what is generated into a skill's SKILL.md (front matter, the list of dealt cards, the standard rules lines for CONFIRM and unverified) and what stays by hand; rule that Gotchas point to card ids and never restate card facts; write `dev/skeleton.md` | H | 2 | T079 | design written, human reads |
| T173 | Implement `tools/skeleton` and `tools/test_skeleton.py` from T172 | M | 3 | T172 | output validates, tests pass |
| T174 | Remove the stale `reviewed: true` rule and two stale Gotchas from the kernel-hang-analysis and kernel-crash-analysis SKILL.md | L | 1 | T079 | no `reviewed:` text in any skill |
| T175 | Correct two worked-example lines in `dev/card-spec.md` (one human-authorized edit) | L | 1 | T079 | two lines changed, validator unchanged |
| T176 | `tools/check-man`: match subcommand flags only inside that subcommand's help; add `tools/test_man.py` | M | 2 | T016 | zypper search -s no longer confirmed, tests pass |
| T177 | Extend `tools/kmsg-check/sources.txt` for the E15 message families and list the files for the human's `--fetch` | H | 2 | T163 | entries added, fetch list written, tests pass |
| T178 | Update PROTOCOL.md (review decisions) and EXECUTION.md (E15 runs); register T172 to T178 | M | 2 | T079 | docs consistent, totals recounted |
| T060 | Review E2 cards: facts, version traps, safety, commands the man-check could not confirm; log a verdict | H | 5 | T016 T020-T025 | verdict per card logged |
| T061 | Review E3 cards (same scope as T060) | H | 5 | T016 T030-T037 | verdict per card logged |
| T062 | Review E4 cards (same scope as T060) | H | 4 | T016 T040-T044 | verdict per card logged |
| T063 | Review E5 cards (same scope as T060) | H | 3 | T016 T050-T054 | verdict per card logged |
| T064 | Write 12+ retrieval questions per epic E2-E5 with expected cards | M | 3 | T020-T054 | questions validate |
| T065 | Review E2-E5 question set, run baseline, analyze misses, list card fixes (core checkpoint) | H | 3 | T064 T013 | fix list logged |
| T066 | Apply card and skill fixes from all review and eval tasks (two passes: after card reviews, after skill reviews); flag complex ones up | M | 3 | T060-T065 T069 T071-T076 | fixes applied, validator green |
| T067 | Re-run validate, man-check, export, eval; verification report in `dev/logs` | L | 1 | T066 | report written |
| T068 | Optional: human spot-check of 10 random cards | human | 1 | T067 | notes logged |
| T069 | Review skills (E9): workflow, gotchas, unverified-command warnings, description triggering, routing scenarios | H | 3 | T090-T097 | verdict per skill logged |
| T072 | Review E10 cards (same scope as T060) | H | 5 | T016 T101-T106 | verdict per card logged |
| T073 | Review E11 cards (same scope as T060) | H | 4 | T016 T120-T124 | verdict per card logged |
| T074 | Review E12 cards (same scope as T060) | H | 4 | T016 T130-T133 | verdict per card logged |
| T075 | Review E13 cards (same scope as T060) | H | 3 | T016 T140 T142 | verdict per card logged |
| T076 | Review all new skills of E10-E13 (same scope as T069) | H | 4 | T107-T111 T125-T129 T134-T137 T141 | verdict per skill logged |
| T077 | Write 12+ retrieval questions per new epic E10-E13 plus 3 routing scenarios per skill (all 22) | M | 3 | T101-T142 T090-T097 T107-T141 | questions validate |
| T071 | Review the T077 set, run baseline, analyze misses, list fixes | H | 2 | T077 T013 | fix list logged |
| T078 | Skill map: assign every card to the skills that bundle it (a card may sit in several); merge or split skills where overlap demands; write `dev/skill-map.md` | H | 2 | all card tasks T153-T162 | map approved by human; all skill tasks also need this |
| T070 | Triage leftover research files (not mapped to any task) into cards or drop; log each | H | 2 | T067 | every research file has a decision |
| T080 | Push; set repo description and topics with `gh` (one-off, no script kept) | human | 1 | T067 | remote updated |
| T081 | Remove `dev/research` after the port, with a human's yes | L | 1 | T080 | folder gone |
| T082 | Remove `runbooks/` once all cards are approved, with a human's yes | L | 1 | T067 | folder gone, no card or skill references it |
| T190 | Worker brief and four prompt templates (`dev/worker-brief.md`, `dev/backlog/templates/`) | H | 2 | T079 | files written, human reads |
| T191 | Design of `tools/taskcommit` (`dev/taskcommit.md`) | H | 2 | T079 | design written, human reads |
| T192 | Implement `tools/taskcommit` and `tools/test_taskcommit.py` | M | 3 | T191 | tests pass on temporary repositories |
| T193 | Two-pass review trial: an M runner executes the claims table of an epic on the fixture kit, an H reviewer judges the disagreements; compare cost with the single-pass reviews | H | 3 | T192 T194 and the next card epic | cost comparison logged |
| T194 | Fixture kit `tools/fixtures/` for tiny test programs and cores | M | 3 | T079 | kit builds on a host with gcc, tests pass |
| T195 | Update `PROTOCOL.md` and `EXECUTION.md`, register T190 to T196, add `dev/decisions.md` | M | 2 | T190 T191 | docs consistent, totals recounted |
| T196 | Retrieval questions for every card without one (E15, E3 and pilot cards) and a recall report | M | 3 | T165 | questions validate, recall reported per topic and class |
| T197 | Design of workflow v3: lane-brief block markers for surveys, claims-table columns with a page quote, lane-cost line in merged logs, mkmanifest spec, new template rules (card at 560 tokens or fewer, reply at 8 lines or fewer, writer self-check); edits the writer, reviewer, dispatch and survey templates | H | 2 | T190 T195 T193 | design doc and templates written |
| T198 | Tool tools/lane-brief with tests | M | 2 | T197 | tests pass |
| T199 | Tool tools/claimcheck with tests | M | 2 | T197 | tests pass |
| T200 | tools/eval.py --baseline and tools/export.py --cards-dir with tests | M | 2 | T197 | tests pass |
| T201 | tools/taskcommit keeps lane costs when it merges logs; tool tools/mkmanifest; tests | M | 3 | T197 | tests pass |
| T202 | Review of the workflow v3 design and tools | H | 3 | T197 T198 T199 T200 T201 | verdict per tool logged |

## Totals

149 tasks. Points: H 152 (49 tasks), M 220 (85 tasks), L 13 (11 tasks), human 6 (4 tasks).

# Pilot report (T079, gate G3)

Author: strongest tier, 2026-12-01. Inputs: `dev/logs/T060.md`, the T060 tables in `dev/AUDIT.md`, the five change tables of the M-tier workers, the cost table made from the task logs, `dev/backlog/INDEX.md`, `EXECUTION.md`, `PROTOCOL.md`. Everything below was computed from those files; nothing is from memory. The current deck validates with 0 errors and 20 warnings (17 size, 3 mixed-row), run in this task with `tools/validate.py`.

The pilot slice is the 19 cards of epic E2 (kdump, crash, drgn, oops, taint, debuginfo). The scratch reports in `/tmp/opencode/rev/` are not part of the repository and may disappear.

## 1. Error rate and recurring defect classes

Headline numbers, counted from `T060.md` and the AUDIT table `T060 review of the 18 pilot cards`:

| Measure | Count | How counted |
| - | - | - |
| Cards in the pilot | 19 | E2 cards in the deck |
| Cards reviewed | 18 | verdicts 1 to 18 in T060; the 19th, `kernel-taint-flags-decode`, has NO verdict |
| Cards that needed at least one correction | 18 | all 18 verdicts are `fixed`; every card id appears in the AUDIT table |
| Cards approved untouched | 0 | no `approved` verdict |
| Cards rejected | 0 | the policy was considered for `crash-files-and-network` and not applied |
| Cards with a high-severity defect | 11 | my reading, see below |
| Individual claims changed | 70 table rows | rows of the AUDIT T060 table; see the counting note |

High-severity means: a wrong command meaning, a wrong action, or a wrong fact that sends an engineer the wrong way. The AUDIT table has no severity column, so this label is my judgement from its text. By the strictest reading (the AUDIT finding itself says "Wrong" or "Reversed") only 5 cards qualify: `kdump-failure-modes`, `read-kernel-release-from-vmcore`, `crash-files-and-network`, `crash-disassemble-and-symbols`, `oops-saved-log-decode-script`. The 11 cards:

- `kdump-failure-modes`: said the dump path is not created on RHEL 8 and 9 and the save fails silently (wrong: the capture kernel runs `mkdir -p`); named a marker file `dump-incomplete` that RHEL does not leave; blamed a missing path for a service that is not operational.
- `read-kernel-release-from-vmcore`: "release equals the debuginfo package version, so the symbols match" is wrong; the formats differ and an equal release does not prove the same build.
- `crash-bootstrap-and-symbol-check`: advised comparing release strings and package versions when `--build-id` is missing (not valid); said a wrong vmlinux can still print a plausible stack (crash compares the banner at startup).
- `crash-triage-first-commands`: `bt -a` described as reading every CPU (it prints the task active on each CPU); `mod` credited with trust information that comes from `sys -t`; `foreach UN ps -m` mis-described.
- `crash-blocked-task-forensics`: crash states given as `D`, `R`, `S`, `Z` (crash prints `UN`, `RU`, `IN`, `ZO`); `ps -m` called memory information (it is time since last run).
- `crash-inspect-memory-and-structs`: `rd -s`, `rd -a`, `kmem -p`, `vm -p` meanings wrong; a filter utility that crash does not ship.
- `crash-files-and-network`: `net -a` called sockets (it is the ARP cache); `net -n <PID>` called sockets (it lists network devices); `dev -p` called block devices (it is the PCI list); a socket state shown by a command that has no state column.
- `crash-disassemble-and-symbols`: `dis -r` backwards, `dis -l` interleaving source (both wrong); stale-vmlinux pitfall reversed (the instructions are real, the names are wrong).
- `symbols-must-match-the-dump`: SLES `/boot/vmlinux-<KVER>.gz` named as holding the symbols (no DWARF; the `.debug` file in the debuginfo package does); a near-miss vmlinux said to open without complaint.
- `debuginfo-package-per-family`: Ubuntu `-dbg` said to be in the normal archive (it is `-dbgsym` in ddebs); `rpm -q` and `dpkg -s` offered as availability checks (they see installed packages only).
- `oops-saved-log-decode-script`: the one-argument form said to work on all releases (4.18 and up to 5.4 need the second argument); `-r` said to work everywhere (5.9 and later); "moves each address back one byte" wrong before 7.1.

Not counted as high: `oops-address-to-source-line` (headline boundary at 5.14 instead of between 5.1 and 5.2; every supported release is either 4.18 or at least 5.14, so no supported release sits in the wrong gap), the `drgn` cards (missing caveats, `validate_list` raises instead of reporting), `makedumpfile-dump-levels` (statements with no source; none proven wrong), `kdump-capture-chain` (wrong companion file names), `vmcoreinfo-note-contents`, `task-struct-state-field-rename`.

Counting note for the claims. The table has 70 rows (counted by script on the rows under the T060 heading). One row (the old oops-headline row) repeats another row, so there are 69 distinct changes. A row can hold more than one claim, so the row count under-counts claims. The 70 rows split as: 64 rows record a defect in the card as the first author wrote it, 3 rows record content that an edit removed or damaged (two restored in T060, one left dropped), 3 rows are not corrections (a kept wording, a note about an unchecked gap, the duplicate).

Recurring classes (one primary class per row; counts add up to 70):

| Class | Rows | Example |
| - | - | - |
| Command, flag or tool behaviour stated wrongly | 24 | `net -a` called a socket list; it is the ARP cache |
| Invented or unsupported statement, no source | 11 | `-d 31` described as dropping specific page classes; "a supplied utility" to filter `kmem -p` |
| Version or family boundary wrong | 8 | oops headline changed "at 5.14"; it changed between 5.1 and 5.2 |
| Claim stated as universal, or vague | 7 | `decode_stacktrace.sh <VMLINUX> < <OOPS_FILE>` "works for all releases" |
| Path, package or repository wrong | 6 | `/boot/vmlinux-<KVER>.gz` holds the SLES symbols |
| Reversed or false logic | 6 | a stale vmlinux "looks right and is wrong" (reversed) |
| Edit damage (correct content cut) | 3 | `task_iterator` line cut because the report had not rechecked it |
| Tag stronger than the evidence | 2 | three `ls -l <path>` rows tagged `man`; `zypper search -s` tagged `man` |
| Not a correction | 3 | kept wording; a gap note; a duplicate row |

Where the evidence for the 70 rows comes from: 21 rows cite only a local check made in T060 (crash 9.0.3 `crash -h <command>`, the kmsg cache, the man cache); 33 cite only a previous-session report that rests on network access and was not re-run; 4 cite both; 12 cite neither (cuts and wording). The command-meaning class is the best supported: 18 of its 24 rows were checked against the local `crash -h` text. Most version, family, path and packaging corrections rest on the network-derived reports.

Limits, stated plainly:

- The sample is 19 cards, all in one corner of the deck (kernel dump tooling), which is dense in commands, flags and version rules. Other topics may differ; nothing here measures them.
- All 19 cards were written by the strongest tier. The measured rate is the rate of the strongest tier's unreviewed writing. It is NOT the M-tier rate. Nothing in the pilot measures the M-tier rate: L1, L2, M1b, M2 and M3 ran on the strongest tier, and the five M-tier workers of this session only applied fixes from reports.
- The defects were found by comparing the cards with the previous session's reports, and T060 re-checked about a third of the rows locally. The rate is a lower bound: the taint card has no verdict, and section 5 lists claims nobody could check.
- With 18 of 18 cards corrected, the pilot cannot give a precise rate, only that a clean first draft was not seen once.

## 2. Cost

Numbers are from `/tmp/opencode/rev/pilot-cost.md`, made from the 32 task logs `T001` to `T025`, `T090`, `T095`, `T150`, `T151`, `T163`, `T164`, `T165` (T060 and T079 are not in it). Each cost line is the worker's own estimate in tokens.

| Tier assigned in INDEX | Logs | With a cost line | Input | Output | Sum |
| - | - | - | - | - | - |
| L | 4 | 4 | 128000 | 22000 | 150000 |
| M | 14 | 11 | 346000 | 134600 | 480600 |
| H | 14 | 10 | 470000 | 95000 | 565000 |
| All | 32 | 25 | 944000 | 251600 | 1195600 |

Logs with no cost line: T001, T006, T010, T015 (H) and T021, T022, T023 (M). The T020 line covers T020 to T023 together (13 cards), so those three are inside it. T164 states 0 because it was written with T150. T016 states a cumulative figure for the task and its fix. For the 19 pilot cards: writing is T020 (90000 in, 30000 out, four tasks), T024 (60000, 9000) and T025 (60000, 9000); the review T060 states in=175000 out=24000, an estimate of the review only. The five M-tier edit workers, the three lane reports and the review of the previous session have no cost figure at all.

The distortion, exactly:

- L1, L2, M1b, M2 and M3 ran on the strongest tier. There is no real L-tier cost and no real M-tier cost in these numbers. The "L" and "M" rows are what the strongest tier spent on tasks labelled L and M. No comparison between tiers is made here, and none should be drawn from the table.
- All cost lines are estimates written by the workers, not figures from the harness or the provider.
- In the previous session the three lane reports, the edits and the review all ran as `general` subagents. In this session the T060 edits ran as complexity-medium and complexity-low agents and the review as complexity-high, and the orchestrator saw no usage figure. The cost of this resume run is unmeasured; the T060 log gives an estimate of the review only.
- This task (T079) is also an estimate (see its log).

No cost per card or per tier is computed, because the data does not support it: batched cost lines, missing lines, and mislabelled tiers. To measure it, each task would need its own session on the tier it is labelled with, the provider's usage figure copied into the log at the end of the task, one cost line per task and per role (writer, fixer, reviewer), and the real tier named in the log header.

## 3. Tooling findings

1. `tools/check-man` prompt bug: rows starting with `crash> ` were treated as the tool `crash`, and 22 session rows were wrongly proposed `man` (found in T016's follow-up). Fixed. T060 confirmed all 37 such rows are now `not-checkable` with the reason "interactive session prompt".
2. `tools/check-kmsg` symptom bug: fixed earlier. The T163 log does not describe it and it was not re-verified here.
3. The oops headline error: the card Pitfall and the AUDIT entry said the wording changed at 5.14; it changed between 5.1 and 5.2. Fixed in both. `check-kmsg` found it as `changed` at v4.18, but it cannot place the boundary: its cache has v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 and no v5.1 or v5.2. The 5.1 to 5.2 statement still rests on a network read of the previous session.
4. Three `ls -l <path>` rows were tagged `man`. The tag only proves that `ls` exists, not that the path is right. Lowered to `unverified` (T060).
5. `check-man` false positive on a subcommand's flags: `zypper search -s` was "confirmed" because the global `-s` (`--table-style`) appears in the zypper help; the tool matches a flag anywhere in the help text. The row was lowered by hand; the tool is unchanged.
6. The validator warning "`all` row mixed with family rows" fires on 3 cards (`symbols-must-match-the-dump`, `kdump-capture-chain`, `kdump-failure-modes`), where the `all` row is a command identical everywhere and the family rows are different config paths. Proposed rule: warn only when a family row repeats the same command as an `all` row. PROPOSAL ONLY, NOT APPLIED; human decision.
7. The 700-token cap. By the validator, 17 of the 19 cards are over the 600 warning level, and 6 are at 690 or more: `crash-files-and-network` 697, `crash-disassemble-and-symbols` 696, `symbols-must-match-the-dump` 698, `drgn-list-uninterruptible-tasks-in-vmcore` 698, `drgn-walk-lists-rbtrees-and-vmas` 699, `debuginfo-package-per-family` 694. Workers dropped content to fit: the `for_each_vma` import row and sample in `drgn-walk-lists-rbtrees-and-vmas`, the `decodecode` row and two lines in `oops-saved-log-decode-script`, the `n/a` rows for rhel8 and rhel10 in `debuginfo-package-per-family` (the distro-coverage rule is met only by narrowing `releases`), a summary sentence in `kdump-capture-chain`, a merged line in `drgn-list-uninterruptible-tasks-in-vmcore`. This suggests the cap and honest caveats pull against each other: a corrected claim, with its release rows and its "unverified" line, is longer than the vague claim it replaces. The 600 warning has stopped carrying signal (it fires on almost every card).
8. `tools/check-man` checks flags and tool presence, never meaning. Class "command meaning wrong" is the largest class (24 rows) and the tool cannot see it.
9. The local `crash -h <command>` text (crash 9.0.3 on the review host) was the best offline source for crash command meaning: 19 AUDIT rows cite it. It needs no dump and no network.
10. `skills-ref` was not re-run this session: it is not installed locally. It passed last session when installed as CI does (reported, not re-checked).
11. New in T079, found by reading: `skills/kernel-crash-analysis/SKILL.md` still carries two Gotchas the cards corrected. Line 39: "Debian and Ubuntu name the dump `dump.<TS>`, not `vmcore`" (the cards removed it as unchecked). Line 41: "otherwise compare release strings and package versions" (T060 found it not valid). Nothing was edited; this is the same kind of defect as the fixed `reviewed: true` rule, and `skills/kernel-hang-analysis/SKILL.md` line 28 still has that rule.
12. Order of events in the pilot: the 13 cards of T020 to T023 were committed to `deck/cards/` and `deck/index.jsonl` (commit `41dde6b`) before the T060 verdicts (commit `ad21669`). The review gate says weaker-tier work enters the deck after the verdict.

## 4. Decisions for the human

### (a) Review depth: every M-tier card, or sampling

Options: (1) the strongest tier reviews every card; (2) sampling, with a switch to full review at the first high-severity defect; (3) full review for command-dense and version-dense cards, sampling for the rest.

What the measured rate justifies: do not skip review of cards written from tool semantics, versions and per-family packaging; the pilot had 0 clean cards of 18 and 11 with a high-severity defect. What it does NOT justify: any statement about the M-tier rate, any sampling fraction, or any claim that reviewed cards are now right (T060 fixed what it could check; section 5 lists what it could not).

Recommendation: option 1 for the first M-written batches (E15, then E3). Treat the reviews of those batches as the first real measurement of an M-tier rate; log per card the class of each defect. Decide on option 3 only after one full-reviewed batch of at least 10 M cards; the batch size is my judgement, not derived from data.

### (b) Skill skeletons: generated or by hand

Evidence: the false `reviewed: true` rule sat in `kernel-crash-analysis` and is still in `kernel-hang-analysis` line 28; two hand-written Gotchas in `kernel-crash-analysis` contradict corrected cards (finding 11); `tools/build.py` already generates the `references/` copies from `references.txt`.

Options: (1) all by hand; (2) skeleton generated (front matter, the list of dealt cards, the standard rules lines for CONFIRM and "unverified"), workflow and "done when" lines by hand; (3) fully generated.

Recommendation: option 2, with one rule: a skill's Gotchas may point to card ids but not restate facts that a card holds, so a corrected card cannot leave a stale second copy. Review of every skill (T069 and T076) stays.

### (c) Go or no-go per epic

Conditions apply to all: nothing starts before G3, and the review-gate points in (d) are settled first. Do not start any epic from this report.

- E15 (log inspection, 38 cards): GO, first. Conditions: every message claim checked by `tools/check-kmsg` against the release base (T156 and the other card tasks already require this); the check-kmsg cache gaps (no v5.1 or v5.2) are accepted or the network question below is answered; every claim has a primary source (T161); T169 reviews every card in full.
- E3 (user-space cores and reverse engineering): GO after the E15 eval stop, as INDEX orders. Conditions: reviewers check command meaning against the tool's local help (the man cache holds only the tools the pilot cards use, among them gdb and readelf; extending it means building it again from container images, which is the network question below); per-family facts (core_pattern handlers, debuginfod, build-id mapping in T030 and T032) need a source named in the task, because per-family facts were the weak class in the pilot.
- E4 (debug-artifact building): NO-GO now. Its facts are the ones the pilot could not check: repository ids, ddebs, SLES 15 SP7 and 16 debuginfo, package companions. Go when the human decides how those facts are obtained (the network question below, or human-built fact sheets); the parts checkable from local man pages (T042 rpmbuild and debuild) could start earlier.
- E5 (evidence interpretation, T050 to T054): GO, after E3. Conditions: T050 and T053 reshape old runbooks (L tier, mechanical); the old runbooks had audited defects (AUDIT, T017 table), so reshaped text is reviewed as untrusted, not copied through; T051 (MCE, AER, DMAR) paraphrases catalogs with a source per code.
- E10 (performance, tracing, process state, 28 M points): NO-GO now; go after the E15 and E3 evals and T100 (human fact sheets for T102, T104, T105). Condition: every command row has its meaning checked against local help, since this epic has no H writing step.
- E11 (platform services and forensics): NO-GO now; go after the evals. T124 (vendor escalation) needs vendor documents the human supplies or approves fetching; the other tasks need per-family sources (SELinux, AppArmor, package tools).
- E12 (network, storage, NFS, cluster): NO-GO now; go after the evals. Per-release kernel facts (softnet, NFS behaviour) need the kmsg-style source cache or an `unverified` label; man pages can disagree with scripts (kdump(5) against kdump-save, section 5).
- E13 (hardware and vendor, last): NO-GO now. Vendor catalogs (Xid, BMC, SMART) can only be checked against vendor documents; the paraphrase rule applies. Go only with those documents.

Note on the run plan: `EXECUTION.md` bundles E3, E4, E5 and E11 tasks into H3, M4 and L3 with the E15 tasks (H3 has T032, T034, T040, T043, T124, T035). A go that follows this section needs the human to split those runs by epic first.

### (d) Review gate adjustments

1. Reviewer checks each command's meaning against the tool's own local help, not only its flags. Evidence: 24 rows of wrong command meaning; 18 were caught with local `crash -h`; `check-man` cannot see them. Recommend: yes, add to the review rule in `PROTOCOL.md`.
2. Tag `man` only for plain tool rows (tool and flags). Rows that name a path, a session command (`crash> `), or a subcommand stay `unverified`. Evidence: the `ls -l <path>` rows, `readelf -n` rows, the zypper case. Recommend: yes.
3. `check-man` subcommand matching: match a subcommand's flags only inside that subcommand's help. Recommend: yes, a small M task; needs the human's yes because it changes a tool whose output sets tags.
4. Token cap: options are keep 700 and split cards at design time; raise the cap or the warning level; keep as is and let workers cut. Recommend: keep 700 and split at design time, and tell workers to stop with `BLOCKED_TOO_COMPLEX` (already trigger 5 in `PROTOCOL.md`) instead of dropping sourced content. Raise the warning level only if the human wants the warning to mean something again (the cap itself is part of the card spec).
5. A card rejected after review: options are remove it from `deck/cards/` and the index until rewritten, or leave it in place with the verdict. Recommend: remove it from the deck until the rewrite is reviewed, because skill references and the index would deal its commands to the tool. This was never exercised: no pilot card was rejected. Also decide whether new cards may be committed before the verdict (finding 12); recommend that the verdict and the merge are the same commit.
6. H-written cards need an independent review: yes. All 19 pilot cards were H-written and 18 of 18 needed corrections. The reviewer should be a fresh session with local tool evidence (`check-man`, `check-kmsg`, local help). Add a no-remote-action line to the review rule: network use is a human decision, recorded in the log.

Human-only items from T060, unchanged:

- `dev/card-spec.md` worked examples: the "`dmesg` only on SLES 16" claim, and the wrong line "release string equals the debuginfo package version" in the `read-kernel-release-from-vmcore` example.
- The validator rule proposal (finding 6).
- `skills/kernel-hang-analysis/SKILL.md` line 28 (outside T060's edit scope); plus, from finding 11, lines 39 and 41 of `skills/kernel-crash-analysis/SKILL.md`.
- Whether the network may be used to close the unchecked list in section 5.
- The taint card, which has no verdict.
- Push (nothing is pushed), and G3.

## 5. What the previous session may have got wrong that could not be checked

The previous session used the network during the review: container image pulls, package downloads, a `git clone` of crash, raw downloads of kernel sources and scripts, and a PyPI install of drgn. Some of the evidence in this report's inputs was gathered that way. That should have been a human decision. The man-check cache was also built in T016 from container images; the logs I read do not record a human decision for it. This task, and the T060 review, did no remote action.

The items below could not be checked locally; each card says so where it matters.

- Debian and Ubuntu kdump-tools variable names, dump file names and the incomplete-dump marker: no Debian host or package contents are local.
- SLES 16 kdump behaviour and companion file names: no SLES 16 source is local.
- `makedumpfile -z` availability per family and the dump-level bits: the man cache has no makedumpfile page and no tool is installed.
- `readelf -n` on a real VMCOREINFO note: no dump is available.
- RHEL 8 and 10 debug repository ids and RHEL's own repositories (AlmaLinux stood in): needs the vendor repositories.
- Ubuntu ddebs steps; SLES 15 SP7 and SLES 16 debuginfo: needs the repositories.
- `state` against `__state` and `mm_mt` on vendor kernels: vendor kernel sources are not local.
- Which drgn release added the maple-tree helpers: drgn is not installed and its release notes are not local.
- The taint card: its table at v4.18, v5.14 and v6.12, the `seq 0 19` loop, `kernel-chktaint` (name, shell, packaging), and the AUDIT claim "M is bit 4, B is bit 5". The card got no verdict; `check-kmsg` reports its taint line as `not-checkable` (no source mapping).
- `check-kmsg` "changed" at v4.18: the cache has no v5.1 or v5.2, so the boundary is not re-run.
- `decode_stacktrace.sh`: the `-r` first release (5.9 in the cards against 5.10 in one report; each report read different tags) and the argument rules for 5.5 to 5.8.
- That the SLES `/boot` vmlinux has no DWARF: read from a package payload last session; no SLES package is local.
- Output of `crash --osrelease` and `--build-id` on a real dump; behaviour of a session with a wrong vmlinux: no dump is available.
- NFS and CIFS directory creation on SLES: kdump(5) and the kdump-save script disagree; the cards follow kdump(5).

Until a human closes them, the cards are safe by label (`unverified`), not verified. The reports in `/tmp/opencode/rev/` that carry the evidence are scratch files outside the repository and may disappear; the AUDIT table records source and claim for each row.

## Recommendation for G3

Proposal: conditional GO. A go unlocks H3 and all later runs of `EXECUTION.md` (H3, M4, L3, then H4 onward), which is wide. I propose to approve only the first slice: E15 (T153, T156, T161, T162 for H3; T154, T155, T157 to T160 and T166 for M4; T169 as its review), with E3 and E5 behind the E15 eval stop, and E4, E10 to E13 held until the human decides how unchecked facts are obtained. The measured rate (18 of 18 pilot cards corrected, 11 with a high-severity defect, all written by the strongest tier) says the review gate is needed and that review must be at least as deep as in T060; it says nothing about M-tier quality or cost, which are unmeasured. Before a go, the human must decide: the review depth for M cards (4a), the review-gate changes (4d), the network question (section 5), the run-plan split by epic, and who edits the human-only items. No E15 or later work is started or scheduled by this report.

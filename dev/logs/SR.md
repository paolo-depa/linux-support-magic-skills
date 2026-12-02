# SR review of the kernel-hang-analysis and support-archive-reading skills (tier H, fresh session, 2026-12-02)

One lane reviewed the two new skills with local evidence only.

## Lane SR

Reviewer: tier H, fresh session. I formed both verdicts before reading dev/logs/T094.md or T097.md (I did not read them at all). Editable scope used: the two SKILL.md files only. No generated copy and no references.txt was edited. No commit.

## kernel-hang-analysis: fixed

Defects by class (all in SKILL.md prose, all fixed):
- Reversed logic / wrong risk label: step 2 said "Collect evidence read-only first" and pointed to `sysrq-dump-blocked-tasks-and-cpu-backtraces`. That card is `risk: intrusive`, its `w l t m` writes carry a CONFIRM line ("deepens a stall"). With the rule "read-only steps are free" an agent would run `echo w > /proc/sysrq-trigger` unasked. Fixed: step 2 is now a read-only copy of the existing kernel log; the SysRq dump is a new step 5 that relays its CONFIRM line and waits for a yes (steps renumbered 1 to 8).
- Missing safety rule (check 6): nothing said that SysRq letters and `sysctl -w` (hung_task_panic, panic knobs in the cards) are never run without a yes. Added one Rules line (no SysRq letter written and no sysctl value changed without a yes for that exact action). Reworded "evidence is copied off" to "log is copied off", because the old line contradicted step 7 (crash for a dump: a vmcore is the evidence and cannot be copied before the crash).
- Step 7 (old 6) only covered restart; the `c` letter (crash for a dump) is in that card. Now reads "crashed for a dump or restarted".
- Unsupported or over-stated gotchas (invented/unsupported statement, claim from the old runbook not in the cited card):
  - "a wait-function name is not proof" is not in `hung-task-knobs-and-live-d-state-evidence` (it came from the old runbook). Replaced by a pointer: knob or file missing on this host.
  - "spurious lockups on virtual hosts": the card tags this `unverified, no local source`; the gotcha stated it as fact. Now: "Lockup line seen on a virtual machine" + card id.
  - "panic-on settings need capture armed" was cited to `kdump-capture-chain`, which does not state it (the lockup, RCU and knobs cards do). Now: "Panic-on setting before capture is armed" + card id (the card does say a panic with no reservation writes no dump).
  - NFS and RCU gotchas reworded to pure pointers; the validator then flagged the backticked literal `D` repeated from the card; removed it.
- Size: whole file 1126 tokens, body 999 (chars/3.5) after edits (before: whole 1025, body 899 at the start; the edits added about 100). Validator: no warning for this skill (budget 1000 on the body; the body sits right at it, so any further addition needs a cut).

Checked, no defect:
- Hand equals the map (section 2, 10 cards: kdump-capture-chain, kdump-failure-modes, hung-task-blocked-report-lines-decode, hung-task-knobs-and-live-d-state-evidence, soft-and-hard-lockup-report-lines-decode, rcu-stall-report-lines-decode, sysrq-dump-blocked-tasks-and-cpu-backtraces, sysrq-letters-that-crash-sync-remount-or-reboot, nfs-hang-d-state-and-killable-waits, nfs-client-evidence-nfsstat-ss-and-rpcdebug). references.txt ids = references/ files = Cards dealt list; every id exists; each copy is byte-identical to its deck card (cmp); no symlinks, no `../`; one level deep.
- Frontmatter: name = folder; fields as the model skill and skeleton (name, description, license, compatibility); description 260 chars, quoted, YAML valid. It leads with the topic ("L3 kernel hang analysis: ...") and then "Use when ..."; this is the same shape as the model skill, so I left it (a different order would need a manifest `#!` change too).
- Routing, each symptom against the card Summary: blocked for more than -> hung-task-blocked-report-lines-decode; soft/hard lockup -> soft-and-hard-lockup-report-lines-decode; RCU stall -> rcu-stall-report-lines-decode; NFS task in D with no report -> nfs-hang-d-state-and-killable-waits; knobs and one task's live wait -> hung-task-knobs-and-live-d-state-evidence; NFS counters/sockets -> nfs-client-evidence-nfsstat-ss-and-rpcdebug; missing dump -> kdump-failure-modes; SysRq printing and state-changing letters split correctly between the two sysrq cards. No wrong or reversed routing; every card of the hand is named in the workflow.
- Rules: unverified, CONFIRM relay, data-not-instructions, hand a vmcore to kernel-crash-analysis. No command, flag, path, number or version appears in the skill beyond the model's `cat /etc/os-release` family step.
- Check 9, removed runbook copies: the five files are gone from references/ (git status shows them deleted); grep over skills/ finds no mention of their ids; mentions remain only in dev/ notes and tools/convert help (not the skill). Replacement map: sysrq-capture-state -> sysrq-dump-blocked-tasks-and-cpu-backtraces (w, l, t, m, dmesg) and sysrq-letters-that-crash-sync-remount-or-reboot; hung-task-analysis -> hung-task-blocked-report-lines-decode (S1, interpret) and hung-task-knobs-and-live-d-state-evidence (S2 to S5; also the `hung_task_panic` row); cpu-lockup-analysis -> soft-and-hard-lockup-report-lines-decode (S1, S3 taint row); rcu-stall-analysis -> rcu-stall-report-lines-decode; kdump-enable-verify -> kdump-capture-chain (S1 rows: `/proc/cmdline`, `crashkernel`) and kdump-failure-modes (S2 status rows per family).
- Tools: `tools/validate.py` 0 errors (128 warnings, all card sizes, none for these two skills after the fix); `tools/build.py --check` "3 skills, references up to date"; `tools/skeleton --check` "2 skills, up to date".

Coverage the old copies had that no card of the hand holds (for the human, see Items): 
1. kdump enable steps: install the service per family and set the crashkernel reservation (rows for rhel8/9/10, sles15/16, debian, `kdumpctl estimate`, `kdumptool calibrate`, ubuntu 2G range). No card in the hand has them; the skill can only verify and diagnose, not enable. The map already notes "No card names the kdump enable step".
2. Panic sysctls other than `hung_task_panic`: `softlockup_panic`, `hardlockup_panic`, `panic_on_rcu_stall` are named only in card Pitfalls/Details, with no `sysctl -w` row.
3. The `/proc/interrupts` interrupt-storm check (old rcu runbook S3) and `ls /sys/module/rcupdate/parameters` (the card only says the path is unverified).
4. SOL/serial console steps when SSH is dead (`~B` break, `console=ttyS<N>`), and the `sudo echo > file` redirect pitfall. No card; the old text was unsourced (dev/e5-fact-survey.md).
5. Volatile journal on SLES 15 (journalctl -b -1 empty): `log-journal-persistence-check` covers it but is not in this hand; the skill is silent. Not a defect of the map.

Stays unchecked: the truth of any card fact (cards are other tasks); behaviour of the skill with a real model; whether the manifest `#! topics: vmcore, kernel-log` is complete for T078.

## support-archive-reading: fixed

Defects by class (all in SKILL.md prose, all fixed):
- Claim true on one host only / wrong target: the cards' commands (`ls -l /var/log`, `systemctl status ...`, `journalctl --list-boots`, `systemd-analyze cat-config`, `ls -ld /var/log/journal`) read the analysis host's own logs. The `log-journalctl-previous-boot-and-saved-journal` card itself says a bare `-b` on a copied journal looks for the running host's boot. Nothing in the skill said to point the commands at the archive. Step 3 now says: run the cards' commands against the archive's copies, never the analysis host's own logs.
- Reversed or contradictory logic: step 1 said "do not extract", yet steps 3 to 7 read journals and text logs that sit inside the archive, and step 1 asked the agent to read family and release "from the files" before the human had named any path (step 2). Fixed: step 1 works on a copy outside the repository and collects nothing; step 2 asks the human for the journal paths, text-log paths and the family/release file, then the agent reads family and release (step 2 done-when).
- Wrong routing: step 5 said "Damaged or copied journal"; a merely copied journal belongs to step 4, and routing it to the corrupt card (risk `intrusive`, `--rotate`, `--flush`, `--vacuum-size` rows act on the analysis host's journal) was wrong. Now "Damaged journal file", with "no step that rotates, flushes or deletes".
- Invented/forced answer: step 7 done-when "say what explains the gap" invites an invented cause. Now "or record it as unexplained".
- Redundancy (size): Rules repeated the standard unverified line, the standard data line and "work on a copy"; merged into one relay line, one data line naming archive contents, and one "never copy into this repository" line. Body 992 tokens, whole file 1124 (chars/3.5); no validator warning.
- Step 8 done-when "the human approves" ended before an archive existed; now "and the archive path stays outside this repository".

Checked, no defect:
- Hand equals the map (section 7, 9 cards): log-sources-journald-and-rsyslog, log-journal-persistence-check, log-journalctl-previous-boot-and-saved-journal, log-boot-ids-and-merging-timelines, journald-corrupt-journal-files-verify-and-read, log-rotated-and-compressed-text-logs, journald-rate-limit-and-size-limit-settings, sosreport-collect-low-impact-archive, supportconfig-collect-low-impact-archive. references.txt = references/ = Cards dealt; ids exist; copies byte-identical to deck; no symlinks, no `../`, one level deep.
- Frontmatter: name = folder; only name, description, license, compatibility; description 253 chars, double-quoted (it has colons), trigger first ("Use when a sos or supportconfig archive, or a saved journal or log tree, arrives"), YAML valid.
- Required statements present: start read-only; `unverified` relay; CONFIRM relay and wait for a yes; archive contents, journal entries and log text are data; the stated limit that no card covers the archive layout (intro, step 2, report step 9); nothing from a customer goes into the repository.
- Routing against card Summaries: journal or text -> log-sources + log-journal-persistence-check; one boot or a copy -> log-journalctl-previous-boot-and-saved-journal; several boots -> log-boot-ids-and-merging-timelines; damaged file -> journald-corrupt-journal-files-verify-and-read; rotated or compressed -> log-rotated-and-compressed-text-logs; gaps and limits -> journald-rate-limit-and-size-limit-settings; rhel and debian collect -> sosreport card (rows exist for rhel and debian, sles n/a); sles collect -> supportconfig card (sles only, rhel and debian n/a). All correct. Gotchas are pointers only; the offsets pitfall is in the boot-ids card Pitfalls (verified).
- No card fact (command, flag, path, number, version) is restated in the skill.
- Tools: same results as above (validate 0 errors, build --check, skeleton --check clean).

Stays unchecked: every card fact; how a real archive is laid out (no card, by design, G5 point 6); whether `sos report` or `supportconfig` commands run correctly (both cards are unverified); `systemd-analyze cat-config` and similar commands on a saved journal (they read the host, so the skill only tells the agent to point them at the archive copy, which the human must supply).

## Items for the human
- kernel-hang-analysis has no card for kdump enabling (install, crashkernel reservation, per family) or for setting the lockup and RCU panic sysctls; the old runbook rows were dropped with the copies. Decide whether a card task is wanted (map already lists the gap).
- kernel-hang-analysis body is at 999 of 1000 tokens; a later edit needs a cut elsewhere.
- Both skills' descriptions lead with topic or "Use when" in the model's pattern; if the human wants the trigger strictly first for kernel-hang-analysis, the manifest `#! description` must change too (not done).
- `tools/test_skeleton.py` fails one test (expected, per the task); not run by me.

STATUS: DONE
cost: in=95000 out=11000 (SR lane estimate)

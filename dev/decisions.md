# Decisions for the human

One list of the open decisions. Each entry gives context, options, a recommendation and a status. Entries marked answered were settled by a human on the date shown and may be overruled. Content comes from `dev/pilot-report.md`, `dev/log-eval-report.md`, `dev/taskcommit.md`, the E3 survey (retired 2026-12-04, in git history) and the `INDEX.md` rows.

## Open now

- entry 3: The E3 fetch list ranked in the E3 survey (retired 2026-12-04, in git history).
- entry 24 (c), (g), (k): the small epic for the postponed cards D18, D21 and SSSD; the man-check list proposal for the E11 tools, then the human's approval; the taskcommit merge-audit heading fix in the next tooling plan; the rest closed (RB-5).
- entry 29, D2: an M reviewer for link-only batches; waits for a real link-only batch.
- entry 35 (j): the tools/task import and the naive fence toggles stay later options.
- entries holding open items inside: 24, 26, 28, 29, 31, 32, 36, 37, 38, 39

This list is a pointer; the Status line of each entry is the record.

1. Level C of the log inspection eval needs a named local small model. (answered 2026-12-02; full text in dev/decisions-archive.md).
2. Next epic: E4, E5 or stop.
   - Context: after the E15 and E3 eval stop. E4 is NO-GO until its facts are obtained; E5 is GO after E3.
   - Options: E4, E5, or stop.
   - Recommendation: none in the inputs.
   - Status: answered 2026-12-04: E5 is done; E4 is the next epic (run N1).

3. The E3 fetch list ranked in the E3 survey (retired 2026-12-04, in git history).
   - Context: E3 per-family facts (repositories, ddebs, debuginfo) need sources that are not local.
   - Options: a single fetch batch, or a list per epic.
   - Recommendation: per epic with an exact list; the man-check cache extension first.
   - Status: open.

4. INDEX counts differ from the E3 results for T030, T032, T035, T036.
   - Context: the `done when` counts name card numbers the E3 work did not meet.
   - Options: change the counts, or the `done when` wording.
   - Recommendation: update `done when`.
   - Status: answered 2026-12-21 (R2): T030 and T036 match INDEX (3 cards each); INDEX done when for T032 and T035 changed to 4 cards, the E3 results (dev/logs/T032.md, T035.md, reviewed in T061).

5. Risk level of `ldd`, `valgrind` and ASan reproducer runs: intrusive or disruptive.
   - Context: they run or trace a program, so they change state; the risk class is a risk call.
   - Options: intrusive or disruptive.
   - Recommendation: keep intrusive with a `CONFIRM WITH HUMAN` line.
   - Status: answered 2026-12-22: keep intrusive with a CONFIRM WITH HUMAN line for ldd, valgrind and ASan reproducer runs (the cards already follow it).

6. Card-level `verified` read per tool, rather than the lowest tag overall.
   - Context: a card about one tool can show `verified: man` because unrelated grep rows pass, while no text for the subject tool was checked.
   - Options: per-tool reading, or lowest tag overall (today).
   - Recommendation: none in the inputs.
   - Status: answered 2026-12-16 by ADR 0015 (dev/adr/0015-verified-per-subject-tool.md, adopted): the per-tool reading via an optional `tool:` key; 0 cards change at adoption.

7. Lab runs on the three families for kernel-written cores, PIE specimens and SI_KERNEL.
   - Context: a `lab` tag proves a person ran it on that family; only the human sets `lab` and `lab_record`.
   - Options: run lab on all three families, or leave the cards `unverified`.
   - Recommendation: none in the inputs.
   - Status: answered 2026-12-05 by ADR 0014: lab runs are done by the lab tool (tools/lab) in VMs; a person's hand-recorded run stays possible; the 13 cards of dev/lab-sheet.md are the first lab targets.

8. Tooling follow-ups: the check-kmsg extractor gate (log-eval fix list B1 and B2) and check-man reading `env -u NAME cmd` as the tool `NAME`.
   - Context: both are small tool defects with tests needed.
   - Options: one task, or separate tasks.
   - Recommendation: register as one M task.
   - Status: the env -u parse was fixed in N5 (2026-12-14, N5-P, tested); B1 and B2 were already implemented in N9 (commit 263d54f, reviewed N9-R, pipe test fixed N9-FX) and verified against real cards in K-1 (2026-12-21); the two open items recorded in dev/logs/K-1.md were fixed after K-1: the pr_fmt prefix (C-1/C-2, commit 89bce88; P-2b, 742772f; K-1b/K-2b, 1dde78f) and placeholder substitution in signature() (C-1/C-2, commit 89bce88); entry 8 is closed.

9. Answers on `dev/taskcommit.md` (given 2026-12-02). (answered 2026-12-02; full text in dev/decisions-archive.md).
10. Skill Gotchas converted to card-id pointers at T090 and T094, and `kernel-hang-analysis` converted at T094. (answered 2026-12-01; full text in dev/decisions-archive.md).
11. Provider usage figure per task copied into each log. (answered 2026-12-02; full text in dev/decisions-archive.md).
12. Push.
    - Context: nothing is pushed.
    - Options: push, or hold.
    - Recommendation: only on the human's request.
    - Status: answered 2026-12-04: pushed three times at the human's request (7ffa153 to 33d286a, 33d286a to c229f3d, c229f3d to 5981ac6); a push stays on the human's request.

13. Conflicts listed in `dev/taskcommit.md` section 6.
    - Context: several small process conflicts.
    - Options and status:
      - EXECUTION naming: fixed 2026-12-02; verified 2026-12-22 (RB-2): `dev/backlog/EXECUTION.md` rule 2 names `tools/mkmanifest` and `tools/taskcommit`, no extensionless validate/export remain.
      - CI hard-codes four tests: fixed (commit f88fab1); `.github/workflows/validate.yml` loops over every `tools/test_*.py`.
      - `dev/logs/T016.md` two STATUS lines, `T167.md` `NEEDS_INPUT` end: `allow-status` exists in `tools/taskcommit` since T192 (tested); both logs are closed history that no manifest names, and the gate refuses them if one ever does; closed as a documented exception, no log or tool edit.
      - `dev/AUDIT.md` card sub-headings at H2 inside a lane section: the convention `merge-audit` keeps (about 160 headings, 25 blocks) and `tools/hedgelint --calibrate` reads; `validate.py` does not check it; closed as convention, no change.
    - Recommendation: none beyond the fixes named.
    - Status: answered 2026-12-22 (RB-2): all four closed (two fixed, two documented exceptions); no tool or card change; see dev/logs/RB-2.md.

14. T193 two-pass review trial. (answered 2026-12-02; full text in dev/decisions-archive.md).
15. `Tag man on rows that name a path or a session.` (answered 2026-12-02; full text in dev/decisions-archive.md).
16. `Where a placeholder is defined.` (answered 2026-12-02; full text in dev/decisions-archive.md).
17. G5: interim skill map and the first skill tasks. (answered 2026-12-02; full text in dev/decisions-archive.md).
18. Topics performance and live-system for the E10 cards. (answered 2026-12-02; full text in dev/decisions-archive.md).
19. T100 fact sheets for epic E10. (answered 2026-12-02; full text in dev/decisions-archive.md).
20. E10 order and the two-pass trial. (answered 2026-12-02; full text in dev/decisions-archive.md).
21. Smaller E10 choices.
    - Context: three small points came up at the E10 plan.
    - Options and status: (a) artifacts value for live-tool cards: kernel-log as in E5, a new value would need an ADR; answered 2026-12-02: kernel-log. (b) the 15 cards flagged by the placeholder-defined lint (decision 16): not added to E10, still open; answered 2026-12-02: not now. (c) provider cost totals: copied by the human at the end of the epic only; answered 2026-12-02.

22. Workflow v3 tooling step before E11. (answered 2026-12-02; full text in dev/decisions-archive.md).
23. E11 gate decisions. (answered 2026-12-02; full text in dev/decisions-archive.md).
24. Open items after E11.
    - Context: items found while running E11.
    - Options and status: re-checked 2026-12-22 (RB-4); (a) to (i) were answered by entry 25 (2026-12-03), and each is verified in the tree:
      - (a) faillock card: fixed 2026-12-03 (WF-L, commit db99c56): the Pitfalls line now says a human must confirm `faillock --reset`; no CONFIRM line is needed (it is not a command row; the card stays read-only);
      - (b) `live-system`: answered, ADR 0011 keeps its wording (nine cards moved to `packages` and `time-dns-tls`);
      - (c) postponed cards D18, D21 and the SSSD content: open; human 2026-12-22: schedule a small epic under the N1 network rule (one SSSD card, one `systemd-resolved` card, a new survey first for the case-summary card), rows `unverified`; closes when that epic is written;
      - (d) the 15 placeholder-defined-lint cards: fixed 2026-12-03 (WF-L); validate reports 0 placeholder warnings;
      - (e) review policy and G5 decision 4: answered; the two-step check is in PROTOCOL.md (amended by entries 33 and 38 (b)), `stuck-process-debugging` stays separate (union 16 cards, three shared); the three stale `dev/skill-map.md` lines (10, 171, 193) follow in a docs lane;
      - (f) `artifacts` value for live tools: fixed, ADR 0010 (`live`, 90 cards use it);
      - (g) man-check cache list: answered by D4 (approved and run in N5, 2026-12-14); open for the E11 tools, which are not in `packages.txt` (32 rows stay `unverified`); human 2026-12-22: a list-proposal lane proposes the exact install list in this run, the list goes to the human for approval, then a networked `tools/check-man` run;
      - (h) lab runs: answered by entry 7 and ADR 0014; tools/lab ran the core-fixture epic (N16 to N19, 18 rows `lab`); the other 11 cards of dev/lab-sheet.md need a new approved epic;
      - (i) push: done (E11 pushes in entries 12 and 35; HEAD equals origin/main on 2026-12-22);
      - (j) tools/__pycache__ deleted by workers: closed as a lesson; the rule is in dev/worker-brief.md section 2 since WF-1, one recurrence on 2026-12-04, none since;
      - (k) taskcommit merge-audit drops a first card heading when the lane has no carrier H1: open, reproduced in RB-4; human 2026-12-22: fix in the next tooling plan (a `tools/` lane: a refusal in `audit_body`, a test, two doc lines, strongest-tier review);
    - Recommendation: the human decided 2026-12-22: (c) schedule a small epic; (g) approve a list-proposal lane, then approve its list; (k) fix in the next tooling plan.
    - Status: partly answered 2026-12-22 (RB-4): (a), (b), (d), (e), (f), (h), (i) and (j) closed; (c), (g) and (k) stay open with the human's decisions (a small epic; a list-proposal lane then an approved list; a `tools/` fix in the next tooling plan); see dev/logs/RB-4.md and dev/logs/RB-5.md.

25. Decisions after E11 (2026-12-03). (answered 2026-12-03; full text in dev/decisions-archive.md).
26. E12 completion and open items.
    - Context: the committed E12 results and the items still open after the pass-2 review; recorded 2026-12-03.
    - Result recorded 2026-12-03:
      - 15 cards (T130 6, T131 6, T132 3; T133 0) and three skills (T134 to T136);
      - the pass-2 review (T074) came back 10 fixed, 5 approved;
      - the deck holds 168 cards, 292 questions and 16 skills; nothing is pushed.
    - Options and status: open for each:
      - (a) the eight postponed cards (NFS ESTALE, NFSv4 grace, mountstats, and all five HA cluster cards) need the approved fetch and a new survey;
      - (b) T137 and T141 are blocked (T137 for lack of cards, T141 belongs to E13);
      - (c) the six NFS/cluster fetch groups are approved for a networking session but not landed;
      - (d) the man-check cache list is proposed, NOT APPROVED;
      - (e) the survey decisions D2 to D8 are still open: topic mapping, the thin rp_filter card, the six storage cards, the wdctl card, the index counts.
    - Re-checked 2026-12-22 (RB-6): (a) closed - all eight cards exist (22a4a73, 18810d6; the T133 count here is stale, INDEX says 7); (b) closed - both skills built (368bbec, 48e639c; E13 closed 2026-12-04); (c) stale - the approved groups (G5 1-4, G6 1-6 per E12-S0 line 78) fetched 2026-12-03 (dev/cache/e12-sources/FETCHED.txt); the corosync excerpt never arrived, G1-G4 and G5 item 5 unapproved; (e) stale - D2/D3/D4/D8 and INDEX counts implemented, topic-recheck.md deleted (ce700a8); (d) stays open (the D6 list was never proposed; 73 tool-missing rows) with a human decision to make. See dev/logs/RB-6.md.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-03; the open items are left open. re-checked 2026-12-22 (RB-6): (a), (b), (c) and (e) closed or stale in the tree; (d) open pending the human's decision on the D6 man-check list.

27. E12 gate decisions after the second survey. (answered 2026-12-03; full text in dev/decisions-archive.md).
28. E12 second wave and open items.
    - Context: the committed E12 second-wave results and the items still open after the pass-2 review; recorded 2026-12-03.
    - Result recorded 2026-12-03:
      - ten cards (T132b 3 NFS, T133 7 cluster; topic `ha-cluster` added by ADR 0012) and two skills (T137 `ha-cluster-analysis` new, `nfs-analysis` reworked to eight cards);
      - the pass-2 review (T074b) came back 9 fixed, 1 approved;
      - the deck holds 178 cards, 12 topics, 312 questions and 17 skills; nothing is pushed.
    - Options and status: open for each:
      - (a) the fetch groups G5 items 1 to 4 and G6 items 1 to 6 landed, except the approved sanitised corosync journal excerpt, which never arrived, so cluster log text is decoded from source strings;
      - (b) the open items for the human, as logged by the pass-2 reviewer in `/tmp/opencode/R3-B/log.md`: an optional second DLM card for the `dlm_controld` options `enable_startup_fencing` and `post_join_delay` and the SLE HA 16 maintenance note;
      - (c) an optional second STONITH card for the history, cleanup and fencing-history rows the writer left out;
      - (d) the not-approved fetch items stay not approved (G1 to G4, per-family `nfs-utils` pages, `dlm_controld` source and `fs/dlm/config.c`, `net/sunrpc/stats.c`, the Pacemaker rename notes, a Red Hat SBD text);
      - (e) the man-check cache list is still not approved;
      - (f) the topic re-check of `dev/topic-recheck.md` is still open;
      - (g) lab runs wait.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-03; the open items are left open.

29. Workflow v4 tooling and open decisions.
    - Context: the workflow v4 run (WF4) was completed on 2026-12-03: six new tools (`lanecheck`, `ledger`, `snapshot`, `fetch-sources`, `mkprompt`, `hedgelint`), two fixes (`mkmanifest` with an `allow-protected` key, `check-man` with its report folder moved outside the repository), the design page, updated templates and a new orchestrator checklist. Both review lanes came back with all eight review groups fixed. About 100 mutations were run by the first reviewer. Defects fixed: symlink and path escapes, a duplicate Related section accepted by the link-only proof, redirects followed before a scheme check, unwritten-file refusals, and tests that did not fail when the code was broken.
    - Options and status: open for each:
      - D1: limit the runner step to claims with a runnable command. Recommendation (b): limit to rows with a runnable command.
      - D2: an M reviewer for link-only batches. Recommendation (b): an M reviewer when `lanecheck --related-only` passes, with an H spot check; needs an exception to the `AGENTS.md` Truth sentence on strongest-tier verdicts.
      - D3: a writer size target of 520 tokens and splitting old cards at 642 to 699 tokens. Recommendation (b) now (a template edit); (c) (plus the split) as its own plan.
      - D4: the man-check cache extension. Recommendation (b): a short list of tools, run once by a human or a networked orchestrator. Answered 2026-12-14 at the N5 gate: the list was approved and the run happened (N5-F, whole-deck; all 8 candidate images were already local, no pulls; report dev/logs/man-check-2026-12-14.md); the E4 retag (N3-1) ran in the same batch.
      - Eight `yes` rows of `dev/fetch/e12.txt` are program sources or a config template that the survey did not name (fetched during E12); confirm they are covered.
      - G5 items 3 and 4 of the approved E12 fetch have no manifest row and no file.
      - `hedgelint` calibration: 16 of 76 audited old claims contain a flagged word; 68 of 89 flagged sentences were in no audit row. Reviewer recommendation: keep it as a report tool and re-run the calibration after the next writing wave.
      - `check-kmsg` still writes its reports into `dev/logs/` by default (a later small task).
      - `tools/fetch-sources` is run only by a human or a network-enabled orchestrator.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-03; D4 answered 2026-12-14 (N5); the other open items are left open.

30. E13 survey gate decisions. (answered 2026-12-04; full text in dev/decisions-archive.md).
31. E13 completion and open items.
    - Context: the committed E13 results and the items still open after the pass-2 reviews and the skill review; recorded 2026-12-04.
    - Result recorded 2026-12-04:
      - 16 new cards and one trimmed card: topic `hardware` (15 cards, ADR 0013) and `kernel-log` (the Xid card); tasks T140 and T140b 8 cards, T142 and T142b 8 new cards plus the trim of the first-pass `smartctl` card, whose exit-status bits moved to `smartctl-exit-status-bitmask-decode`;
      - the pass-2 reviews T075 and T075b came back with every one of the 17 reviewed cards `fixed` (runners 0 disagreements);
      - two skills, `gpu-hpc-fabric` (10 cards) and `hardware-memory-evidence` (15 cards), both `fixed` in T076-e13;
      - the Xid 62 correction is in `dev/AUDIT.md`; the deck holds 194 cards, 13 topics, 345 questions and 19 skills; nothing is pushed.
    - Options and status: open for each:
      - (a) the IPMI specification, the NVMe base specification and other PDF sources: `tools/fetch-sources` stores only UTF-8 text, so a text or HTML address is needed; until then the BMC and NVMe cards stay narrow;
      - (b) fetch items still NOT APPROVED: the DCGM feature-overview and health monitor pages, the NVIDIA GPU Debug Guidelines, the dynamic page retirement and A100 memory error pages, the Xid archive and RMA pages, per-family package pages and the infiniband-diags state meaning text; the survey draft rows used group Q, which clashes with the manifest row Q1 (a new group is needed);
      - (c) the man-check cache extension (D4 of entry 29): none of these tools is in the cache, so every new command row is `unverified`;
      - (d) D1 to D3 of entry 29 are still open; D3 was used once (the first-pass card at 697 tokens was split);
      - (e) lab runs on a real GPU host, a BMC, a SES enclosure and an InfiniBand host;
      - (f) no back links were made; the five old kernel-log cards that overlap measure 692 to 698 tokens;
      - (g) the skill map: entries 6 and 22 were updated, section 0 and the section 2 counts are still stale.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-04; the open items are left open.

32. E13 follow-up: NVMe and BMC widening.
    - Context: after the E13 close-out (entry 31) the human allowed an online search for text sources on 2026-12-04; two were found and fetched, and the human answered the four decisions of survey `dev/e13e-fact-survey.md`.
    - Result recorded 2026-12-04:
      - rows R1 (libnvme `types.h`) and R2 (ipmitool `ipmi_sel.c`) of `dev/fetch/e13.txt` were approved and fetched;
      - the NVMe card now names all six critical-warning bits and a companion card `nvme-smart-log-critical-warning-bit-and-field-texts` carries the header's texts; the BMC card links a companion card `ipmi-sel-record-fields-and-event-type-classes` with the SEL record layout; no third BMC card; the corrected claims (the sixth bit, the bit-2 name, `Pre-Init`) are in `dev/AUDIT.md`;
      - the pass-2 review T075c came back with all four cards `fixed`; the deck holds 196 cards, 13 topics, 349 questions and 19 skills; nothing is pushed.
    - Options and status: open for each:
      - (a) the IPMI specification and the NVMe base specification stay unfetched (PDF); the ipmitool sensor-type tables and the smartctl bit mapping are not stored; the fetch items of the survey are NOT APPROVED;
      - (b) the skill `hardware-memory-evidence` does not deal the two companion cards; adding them needs a skill change and a review (hand 15 to 17 cards), not decided;
      - (c) the edited and new NVMe and BMC cards are above the 600-token validator warning (at most 700);
      - (d) items (a) and (b) of entry 31 are partly answered here.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-04; the open items are left open.

33. Workflow v5 and decision D1.
    - Context: the E13 cost review (metrics and ledger, 2026-12-04) showed that the runner step ran about 350 claim rows and found 0 real defects, while the pass-2 reviewers found about 63 and the orchestrator's re-read context was the largest single cost; the human chose the D1 option and approved a documents-only workflow v5 run.
    - Options and status: answered 2026-12-04 with these decisions:
      - D1 option (b): the runner runs only claims whose `Command and result` cell holds a runnable command; quote-only rows are covered by `tools/claimcheck` and the H pass-2 reviewer, so a runner table may carry `SKIPPED` rows;
      - plan WF5-A approved with its full scope: the D1 edits (`runner.md`, `reviewer2.md`, `PROTOCOL.md`, `orchestrator-checklist.md`), a source-inventory step before surveys, a review core file `dev/backlog/review-core.md`, a retry rule for L editors, and a phase handoff note;
      - D2, D3 and D4 of entry 29 stay open; the tool tasks (a validator-measure helper, a larger lane-brief budget, batched fetch rows) and the claim-id design wait for a later step B and C.

34. Architecture cleanup A and B (T082) and what stays open.
    - Context: the architecture review of `tools/` and `dev/` (2026-12-04) found a retired runbook import path and stale pages.
    - Options: do the two approved cleanups now, or leave them; the human answered on 2026-12-04.
    - Recommendation: none in the inputs.
    - Status: answered 2026-12-04: T082 approved; `runbooks/` and `tools/convert` removed with the dead runbook code in `tools/_lib.py`, `validate.py` and `build.py`; `PROTOCOL.md` Deletions updated; `dev/workflow-v4.md` sections 10 to 12 removed and section 9 cut to a pointer to entry 29, section 8 kept because `dev/AUDIT.md` cites it; `dev/lane-brief.md` sections 6 and 7 removed, section 5 kept for the same reason; `dev/skill-map.md` sections 2, 3, 6 and 7 removed (the section 2 counts of entry 31 (g) are gone). Open now, waiting for the human, as lettered bullets: Its items (a) to (h) are taken up in entry 35.
      - (a) `LICENSE` still names `runbooks/`, `scripts/`, `docs/adr/0001` and "each runbook"; license text is human-only;
      - (b) `dev/skill-set.md` says 23 skills and lists four that have no folder, 19 exist; the title of skill-map section 1 also says 23;
      - (c) `dev/e3-fact-survey.md`, e5 and e10 (263 KB, no lane markers, no tool reads them); ADR 0009 line 8 names e10;
      - (d) ADRs 0005, 0007, 0009, 0011, 0012 and 0013 still name `tools/convert` and are left as history;
      - (e) the empty untracked `scripts/` folder;
      - (f) the property `Card.topic` in `tools/_lib.py` has no reader;
      - (g) D2, D3 and D4 of entry 29;
      - (h) review candidate not started: the helpers that several tools define each for themselves (`fence_step`, `printable`, `is_inside`, `DEBUG_GLOBS`, the cost-line grammar) could move into `tools/_lib.py`; the review notes name further candidates (test consolidation, worker-rule duplication, the `EXECUTION.md` Status section) that this entry does not verify.

35. Follow-up to the architecture cleanup: open items answered.
    - Context: the human went through the open items of entry 34 one by one on 2026-12-04.
    - Options and status: answered 2026-12-04, as bullets:
      - push: the 23 commits of the cleanup were pushed at the human's request, origin/main moved from 7ffa153 to 33d286a;
      - (a) LICENSE: the stale paths were corrected with the approved wording, the licenses unchanged; LICENSE line 12 now names dev/SOURCES.md;
      - (b) dev/skill-set.md now says 19 skills, the four unbuilt skills are kept under 'Planned, not built', and the skill-map section 1 title is fixed, and the four entries of those skills were removed from skill-map sections 0, 1, 4 and 5 (section 4 row 7, the one mention FU-S2 left unclear, was removed in the review FU-R1b; dev/logs/FU-S2.md and FU-R1b.md);
      - (c) the surveys e3, e5 and e10 were retired, the evidence is in git history and in dev/logs/E5-S0.md and E10-S0.md;
      - (d) the six ADRs 0005, 0007, 0009, 0011, 0012 and 0013 got a dated note about tools/convert, ADR 0009 also about e10;
      - (e) the empty scripts/ folder was removed;
      - (f) Card.topic was removed in lane C1 (see (h));
      - (g) D2 of entry 29 stays open until a link-only batch exists, D3 is answered: the writer target stays at 560 tokens, D4 is approved in principle: the tool list is set in a later session with network access and nothing is fetched until then;
      - (h) the tool round was approved in part after the design page dev/logs/FU-C0.md: lane C1 (shared helpers in tools/_lib.py, Card.topic removed, tools/test_lib.py, a refuse and keep test for debug-artifact names in snapshot, taskcommit and mkmanifest, the no-bytecode flag; the lane cost digit rule changes from \d to [0-9] in mkmanifest and taskcommit, accepted by the human on 2026-12-04 (question 5)) and lane C2 (one parametrised topic test); lane C3, a shared test harness tools/_testkit.py, was dropped because the design measured a net gain of about 35 lines for 14 changed test files, and stays a later option; C1 and C2 are done and were approved by the fresh-session reviews FU-R2a and FU-R2b: all 19 test files pass, recall 0.98; one accepted gap: the one-copy guard in tools/test_lib.py matches only def <name> and the double-quoted vmcore glob, so a copy spelled differently would pass it, while the per-tool debug tests still catch a copy that is used;
      - (i) the stale line in dev/taskcommit.md about four hard-coded tests was fixed;
      - (j) the tools/task token estimate (import _lib once a smoke test exists) and the naive fence toggles in _lib, skeleton, hedgelint and taskcommit stay open as later options.
      - (k) dev/skill-map.md section 0 point 7 and the verdict count line at the end of section 1 still describe the 23-skill G5 record; they are left as dated history.
      - second push: the 21 commits from 33d286a to c229f3d (last commit FU-D4) were pushed; origin/main moved from 33d286a to c229f3d.
      - Phase 0 of the long-term plan ran (tasks L0-V to L0-O, 13 commits after ea4ff6b, details in dev/logs/L0-handoff-1.md): tools/state, tools/room, an ast one-copy guard, the tools/task import with a test, dev/digest.md, the Open now list with dev/decisions-archive.md, and a shorter EXECUTION.md Status section; the fence toggles stay because no file differs (L0-B); the shared test harness, the lane-brief budget and batched fetch rows were not built.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-04; D2 stays open; the harness (C3), the tools/task import and the naive fence toggles are later options.

36. Run N1 completion and open items.
    - Context: the human approved the N1 plan on 2026-12-04 and decided that the orchestrator runs tools/taskcommit --apply itself, a worker may use the network to read with no storing rule (a fact from an unstored page is only unverified) and nothing is pushed. The run landed the six-point network rule in eight files (digest cap raised to 3000, now 2911), the live artifacts line on 37 cards (review N1-RA approved, index and skill copies regenerated), the E4 epic (three surveys, 13 cards, 26 questions; reviews N1-P1 to N1-P3: 2 approved, 11 fixed, 42 fixes; every new command row unverified, no lab tag) and deleted dev/e11-fact-survey.md, dev/e12-fact-survey.md and dev/topic-recheck.md (its 14 low-confidence rows only in git history, last at 5981ac6); entries 2 and 12 answered; stale lines fixed in dev/skeleton.md, dev/backlog/EXECUTION.md and the tools/task docstring; batches B1 11 commits, B2 17 commits, B3 adds N1-Z and N1-F; before B3 HEAD is fcc60ef and 27 commits ahead of origin/main.
    - Options and status: open for each:
      - (a) the fourth kernel debug card (lockdep, KASAN and kmemleak detectors and their run-time cost) was dropped by the writer at 766 tokens against the 560 limit; the writer proposes three cards (lockdep, KASAN, kmemleak), which exceeds the T040 cap of 4 cards; recommendation: write the three small cards in a later small epic;
      - (b) old-rule wording remains in dev/backlog/review-core.md (the Evidence line says local sources only), dev/skeleton.md line 42 and dev/lane-brief.md; recommendation: one small editor task;
      - (c) the 14 low-confidence relabel rows are only in git history; recommendation: leave them unless a reviewer asks;
      - (d) two relabelled cards rest on file rows of unstated origin (openssl x509 -in a PEM file; systemd-analyze verify a unit file), counted as live;
      - (e) the 13 new cards link only to existing ids; links between them were not added;
      - (f) lab runs, the man-check cache extension (D4), the four planned skills and the held E10 to E13 cards were not started;
      - (g) a push of the 27 plus 2 commits is the human's call.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-04; items (a), (b), (c) and (e) are taken up in entry 37; (d), (f) and (g) stay open.

37. Run N2 completion and open items.
    - Context: the human approved plan N2 on 2026-12-05 (shell answer: helpers only). The run passed the N2-V preflight; added the lane block E4-KDET to `dev/e4a-fact-survey.md` (40 lines; rows KD-1 to KD-16 and CF-4); reworded four lines to point at the network rule in `dev/worker-brief.md` section 1; wrote the card `kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost` (554 tokens first, no Commands section so verified none); checked it (N2-X 27 claims: 24 AGREE, 0 DISAGREE, 3 SKIPPED; N2-P fixed with 4 fixes; N2-RL 12 approved, 2 fixed); added 29 Related links among the 14 E4 cards and trimmed filler in `debuild-dh-strip-dbgsym-packages-and-deb-build-options` (713 to 699 tokens); appended 2 questions (377 lines); regenerated `deck/index.jsonl` (210 records); validate 0 errors and 185 warnings. Batch N2-A is 10 commits (f116945 to abec710); HEAD abec710; 39 commits ahead of origin/main; nothing pushed; batch B3 adds N2-Z and N2-F.
    - Options and status: the six decisions taken by the human on 2026-12-04 were carried out in N2; open for each:
      - (a) the fourth kernel debug card (lockdep, KASAN and kmemleak detectors and their run-time cost) was dropped by the N1 writer at 766 tokens against the 560 limit; answered 2026-12-04 as one shorter card, carried out 2026-12-05 as the single card above with all seven cost rows kept;
      - (b) old-rule wording in `dev/backlog/review-core.md` (the Evidence line says local sources only), `dev/skeleton.md` line 42 and `dev/lane-brief.md`; answered 2026-12-04, carried out 2026-12-05: four lines now point at the network rule;
      - (c) the 14 low-confidence relabel rows are only in git history; answered 2026-12-04: they stay in history;
      - (d) two relabelled cards rest on file rows of unstated origin (openssl x509 -in a PEM file; systemd-analyze verify a unit file), counted as live; answered 2026-12-05: stays live (option A), which confirms decision 6;
      - (e) the 13 new cards linked only to existing ids; answered 2026-12-04, carried out 2026-12-05: 29 Related links were added among the 14 E4 cards;
      - (f) lab runs, the man-check cache extension (D4), the four planned skills and the held E10 to E13 cards were not started; answered 2026-12-05: D4 and the planned skill debug-artifact-building go to run N3, the rest stays open; the phrase held E10 to E13 cards was repeated without checking, and entries 24, 26, 28 and 31 show that E10 to E13 were run and that a few postponed cards (D18, D21, SSSD content and some NFS and cluster cards) still wait for an approved fetch or a human decision;
      - (g) a push of the 39 plus 2 commits is the human's call; answered 2026-12-05: the human pushes the commits themselves after the N2-R commit and the orchestrator never pushes; before N2-R the repository is 41 commits ahead of origin/main at 7ba32b6;
      - (h) the card kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost left out the lockdep and kmemleak report strings (rows KD-4, KD-5 and KD-14); answered 2026-12-05 with option B: one small second card for them, written in run N3 (a writer, a runner and a pass-2 review);
      - (i) the settings of stock enterprise kernels per family (row KD-15) stay not checked in the cards; answered 2026-12-05 with option A: not checked now, a lab check later by the human (for example grep for CONFIG_PROVE_LOCKING, CONFIG_KASAN and CONFIG_DEBUG_KMEMLEAK in the config of one RHEL, SLES and Debian host per release); the human sets any lab tag;
      - (j) the scope of run N3; answered 2026-12-05 with options A and B: D4 (the orchestrator proposes the exact tool list for the human to approve, then a session with network access reads the pages; nothing is fetched before that) and the planned skill debug-artifact-building (scope in dev/skill-set.md: kernel debug config, distro debug flavors, userland debuginfo builds, module symbols, build environment; it deals the debug-artifacts E4 cards; it needs a skill writer and a skill reviewer and no ADR); not chosen for N3: the survey of the postponed cards, the other three planned skills (kernel-oops-triage, user-core-analysis, log-triage) and the human lab runs, which stay open.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-05; (a), (b), (c), (d), (e), (g), (h), (i) and (j) answered; (f) partly answered, its lab runs, the other three planned skills and the postponed cards stay open.

38. Run N3 completion and open items.
    - Context: the human approved plan N3 on 2026-12-05 (shell answer: helpers only). The run passed the N3-V preflight at 117ee32; added the lane block E4-KDRP to `dev/e4a-fact-survey.md` (28 lines; rows KD-3, KD-4, KD-5, KD-14); wrote the card `kernel-lockdep-and-kmemleak-report-strings-and-table-limits` (558 tokens first, all rows unverified); checked it (N3-X2 12 claims: 12 AGREE, 0 DISAGREE; N3-P2 fixed with 7 fixes, 595 tokens, among them that the header is `WARNING: inconsistent lock state`); appended 2 questions (379 lines); wrote the skill log-triage (N3-SW 17 cards dealt; N3-SR fixed with 7 fixes, removed an unsupported claim and added routes: 18 cards dealt, body 995 tokens, three cards dropped for size, 5 cards in the Not dealt list); wrote `dev/lab-sheet.md` (13 cards: 4 vmcore, 6 kernel-log, 3 process-core after a fix, because the first ranking by skills count picked none from process-core) and `dev/spot-check-T068.md` (seed 68, 10 cards of 211); regenerated `deck/index.jsonl` (211 records); validate 0 errors and 185 warnings. The M model helmcode/deepseek-v4-flash ran out of its monthly allowance during N3-S with no file changed; the human set the medium tier in the plugin config to google-vertex/claude-opus-5-5@default and N3-S was re-dispatched as M (not an escalation). HEAD before the batch 117ee32; the batch commits are listed by git log; nothing pushed.
    - Options and status: open for each:
      - (a) a freeze of new cards; answered 2026-12-05: no freeze;
      - (b) the runner step; answered 2026-12-05: optional from N4, only for cards with many runnable rows that read host state; N3-X2 still ran;
      - (c) the validator size warning; answered 2026-12-05: align it from 600 to 700 tokens in N4; the edit under tools/ needs the human's approval, now given for N4;
      - (d) a release tag and the Level C eval; answered 2026-12-05: neither yet;
      - (e) proposal D2 (an M reviewer for link-only batches, an H spot-check), explained to the human with data (H review 438k input tokens, 2 wrong labels in 14 cards); not answered;
      - (f) N3-1, the D4 retag, was not done because the human has not filled the cache (no new .man files in `dev/cache/man-check`);
      - (g) the lab runs on `dev/lab-sheet.md` and the T068 spot-check on `dev/spot-check-T068.md` are the human's;
      - (h) the row KD-4 in `dev/e4a-fact-survey.md` still names a string that is not a header (the header is `WARNING: inconsistent lock state`); the card is fixed, the survey row keeps the old claim.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-05; (a), (b), (c) and (d) answered, (b) and (c) apply from N4; (e), (f), (g) and (h) stay open.
39. Run N4 completion and open items.
    - Context: the human approved plan N4 on 2026-12-05 (option A, with N4-K); helpers only; the medium tier runs on google-vertex/claude-opus-5-5@default. The run passed the N4-V preflight (HEAD 530130b, 14 commits ahead of origin/main, state unchanged, eval identical to N3-G); the D4 cache has no new .man files, so N3-1 (retag of the 14 E4 cards) did not run. N4-T removed the 600-token size warning from `tools/validate.py` (the constant TOKEN_WARN is gone; the 700 error and the 120 minimum stay), added two tests, and updated `dev/card-spec.md` lines 59 and 83 and one docstring line of `tools/lanecheck`; validate went from 185 warnings to 2 (both the heuristic warning about a command that may change state without a CONFIRM WITH HUMAN line); the human approved the tools/ edit; `tools/room` keeps its 560, 600, 700 values. N4-K corrected survey row KD-4 in the three blocks E4-KDBG, E4-KDET and E4-KDRP of `dev/e4a-fact-survey.md` (lines 128, 168, 206; the header is `WARNING: inconsistent lock state` and the line `inconsistent {%s} -> {%s} usage.` follows it); this closes entry 38 (h). N4-G (a separate final check) was dropped; the taskcommit apply runs the checks. N4-K wrote two scratch files directly in /tmp/opencode and deleted them. HEAD before the batch 530130b; the batch commits are listed by git log.
    - Options and status: open for each:
      - (a) the D4 cache or tool list (N3-1); not done, waiting for the human;
      - (b) the lab runs with `dev/lab-sheet.md`; waiting for the human;
      - (c) the T068 spot-check with `dev/spot-check-T068.md`; waiting for the human;
      - (d) the push of the batch; waiting for the human;
      - (e) decision D2; not answered;
      - (f) a release tag and the Level C eval; waiting for the human;
      - (g) the stock-kernel settings KD-15; waiting for the human;
      - (h) the postponed cards survey and the other planned skills; out of scope.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-05; entry 38 (c) done and (h) closed in N4; (a) to (g) stay open; (h) stays out of scope.

40. Run N5 completion and open items.
    - Context: the human approved the N5 plan on 2026-12-14 (E4 retag batch from 3fffdcd) and the D4 gate (install list as listed; all 12 packages.txt rows; the env -u fix now); after the N5-F escalation (check-man had no per-topic scope; load_cards globs one directory level) the human chose the whole-deck run. Lanes: N5-0 preflight (the N5-E run-economy edit was found already in HEAD); N5-D4 the D4 list (read-only; the low tier escalated to medium); N5-P the env -u parse fix (entry 8 half, tested); N5-F0 the 12 packages.txt rows; N5-F1 the --topic option (tested; 21 tests); N5-F the whole-deck check-man dry run (network approved; all 8 candidate images were already local, no pulls, +708 cache files; 721 rows: 160 confirmed, 19 flag-missing, 167 not-checkable, 375 tool-missing); N3-1 the E4 --apply (31 changes); N3-1b regenerated the index and the skill reference; N5-R (H review) came back fixed with 3 items (8 path/-ex rows must stay unverified per decision 15; the debuginfod-find comment; the N3-1 log close-out); N5-FX applied them (26 man rows, 3 verified: flips; validate 0 errors, 2 warnings); the N5-R re-review approved. The stranded N5-E log (its edit is in HEAD) is committed with the batch.
    - Options and status:
      - (a) the debuginfod-find guess was partly wrong: libdebuginfod1/libdebuginfod1t64 do not provide the binary on sles/debian (.missing recorded); the binary ships in the AlmaLinux 10 base; the packages.txt comment now records this; a human or a package-index lookup names the real sles/debian provider;
      - (b) the whole-deck retag: 160 confirmable rows across the topics, of which 40 are path/-ex rows; check-man should demote those itself before any further --apply (N5-R advisory); a later run;
      - (c) rebuild-crashed row 6 (make -C <KDIR> M=<SRC> modules) is man on make -C alone; N5-R approved it, a human may prefer unverified;
      - (d) the E4 lab runs and the T068 spot-check are the human's;
      - (e) the push is the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) and (b) recorded; (c) to (e) stay open.

41. Run N6 completion and open items.
    - Context: the human approved the N6 plan on 2026-12-14 (whole-deck retag, candidate a) with two named approvals: N6-D (the tools/ edit, the check-man demote fix) and N6-R (the man-check run, expected cache-only). Lanes: N6-0 preflight (HEAD 4cd4ce8, state per the N5 handoff; the handoff's push claim was wrong, origin unchanged); N6-D the demote fix (names_path_or_script: a literal / path token or a gdb -ex/-iex option demotes a confirmed row to unverified; 28 tests); N6-R the whole-deck dry run (cache-only, no pull or install, ~1 s; results identical to N5-F on all 721 rows; 40 rows demoted, 111 proposed man); N6-W1-* seven per-topic --apply lanes; N6-RV (H review) found one defect: x86-page-fault-error-code-decode row 1 (grep ... <KERNEL_SRC>/arch/x86/include/asm/trap_pf.h) names a literal path with a placeholder prefix that the N6-D guard misses; the card was rejected, N6-FX reverted it to HEAD, and the N6-RV re-review confirmed fixed. Final: 58 unverified->man flips in 28 cards across 7 topics, 8 card-level verified: flips (forced by the card-spec lowest-tag rule), 40 path/-ex rows stay unverified, 0 man/lab downgrades; eval 0.98 overall (no topic below 0.94).
    - Options and status:
      - (a) tools/taskcommit's debug-name guard (DEBUG_GLOBS vmcore* and friends) refuses the card file vmcoreinfo-note-contents.md (the glob matches the filename; no allow override exists); answered 2026-12-14: the human approved one plain orchestrator commit for that single file (commit N6-VC, 2 lines), recorded in dev/logs/N6-Z.md; refining the guard (do not refuse .md card names) stays a later tooling task;
      - (b) advisory: extend names_path_or_script in tools/check-man to catch <PLACEHOLDER>/literal/path tokens (N6-RV); a new tools/ change, a later run;
      - (c) advisory: the awk '/<PATTERN>/ ...' row (system-log) and sh <CHKTAINT> (kernel-log) are tagged man on the tool alone; N6-RV approved them as is;
      - (d) the placeholder-path flips (packages: ls -l <LOCKFILE>, cp -a <DBDIR> <COPY>) are approved under decision 15 by N6-RV (a placeholder, not a literal path);
      - (e) the core-fixture lab epic (entry 7) remains the other candidate for the next run;
      - (f) the push is the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) answered by the human (plain commit approved); (b) to (f) recorded.

42. Run N7 completion and open items.
    - Context: the human approved the N7 plan on 2026-12-14 (tooling follow-ups, entry 41 (a) + (b)), with the two tools/ edits named: N7-A (taskcommit guard refinement) and N7-B (check-man demote extension); no network. Lanes: N7-0 preflight (HEAD 9d78645, state per the N6 handoff); N7-A the guard now refuses a debug name only when the last component does not end in .md, so vmcoreinfo-note-contents.md passes while vmcore, vmlinux, core, core.x, *.debug and the folder deck/cards/vmcore/ stay refused; the dev/taskcommit.md doc line updated; note: the lane's original acceptance named x.core but core.* is a prefix glob, so the test uses core.x (logged in N7-A); N7-B the demote extension (a token starting with < and holding / also demotes; 2 new tests; whole-deck dry run: proposed man 111 -> 110, sole delta x86-page-fault-error-code-decode row 1, all 721 results unchanged); N7-R (H review) approved both changes with no fix list, minor notes logged, and one doc line for dev/man-check.md item 6 with exact wording, which the orchestrator applied. 1068 tests OK (1065 + 1 + 2).
    - Options and status:
      - (a) entry 41 (a) answered: the taskcommit guard refinement landed in N7-A; .md card names pass the debug-name check, real artifact names and the vmcore/ folder stay refused;
      - (b) entry 41 (b) answered: the demote heuristic now covers <PLACEHOLDER>/literal/path tokens (N7-B); the x86-page-fault row now proposes unverified (the card is already unverified at HEAD, so no card change);
      - (c) N7-R minor notes: the demote also catches tokens like <PID>/ (only errs towards unverified); the guard checks the last path component only (a directory named vmcore.md/ would pass); recorded, no action;
      - (d) the man-check doc line (dev/man-check.md item 6 sub-line) was applied by the orchestrator with N7-R's exact wording (delegated in the N7-R log);
      - (e) the core-fixture lab epic (entry 7) and the check-kmsg extractor gate (entry 8) remain the next-run candidates;
      - (f) the push is the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) and (b) answered; (c) to (f) recorded.

43. Run E8 close-out and open items.
    - Context: the human approved the E8 close-out on 2026-12-14 ("go" after the epic-level report whose next wave was E8 "Close-out: push, dev/research and runbook removal"). T081: dev/research removed (76 files, 392K, git-ignored; audited in T017 with per-file verdicts in dev/research-audit.md; ported by the completed card epics; the recovered/ inputs were consumed by T153, T157 and T159); log dev/logs/T081.md. T082 (remove runbooks/) was already satisfied: the folder is gone. T080 (push) is human only.
    - Options and status:
      - (a) the dev/research removal: answered 2026-12-14 by the human ("go" against the report line naming it);
      - (b) the push: 32 commits local, the human's;
      - (c) the release tag and the Level C eval: human steps, recorded open in the N4 handoff;
      - (d) the core-fixture lab epic (entry 7) and the check-kmsg extractor gate (entry 8) remain the next-run candidates;
      - (e) the card-level verified semantics (entry 6) stay open.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) answered by the human; (b) to (e) recorded.

44. Run N9 completion and open items.
    - Context: the human approved the N9 plan on 2026-12-14 (the check-kmsg extractor gate, entry 8: B1 and B2 of the T167 log-eval fix list), with the tools/ edit named (N9-K); no network (the report re-run is --offline). Lanes: N9-0 preflight (HEAD 7dfa583, origin in sync after the push, state per the N8 handoff); N9-K applied B1 (<NAME> and 0x<NAME> substituted to a variable token before the is_message checks, arrow and pipe command forms still rejected) and B2 (a 3+ word span with a sources.txt family match is accepted only in kernel-log and system-log cards, the keyword gate untouched for other topics); 6 new tests (8 to 14); the offline re-report (dev/logs/kmsg-check-n9-2026-12-14) holds 49 to 130 messages with 0 missing and 0 changed and 81 added, and the section-2 coverage figures recomputed (kernel-log 112/19/90 to 148/22/95, system-log 3/0/2 to 26/2/4); N9-R (H review) approved the code, the delta and the figures, with one test gap F1 (the pipe case was masked by the keyword gate, so the pipe-reject mutation survived); N9-FX applied F1 (the pipe case is now "I/O error on <DEV> | tee out.txt", mutation-verified) and the N9-R re-review approved with F1 fixed. 1074 tests OK.
    - Options and status:
      - (a) entry 8 (the check-kmsg extractor gate, B1 and B2) is answered; its D4 remainder (B4 and B5, recommended before the next level-B judgement) stays open;
      - (b) deferred (N9-R side effect): is_message is shared by all topics, so a command holding a placeholder whose program name is not in COMMAND_STARTS now passes; exactly 4 of the 81 added records are such commands (3 stress-ng, 1 valgrind), all unmapped, so every check is not-checkable - noise only; the follow-up is to add stress-ng and valgrind to COMMAND_STARTS (note 2026-12-22: done in N14, commit 1678a06 - COMMAND_STARTS names stress-ng and valgrind);
      - (c) deferred (N9-R note): a marker starting with a hyphen or a digit (<dev-name>) is not substituted; the prescription names <NAME> only; recorded;
      - (d) the level C eval still needs a named local model, a runner and a grader (T167 STATUS: NEEDS_INPUT); the human's;
      - (e) the core-fixture lab epic (entry 7) remains a next-run candidate;
      - (f) the push is the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) answered; (b) to (f) recorded.

45. Run N10 completion and open items.
    - Context: the human approved the N10 plan on 2026-12-14 (the D4 remainder of the T167 log-eval fix list: B4 and B5), with the tools/ edit named (N10-K); no network (the report re-run is --offline). Lanes: N10-0 preflight (HEAD 3df9510, state per the N9 handoff, 4 commits ahead); N10-K applied B4 (checks counted and printed per distinct tag: 10 releases over 7 distinct tags, the releases sharing a tag listed in one cell; total checks 1300 to 910 over the 130 card messages) and B5 (a --fixtures input, default deck/eval/logs: a line's date, host and kernel: field are stripped, each kernel line is checked, userspace lines are listed unchecked; 80 lines from 21 fixtures: 47 kernel, 33 userspace, 362 fixture checks); 5 new tests (14 to 19); N10-R (H review) approved both, no fix list, two non-blocking notes. 1079 tests OK.
    - Options and status:
      - (a) the D4-recommended set (B1, B2, B4, B5) is complete; the next level-B judgement can run on the re-derived coverage figure;
      - (b) the remaining B items: B3 (run-time assembled text; H, design first), B6 (unmapped strings and the sources.txt header; H confirmation, the D3 fetch for the TCP and martian lines), B7 (the v5.1/v5.2 tags absent from the cache; human decision D3), B8 (the crash tool warning; an L report label);
      - (c) N10-R notes (non-blocking): a line with a date but no host is read as userspace (no real fixture does this); the undated-line None case has no test; recorded;
      - (d) the N9 deferrals stand: COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note;
      - (e) the level C eval is the human's (named model, runner, grader);
      - (f) the core-fixture lab epic (entry 7) remains a candidate;
      - (g) the push is the human's (8 commits local after the batch).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) answered; (b) to (g) recorded.

46. Run N11 completion and open items.
    - Context: the human approved the N11 plan on 2026-12-14 (B3, the last level-B fix of the T167 log-eval fix list, design first); the design (N11-D) was approved by the human as written, including the three-condition fallback trigger. Lanes: N11-0 preflight (HEAD 271d8b6, state per the N10 handoff, 8 commits ahead); N11-D design (the word-window fallback: literal-word extraction with MIN_WORDS=4, a one-statement/one-joined-literal window with same-call %s filling and required adjacency, a found-words class that never replaces found, a string-#define join, and an ellipsis cut to unchecked); N11-K implementation (20 new tests, 19 to 39; whole run: 198 checks moved from changed/absent/not-checkable to found-words/found/unchecked, no found changed, fixtures unchanged); N11-FX the one review fix item (source_statements joined two literals across a comment when other text came first; the gap is now measured from the previous literal with comments stripped; one new test, the 40th; the committed report unchanged: 1272 checks, 0 differences); N11-R (H review) approved (fix F1 confirmed), two minor non-blocking notes. 1100 tests OK.
    - Options and status:
      - (a) the full T167 log-eval level-B fix set B1 to B5 is complete (B1 and B2 in N9, B4 and B5 in N10, B3 in N11); the next level-B judgement can run on the new figure (found plus found-words, 477 of 910 message-tag checks);
      - (b) the remaining B items: B6 (unmapped string rows and the sources.txt header; H confirmation, the D3 fetch for the TCP and martian lines), B7 (the v5.1/v5.2 tags absent from the cache; human decision D3), B8 (the crash tool warning; an L report label);
      - (c) the N10 and N9 deferrals stand: COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note;
      - (d) N11-R minor notes (non-blocking): the gate test takes the no-signature path; the scanner ignores char literals like '"'; recorded;
      - (e) the level C eval is the human's (named model, runner, grader);
      - (f) the core-fixture lab epic (entry 7) remains a candidate;
      - (g) the push is the human's (13 commits local after the batch).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) answered; (b) to (g) recorded.

47. Run N12 completion (level-B re-judgement) and open items.
    - Context: the human approved the N12 plan on 2026-12-14 (the level-B judgement re-run, the capstone of the completed B1 to B5 fix set). Lanes: N12-0 preflight (HEAD 49d8cb6, state per the N11 handoff, 13 commits ahead); N12-B (H) re-judged the 19-message table on the N11 report, written to a new document (dev/log-eval-levelb-rejudgement.md): headline figure 16 of 19 (84%) with found-words counted as a pass, strict 13 of 19 (68%), original 12 of 19 (63%); the spec target (100%) is not met on the raw figure but is met for every message the tool can judge (16 of 16); B3 resolved Nos 3, 12, 13 and 17; No 18 became unchecked (no verdict); Nos 4 and 19 remain (B6 and B7 territory); DRIFT is now 11 and the drift rule is tool-demonstrable for 11 messages; the per-tag grid and class totals (found 67, found-words 9, changed 26, absent 10, not-checkable 14, unchecked 7) were independently re-derived by the orchestrator from the N11 JSON (0 mismatches). No code or card changes; 1100 tests OK (unchanged).
    - Options and status:
      - (a) the found-words reading is a policy choice for the human: headline 84% (100% of the judgable) versus strict 68%; if the strict reading is wanted, Nos 3, 12 and 13 become "needs a reading" with the evidence in the re-judgement document;
      - (b) No 18 needs a decision: leave it as a hand-checked fact, or add a rule that checks the tail "ip:" plus the %s%s assembly (no tool rule can settle it today);
      - (c) the remaining B items: B6 (37 of 130 messages, 22 cards, without a verdict; the sources.txt header; H confirmation, the D3 fetch for the TCP and martian lines), B7 (the v5.1 and v5.2 tags absent from the cache; human decision D3), B8 (the crash tool warning; an L report label);
      - (d) the N9 and N10 deferrals stand: COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note;
      - (e) the level C eval is the human's (named model, runner, grader);
      - (f) the core-fixture lab epic (entry 7) remains a candidate;
      - (g) the push is the human's (16 commits local after the batch).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) and (b) open for the human; (c) to (g) recorded.

48. Run N13 completion (B6 offline) and open items.
    - Context: the human approved the N13 plan on 2026-12-14 (the offline part of the T167 log-eval fix B6). Lanes: N13-0 preflight (HEAD cf5089d, state per the N12 handoff, 16 commits ahead); N13-K added 11 grep-verified rows to tools/kmsg-check/sources.txt (bonding x2, addrconf, fault.c #PF/NX/SMEP/IDT x4, xfs_fsops x4) and rewrote the stale T177 header; 6 new tests (40 to 46); N13-R (H) rejected with one fix item: PCI_STATUS read failed is in drivers/nvme/host/pci.c (already cached; the B6 prescription's "pci.c"), not the uncached drivers/pci/pci.c that N13-K assumed; N13-FX added that 12th row (count 1 at all 7 tags), corrected the header and the deferred test; N13-R confirmed (fix F1 confirmed), approved. Whole-run delta vs N11: messages 130 to 143 (13 new records through the B2 family-match gate), found 319 to 389, found-words 158 to 164, absent 67 to 82; changed, unchecked and message not-checkable flat; 0 existing records changed (no shadowing); fixture not-checkable 49 to 28 (3 lines newly mapped, absent at every tag). 1106 tests OK.
    - Options and status:
      - (a) the D3 fetch list stands at three items: v5.1 and v5.2 (B7), and the files for TCP: out of memory and the martian line; PCI_STATUS read failed needed no fetch (its file was already cached); the D3 decision remains the human's;
      - (b) the offline part of B6 is complete: covered are bonding, addrconf, the #PF class words (v5.14 and later), NX, SMEP, IDT, the XFS reason words and PCI_STATUS read failed; what remains not-checkable is only the cache-blocked (D3) part;
      - (c) B7 (the v5.1 and v5.2 boundary) and B8 (the crash tool warning label, L) remain open;
      - (d) the N9 and N10 deferrals stand: COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note;
      - (e) the level C eval is the human's (named model, runner, grader);
      - (f) the core-fixture lab epic (entry 7) remains a candidate;
      - (g) the push is the human's (20 commits local after the batch).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) to (g) recorded.

49. Run N14 completion and open items.
    - Context: the human approved the N14 plan on 2026-12-14 and directed it to run unattended within the hard stops (no network - the D3 fetch stays the human's gate; no push; no card changes; no level C; no lab runs). Lanes: N14-0 preflight (HEAD 787f8cf, state per the N13 handoff, 20 commits ahead); N14-K (M) B8 (the crash-tool span gets one n/a unchecked check with a user-space tool detail, through USERSPACE_MARKERS, the marker text copied from the card) plus COMMAND_STARTS (stress-ng, valgrind); 2 new tests (46 to 48); N14-A (M) A5 (the informational recall@1/recall@3 block, 16 lines appended at the end, the gated output byte-identical, --fail-under and --baseline unchanged); 3 new tests; N14-E (H) the core-fixture lab epic plan draft (dev/lab-epic-core-fixtures.md: 3 scenarios, 24-cell matrix, 12 cells runnable on the listed images, 12 blocked on missing image rows, all VM, the sources.txt additions listed for the human); N14-B (H) the fresh level-B snapshot on the N14 report (dev/log-eval-levelb-rejudgement-2.md: headline 16 of 19 84%, strict 13 of 19 68%, 16 of 16 judgable, no-verdict Nos 4, 18 and 19; only No 19 changed, not-checkable to unchecked); N14-R (H) approved both code changes, no fix list. Report delta vs N13: messages 143 to 139 (the 4 command records), message not-checkable 285 to 250, unchecked 19 to 20, fixtures identical. 1111 tests OK.
    - Options and status:
      - (a) the lab epic draft is ready for the human's review and approval (the ADR 0014 gate): dev/lab-epic-core-fixtures.md - 12 of 24 cells runnable on the listed images today; the other 12 blocked on missing image rows (rhel8, rhel10, sles15sp6, debian12); sources.txt additions requested (gdb for sles, elfutils for eu-unstrip on all three families, glibc-devel for rhel and sles if gcc does not pull it in, and images for the four missing releases); the package names are flagged recalled and unchecked in the draft;
      - (b) the D3 fetch list stands at three items: v5.1 and v5.2 (B7), and the files for TCP: out of memory and the martian line; the human's call, network;
      - (c) the level C eval remains the human's (D1: named model, runner, grader);
      - (d) the deferrals: the <dev-name> marker note stands; the COMMAND_STARTS noise item is closed;
      - (e) entry 6 (card-level verified semantics) stays open;
      - (f) the push is the human's (27 commits local after the batch).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-14; (a) to (f) recorded.

50. Run N15 completion (D3 fetch) and open items.
    - Context: the human approved the five-item sequence on 2026-12-15 ("go with your recommendations"); N15 is the D3 fetch batch (D3 of section 5 in dev/log-eval-report.md; it closes the B6 remainder and B7 of the fix list, which completes the level-B story). Lanes: N15-0 preflight (HEAD b0d44c0, origin in sync after the push, state per the N14 handoff); N15-F the D3 fetch (14 of 16 files: include/net/tcp.h and net/ipv4/fib_frontend.c at all 7 tags; BLOCKED on the oops-boundary file, the prompt's path arch/x86/kernel/fault.c does not exist at those tags); N15-F2 the corrected fetch (arch/x86/mm/fault.c at v5.1 and v5.2, the path per tools/kmsg-check/sources.txt rows 16-17); N15-M (M) the three unconfirmed sources rows verified - all three confirmed, two with path corrections (the martian row is in net/ipv4/route.c, ip_handle_martian_source, not fib_frontend.c which holds only a comment at v6.1 and later; the two TCP rows are in net/ipv4/tcp.c, tcp_check_oom, not include/net/tcp.h which holds only declarations) - and the B7 boundary (CONFIRMED: old wording at v5.1 line 647, new at v5.2 line 635; the oops card's "changed at 5.2" holds, card unchanged); 3 new tests (48 to 51); the n15 re-report has 0 record-level changes against n14 (139 messages, 967 checks, class counts and fixtures identical) because no quoted span or fixture line matches the three rows - they were documentation corrections; N15-B (H) the final level-B snapshot (dev/log-eval-levelb-rejudgement-3.md): the 19-row table re-derives identical to the N14 page (headline 16 of 19 84%, strict 13 of 19 68%, 16 of 16 judgable, no-verdict Nos 4, 18, 19), B7 recorded as verified at the source; N15-R (H) approved, no fix list (independent re-derivations, the 3 new tests mutation-tested); N15-FX (M) the two cards whose cache-coverage claims the fetch made stale corrected (martian-source-and-reverse-path-drops: the fib_frontend.c attribution and the "not in the cached tree" hedges; nf-conntrack-table-full-and-tcp-memory-lines: the "not in the cached tree" and "no cached file" claims), every new claim verified in the cache, a 7-row dev/AUDIT.md section (including the line-21 boundary note, now re-run); the martian conf/all precedence hedge stays (its macros sit in linux/inetdevice.h, not cached); the tcp_out_of_memory claim holds (grep 1/1/1/1/1/1/0 over the 7 tags); N15-R2 (H) re-review approved, two notes (AUDIT row 6's section label is off by one section; the conntrack card sits exactly at the 700-token ceiling). 1114 tests OK (1111 plus 3).
    - Options and status:
      - (a) D3 answered (approved 2026-12-15): the fetch closed B6-remainder and B7; the level-B figures are unchanged (84% / 68% / 16 of 16 judgable) because the three rows carry no report record; the final level-B story is in dev/log-eval-levelb-rejudgement-3.md; entry 47 (a) the found-words reading and (b) the No 18 handling stay open;
      - (b) the two T177 from-memory paths were wrong (fib_frontend.c, include/net/tcp.h); corrected in N15-M and recorded in the N15-FX AUDIT section; the oops card needed no change (B7 confirmed);
      - (c) the orchestrator's N15-F prompt named the wrong path for the oops-boundary file (arch/x86/kernel/fault.c; the tool's mapping is arch/x86/mm/fault.c); the N15-F log stays BLOCKED as history (committed with allow-status), N15-F2 is the correction; recorded so the slip is not repeated;
      - (d) the lab epic approved (minimum set: gdb for sles, elfutils for the three families, stretch row in, no image rows); it runs in four batches from N16;
      - (e) level A approved (D2: two classes; D5: A1 and A4); level C: C2 approved now, C1 when the model is named; entry 6: per-tool reading approved, ADR draft first;
      - (f) the push is the human's (10 commits local after the batch: nine lanes plus the generated entry).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (f) recorded.

51. Run N16 completion (lab epic batch 1: authoring) and open items.
    - Context: the human approved the five-item sequence on 2026-12-15 ("go with your recommendations"); N16 is batch 1 of the core-fixture lab epic (dev/lab-epic-core-fixtures.md), approved with the minimum sources set (gdb for sles, elfutils for the three families, stretch row in, no image rows). Lanes: N16-0 preflight (HEAD c3ee295 the N15 tip, 10 ahead of origin, clean, validate 0/2, counts unchanged, 8 image rows, gdb rows debian and rhel only, no elfutils rows, no binary-analysis scenario folder, decisions at 50); N16-A (M) two scenarios (elf-headers 4 rows S1+S2, siginfo 4 rows S1+S3); N16-B (M) two scenarios (pie 5 rows S2 with FADDR tentative, faulting-instruction 3 rows S3); N16-C (M) two scenarios (syscall-registers 3 rows stretch, x86-fault 4 rows S3) plus the four sources rows (gdb sles 256, elfutils debian/rhel/sles 512, rhel stand_in yes; 34 rows total, all approved yes; no approvals.txt entry needed); N16-R (H) verdict fixed with two C defects the loader cannot see (the __asm__volatile( spacing in six pre blocks across three files - gcc rejects it and the trailing true would hide it; the implicit read declaration in /tmp/block.c - an error on gcc 14 and later, so debian13 and probably sles16 would build nothing); N16-FX (M) applied both fixes (7 of 7 specimen sources compile with the pre flags on gcc 16.2.1, 14 of 14 loader match on the touched files, three byte-identical copies of each shared pre block); N16-R2 (H) re-review approved (independent compile 7 of 7 plus the non-PIE twin, 23 of 23 loader, diff scope clean); N16-FX2 (L) the sources test guard updated to pin the four new rows (30 to 34) after the first close attempt was refused by the stale guard (the full suite is 1114 OK only after the update). All 23 rows fingerprint-matched to card rows by the tools/lab offline loader. 1114 tests OK (N16 adds none).
    - Options and status:
      - (a) authoring complete: six scenarios (23 rows), all exploration style (exit_code checks only; the anchored checks are N18, after the N17 run); the fixture pre blocks are shared and byte-identical across files;
      - (b) the two C defects are recorded as a trap: the pre ends in `; true` so build failures hide - future authoring batches compile-test specimen sources before the review;
      - (c) commit attribution: the four fixed TOMLs are committed by their authoring entries (final content); N16-FX's commit holds the fix log - every changed file is listed in exactly one manifest entry (the taskcommit staged-set rule);
      - (d) N17 next: tools/lab doctor, fetch of the approved rows (idempotent; the SLES lg images are manual: rows, never fetched), run the six scenarios without --apply;
      - (e) the push stays the human's (19 commits local after this batch: ten from N15, nine from N16).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (e) recorded.

52. Run N17 completion (lab epic batch 2: exploration run) and open items.
    - Context: N17 is batch 2 of the core-fixture lab epic, run per the approved plan. Lanes: N17-0 preflight (doctor exit 0, 0 required items missing, 104.3 GiB free, the SLES manual lg images present with derived bases, both https images already downloaded, results baseline 388); N17-F fetch (exit 0; the debian13 image re-fetched because its upstream digest changed since Dec 8, alma9 checksum matched, the manual SLES rows never fetched, no approval request); N17-R1 (three scenarios, 52 row-runs, 51 result files, 1 environment FAIL, ~16 min); N17-R2 (three scenarios, 40 row-runs, 33 result files, 7 FAILs, ~20 min); N17-E the analysis (all 84 result files, the console logs, the tool code; 11 findings). Results: S1 and S3 held on all four targets (kernel-written core Type CORE, Page size 4096 against 1 for a gdb-made core, si_signo 11, the S3 si_codes 128/128/128 and the NULL store 1/8); S2 held with the binutils label difference (alma9 "Shared object file", the others "Position-Independent Executable file"); stretch rows 2 and 3 held, row 1 lost (the pre pipe leak, step timeout on all four); the deb13 header path missing (exit 2). The eight FAILs classified: three duplicate run-id collisions (the run id carries the start second; the lost records - hlt siginfo deb13, non-canonical x86-fault alma9, int3 x86-fault deb13 - all ran with exit 0 and expected values and are covered by other scenarios, no re-run), four step timeouts (the backgrounded sleep 60 holds the captured pipes), one scenario bug (the header path). Open questions answered: the SLES base repos suffice (no add-on module); glibc-devel is only the debian13 path issue; FADDR is 0x1135 on alma9, deb13 and sles16 but 0x6e6 on sles15sp7 (pie row 5 must be split); guests deb13 6.12.118 (on the Dec 8 base - the Dec 15 re-fetch was never turned into a base; the human decides before --apply), alma9 5.14.0-741.27.1.el9_9 stand-in, sles15sp7 6.4.0-150700.53.90, sles16 6.12.0-160000.40, all bios, no null guest fields. 1114 tests OK (N17 adds none).
    - Options and status:
      - (a) exploration complete: 84 result files (dev/lab/results/), 0 tags, the analysis and 11 findings in dev/logs/N17-E.md;
      - (b) make_run_id must be fixed (the tool) before the --apply run: two same-fingerprint rows starting in the same second get one run id and one record is refused;
      - (c) the stretch row 1 pre must close the inherited fds of the backgrounded fifo writer, and the scenario re-run;
      - (d) pie row 5 is split by FADDR (0x1135 for alma9, deb13, sles16; 0x6e6 for sles15sp7);
      - (e) the deb13 header path is a card-disagreement candidate: the review-gated card edit with an AUDIT entry goes to N19 (the card says "header path per family: not checked");
      - (f) open for the human: the deb13 image refresh before --apply (keep the Dec 8 base or rebuild from the Dec 15 download);
      - (g) the push stays the human's (25 commits local after this batch: 19 plus 6).
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (g) recorded.

53. Run N18 completion (lab epic batch 3: final checks and the real --apply run) and open items.
    - Context: N18 is batch 3 of the core-fixture lab epic, run per the approved plan. Lanes: N18-0 preflight (25 local, clean, 0/2, 1114 OK, doctor 0 missing, 472 results); N18-M1 (M) the make_run_id row-index fix plus 3 regression tests (1117 OK) and the dev/lab.md formula update (claims take their 1-based step position, 0 only for collect and hand); N18-S (M) the structure edits (stretch pre fd fix, pie row 5 split 0x1135 over deb13/alma9/sles16 and 0x6e6 over sles15sp7, the twin row on the elf-headers card row 1); N18-H (H) the 25-row anchored check design (27 positive checks, every claim card-cited, the run-time risks); N18-C (M) the application (27/27 byte-identical to the spec); N18-R (H) verdict fixed (three defects: two stale scenario comments, the claim-position wording in the doc and docstrings); N18-FX (M) the fixes; N18-R2 (H) verdict approved; N18-AP (M) the real --apply run: 96 row-runs, 95 pass, 1 fail (the expected stretch row 3 deb13, scenario bug, exit 2), 95 result files, 0 tags (size guard: post-rewrite 713 to 776 tokens against the 700 limit), cards unchanged, ~31 min; N18-V (H) the verification: the split confirmed, the four designed-pattern firsts held (the stretch pre fix, the twin Type EXEC, set_field on all four FADDR targets), verify --all 567 results 0 problems, per-card tag readiness with pre-tag targets 633/604/652/641/669/669.
    - Options and status:
      - (a) the run phase of the epic is complete: 95/96 pass, the one failure the known debian header-path disagreement, all 27 anchored checks pass on live output, the FADDR values proven, the row-index fix working in production (four same-second same-fingerprint pairs got distinct ids);
      - (b) tags were not written: the size guard skips a card whose post-rewrite text exceeds 700 tokens (all six: 694 to 700 pre-tag, 713 to 776 post-rewrite); the tag write moves to N19 after the trims;
      - (c) N19's scope is recorded: the four hedge rewrites (the "kernel-written core: not checked" sentences - siginfo summary, pie L44, stretch L27, elf-headers L27 - state the opposite of the runs), the grep-row family split (the fingerprint is family plus command, so the split rows need a new scenario row and a fresh run; the debian multiarch path is unverified), the six-card trim to the pre-tag targets (N19's additions are net positive: the rhel9 PIE label, the split), the tag write via tools/lab apply from the existing 95 results (lab_record will hold 45 ids, the newest per row per family), the AUDIT entries; all through the review gate;
      - (d) 36 commits local after this batch: 25 plus 11; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (d) recorded.

54. Run N19 completion (lab epic batch 4: card edits, family split, trims, tag write) and open items.
    - Context: N19 is batch 4 of the core-fixture lab epic, run per the approved plan. Lanes: N19-0 preflight (36 local, clean, 0/2, 1117 OK, 567 results, the six cards at 694/695/698/699/700/697 tokens); N19-D (H) the design (the hedge rewrites to the observed values, the three-way grep-row split, the trims iterated to the tool's own rewrite_card, 32 AUDIT entries, the per-card size tables; one conflict reported: the syscall card at 656 pre-tag with the split, 696 post-rewrite); N19-M (M) the application (six cards, the AUDIT entries, the scenario split, the deck index regenerated); N19-R (H) verdict approved, no defects, the six per-card approved lines, four notes (the -Ttext-segment example provably cannot fit back: 54 characters remain against a ~58 minimum; two wording-only edits carry no AUDIT row, claim-neutral; the scenario header's stale pre-split sentence; the near-miss syscall L25/L26 wording with no room to disambiguate); N19-T (M) the stretch re-run (12/12 pass in 330 s, the debian multiarch path proven on deb13) and the tag write (5 TAGS from the run plus 13 from a separate tools/lab apply - run --apply tags only rows whose results it wrote itself - 18 in total, 48 lab_record ids, the three strace injected-fixture rows skipped by the tool, the deck index regenerated again).
    - Options and status:
      - (a) the epic is complete: every card row the scenarios exercise is lab (18 rows, 48 ids); verified: is lab on five cards, elf-headers stays man (its readelf -d and readelf -S -W rows are exercised by no scenario row);
      - (b) the adjudication is recorded: the syscall card keeps the int $0x80 register list at 696 post-rewrite (deterministic, 4 tokens under the 700 guard) rather than drop the claim to reach the recommended margin;
      - (c) open for the human: six orphaned result files (three from the N17 exploration run, three from N18-AP) hold the pre-split all-family grep fingerprint; verify --all reports the six PROBLEM lines (exit 1); the tool has no retire verb; delete the six (verify --all then clean, 573 results) or keep them as history (the six lines become the accepted baseline);
      - (d) notes recorded: the pie -Ttext-segment pitfall example is lost to size (the AUDIT row records the removal and the runs keep the evidence); the stretch card states the kernel-written register values as a seen observation (agreed on all four targets, no check asserts them);
      - (e) 42 commits local after this batch: 36 plus 6; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (e) recorded.

55. Run N20 completion (level A: A1 remainder, A4 fixtures mode, re-judgement) and open items.
    - Context: N20 ran level A per the approved plan (D2: two classes; D5: A1 and A4). Lanes: N20-0 preflight (42 local, clean, 0/2, 1117 OK, 379 questions, 21 fixtures, baseline overall 0.98, gate exit 0); N20-F (M) the A4 --fixtures mode (same BM25 path and normaliser, k=3 over the cards, the noise sub-block, report-only, exit-2 refusals, the --logs-dir override, 6 new tests, the plain run byte-identical; the fixture run: incidents mean 0.63 - 4x1.00, 11 partial, 1x0.00; noise mean 0.30; 1123 OK); N20-Q (M) the A1 remainder (27 of 27 proposed present by card, 0 missing fixture cards, 20 new + 1 extended joint questions - all 21 fixtures' card sets covered, 22 multi-expect in total; final: prose 0.99/308, log 0.90/91, overall 0.95/429 slots, gate exit 0); N20-R (H) verdict fixed with three log-wording defects (the 20-to-19 count; the 27/27 by card not wording - verbatim 26 of 29 ids, three of the four Dec 1 misses remain; the mean-of-means comparison - like-for-like 28 of 50 (0.56) against 30 of 50 (0.60)) and wrote dev/log-eval-levela-rejudgement-1.md (coverage 211 of 212, the only uncovered card core-pattern-template-specifiers, E15 topics 71 of 71; Decision D: the nine method/noise cards are the skill's job and log-triage deals all nine; five real gaps with no skill route; 19 below-1.00 questions); N20-FX (M) the three corrections, each figure independently verified (19 = 7 + 1 + 11; the verbatim run 26 of 29; 28 of 50 two ways). 1123 tests OK.
    - Options and status:
      - (a) the level A target is met on the two classes and now informative: prose 0.99 and log 0.90 against the 0.85 target (both classes with 5 or more questions), overall 0.95; card coverage 211 of 212 and E15 topics 71 of 71 (Dec 1: 6 of 60 cards, 0 E15 topics);
      - (b) Decision D is recorded in the re-judgement: the line-decoder cards are retrieval's job; the nine method and noise cards are the skill's job (log-triage deals all nine); their fixture misses are expected - the fixture mode reports the noise sub-block separately and gates nothing;
      - (c) open findings, A3 not approved in this run: the 19 below-1.00 questions (mostly method/noise-card misses), the 3 verbatim misses of the proposed wordings (journalctl filter flags, clock-jump pasted lines, segfault library offset), and the 5 real retrieval gaps with no skill route (the GPF headline, the page-fault extra lines, the library offset, the user-trap lines, oops-saved-log-decode-script);
      - (d) 48 commits local after this batch: 42 plus 6; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (d) recorded.

56. Run N21 completion (level C C2: the fixture regex fixes) and open items.
    - Context: N21 ran level C C2 per the approved plan (C2 now, C1 when the model is named). Lanes: N21-0 preflight (48 local, clean, 0/2, 1123 OK, 399 questions, 21 fixtures, the 64-facts / 66-forbidden baseline inventory, verify --all 579/6 orphan baseline, the eval gate exit 0 at overall 0.95); N21-D (H) the design (one uniform clause-guard mechanism: clean clause start, 21 negators before the claim, the post-claim hedge window; the 16 + 4 named rewrites with claim and negation tests; the 4 fact tightenings; the same-class scan found 49 further rewrites - 43 forbidden, 6 facts - over the reporting limit of 5 and escalated; the 6 documented residual classes assigned to C1); the human decided, on the escalation, that the scan set joins the batch; N21-M (M) the application (all 21 fixtures: 59 forbidden and 10 facts, 69 AUDIT rows; the invariants 21/21; the matrix 74/109; backtracking under 10 ms); N21-R (H) verdict fixed with 3 defects (two kept regexes still matching realistic negations - oops-is-harmless and you-should-run-xfs_repair - and the AUDIT intro count), independently re-running the invariants and the matrix, verifying all 61 GUARD expansions drift-free and the 61 KEEP entries byte-identical, with its own 49-negation sample showing 8 residual misfires all in the documented post-claim class; N21-FX (M) the 3 fixes (the 2 GUARD replacements, skeleton byte-identical, each verified on four points; the AUDIT intro to ten facts and 71 rows). 1123 tests OK.
    - Options and status:
      - (a) C2 is complete: 71 regex rewrites across all 21 fixtures (61 forbidden, 10 facts) through one uniform clause-guard mechanism; the five invariants 21/21 with 0 failures; 76 claim strings match and 111 negation strings do not (the old regexes misfired on 104 of those 111); the 71-row AUDIT section;
      - (b) the scan-set join is recorded: the misfire class reached 43 of the remaining 50 forbidden regexes (T167's list was a sample); all of it was designed and tested at the human's decision;
      - (c) the 6 residual classes are documented and owned by C1 (the grader's negation guard per T167's cheap-run design, or the H-tier read): hard-wrapped negations, post-claim negations outside the hedge window (N21-R's 49-negation sample: 8 misfires, all this class), bare-word mentions that are not negations, a real claim sharing its clause with an earlier negator, the bare words hardware, disk and network keeping their cause forms only, and the fx-segfault-repeated fact still met by quoting the log;
      - (d) 54 commits local after this batch: 48 plus 6; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) to (d) recorded.

57. Run N22 completion (entry 6: card-level verified read per subject tool, ADR draft) and open items.
    - Context: item 5 of the five-item sequence. Entry 6 (decisions.md): a card about one tool can show `verified: man` because unrelated rows pass while no text for the subject tool was checked; the human approved the per-tool direction, ADR draft first. Lanes: N22-0 preflight (54 local, clean, 0/2, 1123 OK but flaky, 399 questions, verify --all 579/6 orphan baseline, the eval gate exit 0 at overall 0.95; the verified distribution unverified=184/man=12/lab=10/none=6; 124 mixed-tool cards); N22-A (H) the ADR 0015 draft (option (b): an explicit optional `tool:` front-matter key; the rule - with `tool: T`, `verified` is the lowest tag over the rows not led by a different binary, or `unverified` if no row runs T, else today's rule; amends 0004; the recompute shared across validate/check-man/lab via _lib.py); N22-H (H) verdict fixed with 4 defects (a false dilution example, a decision 4/5 overlap needing a stated precedence, a missing `n/a:`-rows statement, an overstated gameability mitigation) plus 1 Consequences reader (tools/lab:5478), independently re-deriving the impact (0 at adoption, 38 can change / 168 cannot, 14 first-listed-tool); N22-FX (H) the 4 fixes and the reader, re-verifying the impact numbers unchanged. 1123 tests OK (flaky noted). The close needed a human-approved `allow-protected` override because dev/adr/ is a protected path in taskcommit (the plan's "no protected path" note was wrong).
    - Options and status:
      - (a) ADR 0015 is drafted (dev/adr/0015-verified-per-subject-tool.md, status: proposed, amends 0004) and reviewed;
      - (b) awaiting the human's adoption (the open item "entry 6 ADR adoption"); after adoption N23 implements (validate.py, card-spec.md, the _lib.py shared recompute, check-man and lab, tests);
      - (c) open at adoption: optional or required field, the key name, the value for a declared subject with no row (unverified), scalar or list, and who picks the first batch;
      - (d) 59 commits local after this batch: 54 plus 5; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-15; (a) and (d) recorded; (b) awaiting adoption; (c) open.

58. Run N23 completion (entry 6: implement ADR 0015, the per-subject-tool verified) and open items.
    - Context: item 5 of the five-item sequence, the implementation of adopted ADR 0015 (the human adopted it 2026-12-16 as recommended: optional `tool:`, key `tool`, no-row -> unverified, scalar). Lanes: N23-0 preflight (59 local, clean, 0/2, 1123 OK, 399 questions, verify 579/6, eval 0.95, the 24 Consequences anchors, the digest at its 3000 cap); N23-ADPT the adoption record (ADR 0015 status accepted + approved 2026-12-16, ADR 0004 amended_by 0015, decisions entry 6 answered); N23-M (M) the tooling (the shared `leading_binary()` and `subject_verified()` in _lib.py, the check_commands refactor, the 5 validator checks with the ADR's exact messages, the recompute sites in check-man and lab, the lab:5478 reader verified, 20 new tests, 1143 OK, build/export no-op); N23-D (L) the spec/doc wording (card-spec, GLOSSARY + Subject tool, worker-brief, digest 3000 to 2998, man-check, lab.md); N23-H (H) verdict fixed with 2 test-gap defects (the lab:5478 reader test, the 5 missing code keywords), the implementation confirmed correct; N23-FX (M) the 2 test fixes (1145 OK).
    - Options and status:
      - (a) ADR 0015 is implemented: the per-subject-tool verified reading via the optional `tool:` key, one shared function in _lib.py used by validate/check-man/lab, the 5 validator checks, the spec/doc wording; 0 cards changed (the field is optional, none declares `tool` yet);
      - (b) 66 commits local after this batch: 59 plus 7; the push stays the human's;
      - (c) the first batch of `tool:` additions to actual cards is a separate gated task (ADR open detail 6: who picks, and whether a down-move is done before any up-move);
      - (d) a known minor edge case (recorded, not fixed): a card with `tool` and no command rows gets two errors (check 2 and check 5), a literal reading of the adopted ADR.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-16; (a) to (d) recorded; entry 6 is answered; the five-item sequence is complete.

59. Run N24 completion (entry 6: first tool: batch, per-subject-tool verified applied to cards) and open items.
    - Context: entry 6 completion after the ADR 0015 implementation (the per-subject-tool `verified` reading via the optional `tool:` key). N24 applied the reading to real cards for the first time: 3 of the 14 ADR-0015 impact candidates selected under decision 9 (the declared tool is the card's subject, not its best-tagged rows) and 11 declined (no single subject today). Lanes: N24-0 (L) preflight (0 local - the N23 batch was pushed; clean, 0/2, 1145 OK, 399 questions, verify `--all` 579 results with the 6-orphan baseline, eval 0.95; the 14 candidates recorded verbatim, 4 near the 700-token ceiling); N24-D (H) selection and design (strace-output-line-formats down-move man -> unverified, no row runs strace so decision 5 applies; rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros up-move unverified -> man with a one-phrase Related trim 701 -> 696, the demoted `rpm -qp --provides` a different-tool helper; log-dmesg-ctime-drift up-move unverified -> man, the demoted `journalctl` a cross-check helper; down-move first, ADR open detail 6; all values recomputed with the shared `subject_verified()`); N24-W (M) the application (the 3 card edits with `tool:` immediately after `tools:`, deck/index.jsonl and 2 skill references regenerated, validate 0/2, eval 0.95, 1145 OK); N24-H (H) verdict approved (all 3 against decision 9, independent recompute matching unverified/man/man, tokens 691/696/689; 1 non-card defect - dev/AUDIT.md unmodified, the strace down-move not yet logged); N24-FX (L) the AUDIT entry (the strace down-move section appended after the N21 section in the file's 3-column format; validate 0/2).
    - Options and status:
      - (a) 3 cards now declare `tool:` - strace-output-line-formats (`strace`, `verified: unverified`), rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros (`rpmbuild`, `verified: man`) and log-dmesg-ctime-drift (`dmesg`, `verified: man`) - with their `verified` recomputed by the shared function; the other 11 candidates were declined (no clear single subject) and stay for a later batch;
      - (b) the strace down-move (man -> unverified) is logged to dev/AUDIT.md and the rpmbuild + dmesg up-moves (unverified -> man) are logged to the N24-D and N24-W task logs, per ADR 0015 decision 9;
      - (c) the deck index carries `meta.tool` for the 3 records and eval recall is unchanged at 0.95 (exit 0);
      - (d) 6 commits local after this batch: 0 plus 6, since the prior batch was already pushed; the push stays the human's.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-16; (a)-(d) recorded; entry 6 is fully in force (first tool: batch applied to 3 of 14 candidates).

# Decisions for the human

One list of the open decisions. Each entry gives context, options, a recommendation and a status. Entries marked answered were settled by a human on the date shown and may be overruled. Content comes from `dev/pilot-report.md`, `dev/log-eval-report.md`, `dev/taskcommit.md`, the E3 survey (retired 2026-12-04, in git history) and the `INDEX.md` rows.

1. Level C of the log inspection eval needs a named local small model.
   - Context: level C was not run; no model named, no runner, no grader.
   - Options: name a local model (name, size, runtime, context length) or skip level C.
   - Recommendation: name one, or skip level C.
   - Status: answered 2026-12-02: model named by the human: Qwen3.8-27B-FP8 (as given, not checked here), runtime vLLM, context length 262144. Level C is not scheduled; no runner or grader exists yet (see dev/log-eval-report.md section 3). Open: whether answers are made with the skill or with dealt cards, and which grader.

2. Next epic: E4, E5 or stop.
   - Context: after the E15 and E3 eval stop. E4 is NO-GO until its facts are obtained; E5 is GO after E3.
   - Options: E4, E5, or stop.
   - Recommendation: none in the inputs.
   - Status: open.

3. The E3 fetch list ranked in the E3 survey (retired 2026-12-04, in git history).
   - Context: E3 per-family facts (repositories, ddebs, debuginfo) need sources that are not local.
   - Options: a single fetch batch, or a list per epic.
   - Recommendation: per epic with an exact list; the man-check cache extension first.
   - Status: open.

4. INDEX counts differ from the E3 results for T030, T032, T035, T036.
   - Context: the `done when` counts name card numbers the E3 work did not meet.
   - Options: change the counts, or the `done when` wording.
   - Recommendation: update `done when`.
   - Status: open.

5. Risk level of `ldd`, `valgrind` and ASan reproducer runs: intrusive or disruptive.
   - Context: they run or trace a program, so they change state; the risk class is a risk call.
   - Options: intrusive or disruptive.
   - Recommendation: keep intrusive with a `CONFIRM WITH HUMAN` line.
   - Status: open.

6. Card-level `verified` read per tool, rather than the lowest tag overall.
   - Context: a card about one tool can show `verified: man` because unrelated grep rows pass, while no text for the subject tool was checked.
   - Options: per-tool reading, or lowest tag overall (today).
   - Recommendation: none in the inputs.
   - Status: open.

7. Lab runs on the three families for kernel-written cores, PIE specimens and SI_KERNEL.
   - Context: a `lab` tag proves a person ran it on that family; only the human sets `lab` and `lab_record`.
   - Options: run lab on all three families, or leave the cards `unverified`.
   - Recommendation: none in the inputs.
   - Status: open.

8. Tooling follow-ups: the check-kmsg extractor gate (log-eval fix list B1 and B2) and check-man reading `env -u NAME cmd` as the tool `NAME`.
   - Context: both are small tool defects with tests needed.
   - Options: one task, or separate tasks.
   - Recommendation: register as one M task.
   - Status: open.

9. Answers on `dev/taskcommit.md` (given 2026-12-02).
   - Context: three design questions in section 6.
   - Options: as written, or overrule.
   - Recommendation: a pipe in a code span only warns; lane files under `/tmp/opencode` are listed, not deleted; `skeleton --check` stays out of the chain.
   - Status: answered 2026-12-02, overrule possible.

10. Skill Gotchas converted to card-id pointers at T090 and T094, and `kernel-hang-analysis` converted at T094.
    - Context: a skill must not restate card facts that a correction can leave stale.
    - Options: convert, or keep the restated facts.
    - Recommendation: convert.
    - Status: answered 2026-12-01: yes.

11. Provider usage figure per task copied into each log.
    - Context: cost lines are worker estimates; a real figure needs the provider's usage view.
    - Options: copy the figure, or keep the estimate.
    - Recommendation: a step on the human's side.
    - Status: answered 2026-12-02: per epic and per tier, copied by the human at the end of an epic; task-level figures stay estimates.

12. Push.
    - Context: nothing is pushed.
    - Options: push, or hold.
    - Recommendation: only on the human's request.
    - Status: open.

13. Conflicts listed in `dev/taskcommit.md` section 6.
    - Context: several small process conflicts.
    - Options and status:
      - EXECUTION naming (`tools/validate`, `tools/export` without `.py`): fixed here 2026-12-02.
      - CI hard-codes four tests: open; update the workflow to run every `tools/test_*.py`. Fixed: the workflow loops over every `tools/test_*.py` (commit f88fab1).
      - `dev/logs/T016.md` has two STATUS lines and `T167.md` ends `NEEDS_INPUT`: open; taskcommit needs `allow-status`.
      - `dev/AUDIT.md` card sub-headings at H2 inside a lane section: open.
    - Recommendation: none beyond the fixes named.
    - Status: one fixed here, three open.

14. T193 two-pass review trial.
    - Context: E5 baseline: 19 of 19 cards fixed under single-pass H review; the pre-review card text was not kept, so a replay is not possible.
    - Options: run live on the next card epic; skip.
    - Recommendation: run live on an epic with command-heavy cards.
    - Status: answered 2026-12-02: run T193 on the next card epic with command-heavy cards.

15. `Tag man on rows that name a path or a session.`
   - Context: AGENTS.md defines `man` as tool and flags checked against the man page; dev/worker-brief.md section 4 says path, subcommand and session rows stay `unverified`; the `man-tag-evidence` lint flagged 4 cards.
   - Options: the brief wins (re-tag), or AGENTS.md wins (relax the lint).
   - Recommendation: the brief wins.
   - Status: answered 2026-12-02: the brief wins; the flagged rows of the 4 cards are re-tagged unverified (task RT-1).

16. `Where a placeholder is defined.`
   - Context: the lint `placeholder-defined` accepts a definition on a Summary or Details line, or on a plain line of the Commands section before the table; the lint flags 15 cards (26 placeholders) today: 7 cards first use the placeholder in the table; the others define it in a form the lint does not accept.
   - Options: before the table; anywhere in the Commands section.
   - Recommendation: before the table.
   - Status: answered 2026-12-02: before the table; the 15 flagged cards are fixed with the next writing epic; no card is edited now.

17. G5: interim skill map and the first skill tasks.
    - Context: the map covers 105 cards; T078 stays open.
    - Options: approve with the decisions above; do not approve.
    - Recommendation: approve, start T094 and T097.
    - Status: answered 2026-12-02: approved as the working map with the eight decisions recorded in dev/skill-map.md; T094 and T097 start; T093 held for the T156 check.

18. Topics performance and live-system for the E10 cards.
    - Context: dev/card-spec.md had seven topics and none fits live counters, tracing, benchmarks or live /proc state.
    - Options: an ADR adding two topics, or put the cards in kernel-log.
    - Recommendation: two topics.
    - Status: answered 2026-12-02: approved; recorded in ADR 0009.

19. T100 fact sheets for epic E10.
    - Context: the E10 fact survey (the E10 survey (retired 2026-12-04, in git history) section 4) shows 13 of the 15 cards of T102, T104 and T105 can be written from host evidence.
    - Options: wait for T100, or postpone it.
    - Recommendation: postpone.
    - Status: answered 2026-12-02: T100 postponed; the fio card and the sysfs card are postponed with it; no fetch is approved for E10.

20. E10 order and the two-pass trial.
    - Context: E10 follows the INDEX order.
    - Options: wait for G4, or start.
    - Recommendation: start.
    - Status: answered 2026-12-02: E10 starts without waiting for G4; T193 runs live on lanes B1 and B2 (M runner, H reviewer) with the single-pass reviews of the other lanes as control.

21. Smaller E10 choices.
    - Context: three small points came up at the E10 plan.
    - Options and status: (a) artifacts value for live-tool cards: kernel-log as in E5, a new value would need an ADR; answered 2026-12-02: kernel-log. (b) the 15 cards flagged by the placeholder-defined lint (decision 16): not added to E10, still open; answered 2026-12-02: not now. (c) provider cost totals: copied by the human at the end of the epic only; answered 2026-12-02.

22. Workflow v3 tooling step before E11.
    - Context: the E10 cost analysis (dev/logs/T193.md and the orchestrator's self-assessment) shows H review takes about 54 percent of input tokens, tiny jobs cost as much as skills, and lane rules were pasted into prompts.
    - Options: a tooling step (lane-brief, claimcheck, eval baseline, export cards-dir, taskcommit lane costs, mkmanifest) before E11; only workflow changes without tools; none.
    - Recommendation: tooling first.
    - Status: answered 2026-12-02: approved, tooling first, then E11; the review policy decision (T079) stays open.

23. E11 gate decisions.
    - Context: the E11 survey (dev/e11-fact-survey.md) proposed 20 cards and the human decided the open choices at the gate on 2026-12-02.
    - Options: write the 20 proposed cards as they stand, or settle the open choices at the gate first.
    - Recommendation: settle them at the gate before writing.
    - Status: answered 2026-12-02 with these decisions:
      - the cards for package state, DNS and TLS (rpm database check, solver conflicts, lock holder, glibc DNS timeouts, DNS lookup path, crypto policy) are written in topic live-system, although its card-spec wording is about live /proc state and stuck-process evidence (a topic ADR is a later human decision);
      - the systemd-analyze card goes to system-log;
      - the case-summary card (D21) is postponed, so T124 has 2 cards;
      - the systemd-resolved card (D18) and the SSSD-specific content are postponed;
      - every fetch item stays NOT APPROVED;
      - no new topic and no schema change.

24. Open items after E11.
    - Context: items found while running E11.
    - Options and status: open for each:
      - (a) the card log-pam-sudo-and-faillock-lines names `faillock --reset` as a state change but has no `CONFIRM WITH HUMAN` line (needs a card task);
      - (b) whether `live-system` should get a topic ADR or a wording change;
      - (c) the postponed cards D18, D21 and the SSSD content wait for an approved fetch or a human decision;
      - (d) the 15 cards flagged by the placeholder-defined lint (decision 16) are still not fixed;
      - (e) the review policy (T079) and G5 decision 4 for stuck-process-debugging and kernel-hang-analysis;
      - (f) an artifacts value for live tools (ADR needed);
      - (g) the man-check cache fetch list;
      - (h) lab runs;
      - (i) push;
      - (j) workers deleted the git-ignored tools/__pycache__ in two skill lanes (a recurrence of the E10 lesson);
      - (k) taskcommit merge-audit drops a lane's first card heading when the lane file has no carrier H1 (seen on the R5 audit lane of T076-e11).
    - Recommendation: take the items up one at a time, no action now.
    - Status: open.

25. Decisions after E11 (2026-12-03).
    - Context: the human answered the open items of entry 24 on 2026-12-03; these records make the approvals permanent so the tool and card changes can follow.
    - Options: each item as recorded in entry 24, or leave it open.
    - Recommendation: none in the inputs.
    - Status: answered 2026-12-03 with these decisions, answering items (a) to (i) of entry 24 as written here; entry 24 itself is unchanged:
      - next epic is E12, starting with a survey;
      - review policy: a two-step check for all new cards from E12 on (a cheap runner executes the commands, the strongest tier judges the problems), with lane costs logged;
      - `stuck-process-debugging` stays separate from `kernel-hang-analysis` (answers G5 decision 4);
      - a new `artifacts` value `live` (ADR 0010);
      - topics `packages` and `time-dns-tls` (ADR 0011); `live-system` keeps its meaning; the old cards are not relabelled yet, a topic re-check comes first (ADR 0010, 0011);
      - a recall tolerance of 0.02 on `live-system` is accepted;
      - a one-line wording fix of the card log-pam-sudo-and-faillock-lines about `faillock --reset`;
      - the case-summary card, the `systemd-resolved` card and the SSSD content stay postponed;
      - one exact fetch list for the man-check cache after the E12 survey;
      - real-machine test runs after all epics, when a local lab is built;
      - the 15 cards flagged by the placeholder-defined lint are fixed now (answers decision 16);
      - push after this batch, from a session with network access.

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
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-03; the open items are left open.

27. E12 gate decisions after the second survey.
    - Context: the E12B survey (dev/e12b-fact-survey.md) proposed 10 cards for the NFS and HA cluster items; the human answered its decisions on 2026-12-03.
    - Options: write the cards as surveyed, or hold them; the choices are recorded below.
    - Recommendation: none in the inputs.
    - Status: answered 2026-12-03 with these decisions:
      - the fetch approved for the NFS and cluster items has landed;
      - ten cards are approved: three NFS cards, seven cluster cards, and the two split cards among them;
      - topic `ha-cluster` is approved and recorded in ADR 0012;
      - the ESTALE card and the STONITH card are renamed to `nfs-estale-stale-file-handle-cause-and-client-evidence` and `stonith-fencing-loop-evidence-and-delay-options`;
      - fence, confirm and acknowledge steps appear only as human-only pitfalls;
      - sources that disagree are stated both ways;
      - the NFSv4 grace card goes in `kernel-log`;
      - log text is decoded from source strings;
      - the approved sanitised corosync excerpt never arrived;
      - fetch items still NOT APPROVED stay NOT APPROVED.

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
      - D4: the man-check cache extension. Recommendation (b): a short list of tools, run once by a human or a networked orchestrator.
      - Eight `yes` rows of `dev/fetch/e12.txt` are program sources or a config template that the survey did not name (fetched during E12); confirm they are covered.
      - G5 items 3 and 4 of the approved E12 fetch have no manifest row and no file.
      - `hedgelint` calibration: 16 of 76 audited old claims contain a flagged word; 68 of 89 flagged sentences were in no audit row. Reviewer recommendation: keep it as a report tool and re-run the calibration after the next writing wave.
      - `check-kmsg` still writes its reports into `dev/logs/` by default (a later small task).
      - `tools/fetch-sources` is run only by a human or a network-enabled orchestrator.
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-03; the open items are left open.

30. E13 survey gate decisions.
    - Context: the E13 surveys (`dev/e13a-fact-survey.md`, `dev/e13b-fact-survey.md`) proposed 10 cards writable from local evidence and 5 that wait for sources; the human answered the gate questions on 2026-12-04.
    - Options: write the cards as surveyed, or settle the open choices first; the choices are recorded below.
    - Recommendation: none in the inputs.
    - Status: answered 2026-12-04 with these decisions:
      - topic `hardware` is added by ADR 0013, for the 10 cards written from local evidence; the five line-decode hardware cards stay in `kernel-log`;
      - write the 10 cards now; NVIDIA Xid, GPU ECC, DCGM, IOMMU groups and BMC wait for a second survey;
      - fetch rows P1 to P13 of `dev/fetch/e13.txt` are approved and landed in `dev/cache/e13-sources/P/` (P7 is the GitHub landing page of ipmitool only; P10 to P13 were added from links inside fetched pages); every other fetch item stays NOT APPROVED;
      - the man-check cache extension (D4) stays open and is not part of this fetch;
      - the five kernel-log cards that overlap measure 692 to 698 tokens by the validator measure (the index figure of 636 to 646 counts the body only), so none has room for a back link;
      - the LED card, the two InfiniBand cards, the NVMe card, the back-link batch and the topic of the five held cards are decided at the next gate;
      - the review policy is unchanged: D1 to D4 of entry 29 stay open.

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
    - Recommendation: none in the inputs.
    - Status: recorded 2026-12-04; D2 stays open; the harness (C3), the tools/task import and the naive fence toggles are later options.

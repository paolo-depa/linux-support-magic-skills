# Decisions archive

The entries below were moved from dev/decisions.md; they keep their numbers.

1. Level C of the log inspection eval needs a named local small model.
   - Context: level C was not run; no model named, no runner, no grader.
   - Options: name a local model (name, size, runtime, context length) or skip level C.
   - Recommendation: name one, or skip level C.
   - Status: answered 2026-12-02: model named by the human: Qwen3.8-27B-FP8 (as given, not checked here), runtime vLLM, context length 262144. Level C is not scheduled; no runner or grader exists yet (see dev/log-eval-report.md section 3). Open: whether answers are made with the skill or with dealt cards, and which grader. (note 2026-12-22: the Level C runs used `l3llm/default`, the local model endpoint; see dev/logs/LC-2.md.)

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


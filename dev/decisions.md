# Decisions for the human

One list of the open decisions. Each entry gives context, options, a recommendation and a status. Entries marked answered were settled by a human on the date shown and may be overruled. Content comes from `dev/pilot-report.md`, `dev/log-eval-report.md`, `dev/taskcommit.md`, `dev/e3-fact-survey.md` and the `INDEX.md` rows.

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

3. The E3 fetch list ranked in `dev/e3-fact-survey.md`.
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
      - CI hard-codes four tests: open; update the workflow to run every `tools/test_*.py`.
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

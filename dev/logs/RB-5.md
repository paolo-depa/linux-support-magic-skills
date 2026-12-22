# RB-5: entry 24 partially closed (8 items, 3 kept with human decisions 2026-12-22)

Applies the RB-4 triage (`dev/logs/RB-4.md`) to entry 24 of `dev/decisions.md`, with the human's answers of 2026-12-22 to the three questions: (c) schedule a small epic; (g) approve a list-proposal lane (its list goes to the human, then a `tools/check-man` run); (k) fix in the next tooling plan. The three kept items therefore record the human's decision, not RB-4's recommendation. Closed now: (a), (b), (d), (e), (f), (h), (i), (j). No network, no git write command, no other file edited.

## Changes

All in `dev/decisions.md`, entry 24 block and its "Open now" bullet only.

### 1. Status line

Before:

```
    - Status: open.
```

After:

```
    - Status: partly answered 2026-12-22 (RB-4): (a), (b), (d), (e), (f), (h), (i) and (j) closed; (c), (g) and (k) stay open with the human's decisions (a small epic; a list-proposal lane then an approved list; a `tools/` fix in the next tooling plan); see dev/logs/RB-4.md and dev/logs/RB-5.md.
```

### 2. Options-and-status list

Before (intro and the eleven lettered lines):

```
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
```

After (RB-4 closing wording, with the three kept lines carrying the human's decisions):

```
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
```

Close-line evidence used (from RB-4, re-checked there, not re-read here): (a) reworded by WF-L `db99c56`; (b) ADR 0011; (d) lint count 0; (e) two-step review in `dev/backlog/PROTOCOL.md` line 56 plus the stale `dev/skill-map.md` lines 10, 171, 193; (f) ADR 0010 and 90 `live` cards; (h) N16 to N19 epic, 18 `lab` rows, 11 of the 13 lab-sheet cards untagged; (i) `HEAD` equals `origin/main`; (j) closed as a lesson, WF-1 (`7ad23ef`), one recurrence (N1-handoff-1, 2026-12-04).

### 3. Recommendation line (the kept items contradict RB-4's recommendation)

Before:

```
    - Recommendation: take the items up one at a time, no action now.
```

After:

```
    - Recommendation: the human decided 2026-12-22: (c) schedule a small epic; (g) approve a list-proposal lane, then approve its list; (k) fix in the next tooling plan.
```

RB-4's template Recommendation ("park the postponed cards; no new man-check list now; fix (k) in the next tooling plan") no longer matches; the label is kept so the entry anatomy stays the same.

### 4. "Open now" bullet

Before:

```
- entry 24: Open items after E11.
```

After:

```
- entry 24 (c), (g), (k): the small epic for the postponed cards D18, D21 and SSSD; the man-check list proposal for the E11 tools, then the human's approval; the taskcommit merge-audit heading fix in the next tooling plan; the rest closed (RB-5).
```

### 5. Not changed, and one discrepancy

- The "entries holding open items inside:" line still reads `8, 26, 28, 29, 31, 32, 36, 37, 38, 39`. The task text said entry 24 already appears there; it does not (checked with grep). Left byte-identical, as instruction 2 requires: adding `24` would be an edit outside the entry 24 block and the bullet. For a later lane: since entry 24 keeps (c), (g) and (k) open, the list arguably should carry `24`.
- Nothing else in `dev/decisions.md` was touched; the earlier tidying of this run (bullets 6, 7, 38 (b), 38 (c), entry 8 wording) is intact.
- Side findings carried from RB-4 and not acted on: the `dev/skill-map.md` lines 10, 171, 193 (docs lane), the "Open now" bullets for entries 6 and 7 (both answered), the `tools/taskcommit` fix (a `tools/` lane), the lab-sheet remainder and D18/D21/SSSD (a future small epic), the man-check list (the concurrent lane's proposal).

## Checks

- `git diff --stat`: `dev/decisions.md` plus the other lanes' known paths; this lane adds only `dev/logs/RB-5.md` (untracked).
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` and no scratch file created; only `dev/decisions.md` edited and this log written.

STATUS: DONE
cost: in=62000 out=6500 (estimate)
- Push done 2026-12-22 at the human's request: 454689f..566658a main -> main.

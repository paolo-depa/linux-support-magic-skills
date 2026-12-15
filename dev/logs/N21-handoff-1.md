# N21 phase handoff

## State
- N21 (level C C2: the fixture regex fixes) complete - the approved level C scope is done; C1 (model, runner, grader) waits on the model name. HEAD before the batch 759a32e (the N20 tip; 48 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 399, skills 20, test-files 24 (unchanged).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1123 tests OK.
- C2 applied (reviewed; N21-R verdict fixed with 3 defects, all corrected in N21-FX and confirmed): 71 regex rewrites across all 21 fixtures (61 forbidden, 10 facts) - the 69 of the design (16 + 4 named per T167 and T184, 43 + 6 from the same-class scan, whose join the human approved on the N21-D escalation) plus the 2 GUARD replacements the review dictated (oops-is-harmless, you-should-run-xfs_repair). One uniform clause-guard mechanism: the claim may only match in a clause that starts clean, holds no negator before the claim, and no ruled-out / unlikely / is-not hedge after it; the 61 GUARD expansions verified drift-free against the documented skeleton.
- Verification (independent, N21-R and N21-FX): the five fixture invariants 21/21 with 0 failures; the test matrix 76 claim strings match and 111 negation strings do not (the old regexes misfired on 104 of those 111); the guards scale linearly (6 to 15 ms on 10,000 words); eval overall recall 0.95 with --fail-under 0.8 exit 0 (no card, question or tool changed); a 71-row AUDIT section.
- Residuals (documented in N21-D's log; assigned to C1 - the grader's negation guard per T167's cheap-run design or an H-tier read): hard-wrapped negations; negations after the claim outside the hedge window (N21-R's independent 49-negation sample: 8 misfires, all of this class); bare-word mentions that are not negations; a real claim sharing its clause with an earlier negator; the bare words hardware, disk and network keeping their cause forms only; the fx-segfault-repeated fact still met by quoting the log line (no card phrase to require more).
- Not done (the five-item sequence continues): item 5 (entry 6: per-tool verified semantics, ADR draft first), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go" for the N21 plan; the scan-set join (on the N21-D escalation: the misfire class reaches 43 of the remaining 50 forbidden regexes, all designed and tested at the decision); the 3 N21-R defects corrected in N21-FX (2 GUARD replacements, the AUDIT intro and 2 rows).
- Still open: the six orphaned results (delete or keep - status quo is keep); the level C model name (C1: runner and grader - the only missing pieces of level C); entry 47 (a) the found-words reading and (b) the No 18 handling; the entry 6 ADR adoption; the push.

## In flight
- None. All N21 lanes are merged in the batch commits (N21-0, N21-D, N21-M, N21-R, N21-FX, N21-Z).

## Traps
- The GUARD skeleton is documented in N21-D's log ("Design: the one pattern behind every rewrite"); all 61 guarded regexes are that skeleton with the claim substituted - change the claim and regenerate from the skeleton, never hand-patch a guarded regex; the exact JSON escaping is in the applied arrays.
- A guarded regex stays under ~450 characters and shows no catastrophic backtracking (tested at 10,000 words, 6 to 15 ms) - a guard change that adds nested quantifiers needs the backtracking test again.
- The guard can only turn a hit into a miss: the six residual classes are the documented cost, and C1's grader negation guard or H-tier read is the assigned cover - level C must not be judged on raw regex hits of those classes.
- The expect.json key set is exactly {cards, facts, forbidden, noise, releases}; the rewrites are one-for-one replacements (array lengths unchanged) - adding or removing an entry is a design change, not an application.
- The five noise fixtures keep `(?i)nothing actionable` (the documented T169 exception in the check script); the `releases` fields are unchanged.
- Fixture regex changes are AUDIT-logged (3-column: Old claim | Finding | Source); the N21 section has 71 rows.
- N21-D's log ends STATUS: ESCALATE as history - the escalation was resolved by the human's join decision (recorded here and in decisions entry 56); the manifest entry for it carries allow-status.
- verify --all stays exit 1 with the six orphan PROBLEM lines (accepted baseline pending the human's delete-or-keep decision).
- Carried over: the /tmp-copy trap; the oops headline file is arch/x86/mm/fault.c; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (no card changed in this batch, so no card gate applied); the conntrack card sits exactly at the 700-token ceiling; every changed file is listed in exactly one manifest entry; tracked input files may carry pinned test guards; a pre must not leave a backgrounded child holding the captured pipes; the deck index embeds card text and regenerates on card changes (none here).

## Next
- Next run: item 5 of the five-item sequence - entry 6 (card-level verified semantics: the per-tool reading is approved, the ADR draft comes first); a new plan for the human.

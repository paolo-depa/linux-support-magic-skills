# N22 phase handoff

## State
- N22 (entry 6: card-level verified read per subject tool, the ADR draft) complete - ADR 0015 is drafted, reviewed and committed as a PROPOSAL; it waits on the human's adoption. HEAD before the batch ecfd780 (the N21 tip; 54 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 399, skills 20, test-files 24 (unchanged).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1123 OK (NOTE: flaky in N22-0 - intermittent failures on the first 3 runs then 3 consecutive OK; recorded as an open item).
- ADR 0015 drafted and reviewed (dev/adr/0015-verified-per-subject-tool.md, status: proposed, amends 0004): the per-tool reading of the card-level `verified` field (entry 6). Design: option (b), an explicit OPTIONAL `tool:` front-matter key (one name, must be in `tools`). Rule: with `tool: T`, `verified` must equal the lowest tag over the rows not led by a different binary, or `unverified` if no row runs T; without `tool` the current rule (lowest tag over all rows) stands. Impact: at adoption 0 cards change value and 0 become invalid (no card declares `tool` yet); if each card declared its first-listed tool, 14 would change (2 fall, 12 rise); under some `tool` choice up to 38 could change, the other 168 cannot.
- Review (N22-H, verdict fixed): 4 defects (a false dilution example, a decision 4/5 overlap needing a stated precedence, a missing `n/a:`-rows statement, an overstated gameability mitigation) plus 1 Consequences reader (tools/lab:5478). All corrected in N22-FX and re-verified (impact numbers unchanged 0/38-168/14; front matter proposed/amends 0004/no approved).
- Open for the human at adoption: optional vs required field, the key name, the value for a declared subject with no row (unverified), scalar or list, and who picks the first batch.
- Not done (the five-item sequence continues): N23 (implement ADR 0015, after adoption), the consolidated report, the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go" for the N22 plan; the human's approval of the `allow-protected` override for dev/adr/ (the ADR is a protected path in taskcommit; the plan's "no protected path" note was wrong - corrected and approved by the human before the close re-ran).
- Awaiting the human: adoption of ADR 0015 (the open item "entry 6 ADR adoption") - the gate before N23.
- Still open: the six orphaned results (delete or keep - status quo is keep); the level C model name (C1: runner and grader); entry 47 (a) the found-words reading and (b) the No 18 handling; the flaky unit suite (diagnose or record); the push.

## In flight
- None. All N22 lanes are merged in the batch commits (N22-0, N22-A, N22-H, N22-FX, N22-Z).

## Traps
- The ADR is a PROPOSAL (status: proposed). The human adopts it; N23 flips status to accepted and adds the approved date ONLY after adoption.
- dev/adr/ is a PROTECTED path in tools/taskcommit (is_protected, line 676). Committing an ADR needs an `allow-protected: <exact path>` line on the owning manifest entry (the check is an exact full-path match). The N22-A entry carries it, human-approved.
- The `tool:` field is OPTIONAL. A card that omits it keeps today's lowest-over-all rule - an honest hole the ADR states. Adoption corrects nothing by itself.
- The `verified` recompute lives in two places (tools/check-man line 854 and tools/lab lines 7128-7135) and is read in one (tools/lab line 5478). N23 must factor the recompute into a shared helper in tools/_lib.py so the validator and the tools cannot diverge.
- The only control against gameability is the review gate on every `tool` value; the reviewer's criterion is that the declared tool is the card's subject (not the best-tagged rows). A wrapper channel (timeout/nice/bash -c) can hide a subject row - recorded in the ADR's Risks.
- `n/a:` rows are not command rows and do not enter the verified computation (matches validate.check_commands and tools/lab card_rows).
- verify --all stays exit 1 with the six orphan PROBLEM lines (accepted baseline pending the human's delete-or-keep decision).
- Carried over: the /tmp-copy trap; the oops headline file is arch/x86/mm/fault.c; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (no card changed in this batch); the conntrack card sits exactly at the 700-token ceiling; every changed file is listed in exactly one manifest entry; a pre must not leave a backgrounded child holding the captured pipes; the deck index embeds card text and regenerates on card changes (none here).
- The unit suite was flaky in N22-0 (non-deterministic pass/fail). The close's taskcommit check chain does not include the unit suite, so it does not block the close, but it weakens the "1123 OK" sanity gate the lanes use; recorded as an open item.

## Next
- Next run: the human adopts ADR 0015 (or requests changes). After adoption, N23 implements it (validate.py, card-spec.md, the _lib.py shared recompute, check-man/lab, tests) as a new plan for the human. After N23, the consolidated report across all five items.

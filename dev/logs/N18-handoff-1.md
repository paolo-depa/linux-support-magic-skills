# N18 phase handoff

## State
- Epic N18 (core-fixture lab epic, batch 3: final checks and the real --apply run) complete; HEAD before the batch 9f833a7 (the N17 tip; 25 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1117 tests OK (1114 plus the 3 N18-M1 regression tests).
- Apply run (N18-AP, ~31 min): 96 row-runs on the four targets (debian13, alma9/rhel9 stand-in, sles15sp7, sles16); 95 pass, 1 fail - the expected stretch row 3 deb13 (grep exit 2, the known debian header-path disagreement; class scenario bug); 95 result files (dev/lab/results/); 0 tags written (the size guard: the post-rewrite card exceeds 700 tokens on all six cards, 713 to 776); the six cards are byte-for-byte unchanged.
- Anchored checks: 27 positive checks over 25 rows (pie row 2 and faulting-instruction row 1 carry two each), all passing on live output. The four designed-pattern firsts held: the stretch pre fd-fix cleared the 60-second trap on all four targets (first live output ever for that row); the twin row held Type EXEC on all four; pie 5a (0x1135) passed on deb13, alma9 and sles16 and 5b (0x6e6) on sles15sp7 - all four printed set_field, so the N17-E inferred FADDR values are proven.
- Run-id fix: the row index is now a run-id input (tools/lab make_run_id); four same-second same-fingerprint pairs in the run got different ids - the fix works in production.
- verify --all: 567 results, 0 problems.
- Tag readiness (N18-V): every card row is tag-eligible for all three families except the stretch card's grep row (rhel and sles covered, debian not - it stays unverified until N19's family split). lab_record will hold 45 ids (the newest result per row per family, not 95). Per-card pre-tag targets for N19 (hard minimum plus 15-token margin): elf-headers 633, pie 604, syscall 652, faulting 641, x86-fault 669, siginfo 669; N19's hedge rewrites add tokens (the rhel9 PIE label replacement and the grep-row split are net positive), so trim to at or under these targets.
- Hedge sentences that must be rewritten in N19 (they state the opposite of the runs): the "kernel-written core: not checked" sentences in the siginfo summary, the pie card L44, the stretch card L27 and the elf-headers card L27.
- Not done: N19 (the review-gated card batch: the four hedge rewrites, the grep-row family split with the debian multiarch path question, the six-card trim to fit lab_record, the tag write via tools/lab apply from the existing 95 results, the AUDIT entries), level A, level C (C2 approved; C1 needs the model name), entry 6 (ADR draft), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go" for the N18 plan, including deb13 keeping the 8 December image base.
- Still open: the level C model name (C1); entry 47 (a) the found-words reading and (b) the No 18 handling; the entry 6 ADR adoption; the push.

## In flight
- None. All N18 lanes are merged in the batch commits (N18-0, N18-M1, N18-S, N18-H, N18-C, N18-R, N18-FX, N18-R2, N18-AP, N18-V, N18-Z).

## Traps
- The size guard counts the card AFTER the tag rewrite (rewrite_card plus lib.tokens, CARD_TOKEN_MAX 700): tags are skipped, not refused - the run completes, checks pass, and the cards stay clean. A card under 700 today can still be skipped if the tag delta (lab_record items, ~6 tokens each, one per family per all-row) pushes it over.
- lib.tokens is ceil(chars/3.5). lab_record holds only the newest result per row per family (45 ids for the six cards, not 95).
- A row's fingerprint is its family cell plus normalized command: splitting a row by family, or editing a tagged row's command, breaks the existing coverage - the split rows need new scenario rows and a fresh run.
- Result files are written only for outcome pass or card disagreement: a scenario-bug or environment FAIL row writes no file (95 files, not 96).
- tools/lab verify is refused bare: it needs RUN-ID(s), --all, or --bases.
- A pre must not leave a backgrounded child holding the captured pipes (the stretch fix: 2>/dev/null </dev/null on the fifo writer).
- Carried over: the /tmp-copy trap (a /tmp copy of a tool that imports _lib needs the bin/ plus symlink pattern); the oops headline file is arch/x86/mm/fault.c; the martian and TCP sources rows are documentation-only; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (a review commit precedes a card change; the verdict log needs per-card lines); the conntrack card sits exactly at the 700-token ceiling; report deltas compare per-tag results, not check totals; every changed file is listed in exactly one manifest entry; tracked input files may carry pinned test guards.

## Next
- Next run: N19 - the review-gated card batch: the four hedge rewrites, the grep-row family split (new scenario row plus a fresh run for the debian path), the six-card trim to fit lab_record, the tag write via tools/lab apply from the existing results, the AUDIT entries, the close.

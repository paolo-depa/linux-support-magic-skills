# N2 phase handoff

## State
- Epic N2, gate before batch B3; HEAD `abec710`; 39 commits ahead of origin/main; nothing pushed. B3 adds N2-Z and N2-F.
- Counts: 210 cards, 13 topics, 377 questions, 19 skills, 22 test files; validate 0 errors and 185 warnings; recall per topic equals the baseline (kernel-log 0.94, performance 0.98, live-system 0.97, others 1.00).
- Done: the human approved plan N2 (shell answer: helpers only); N2-V preflight passed; N2-S added the lane block E4-KDET to `dev/e4a-fact-survey.md` (40 lines: rules, one split row, rows KD-1 to KD-16 and CF-4); N2-ED reworded four lines (`dev/backlog/review-core.md` line 7, `dev/skeleton.md` line 42, `dev/lane-brief.md` lines 39 and 151) to point at the network rule in `dev/worker-brief.md` section 1; N2-W1 wrote `kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost` (554 tokens first, no Commands section so verified none; cut whole rows KD-1, KD-4, KD-5, KD-14, KD-16 and parts of KD-3, KD-7 to KD-11 and KD-13; all seven cost rows kept); N2-X ran 27 claims: 24 AGREE, 0 DISAGREE, 3 SKIPPED; N2-P gave fixed with 4 fixes (the lockdep-off line gained the full-table cause, the 50 percent wording, the host kernel named 7.3.6-2-default, a pitfall that the figures are for the 7.3.6-2 tree); N2-L added 29 Related links among the 14 E4 cards and trimmed filler in `debuild-dh-strip-dbgsym-packages-and-deb-build-options` (713 to 699 tokens, three filler cuts); N2-RL gave 12 approved and 2 fixed (two link labels narrowed); N2-Q appended 2 questions (377 lines); N2-G regenerated `deck/index.jsonl` (210 records; no file under `skills/` changed).
- Batch N2-A: 10 commits (`f116945` to `abec710`).

## Decisions
- Answered by the human on 2026-12-04 and carried out: 1 one shorter card; 2 three pages; 3 the 14 relabel rows stay in history; 5 links; 6 two relabelled cards stay live. Recorded in entry 37.
- Answered by the human on 2026-12-05: (d) the two relabelled cards stay live (confirms decision 6); (f) D4 and the planned skill debug-artifact-building go to run N3, the rest stays open, with the correction that E10 to E13 were run and only a few postponed cards (D18, D21, SSSD content and some NFS and cluster cards) wait; (g) the human pushes the commits after the N2-R commit and the orchestrator never pushes.
- Still open for the human: lab runs, the survey of the postponed cards and the other three planned skills (kernel-oops-triage, user-core-analysis, log-triage).

## In flight
- None. Batch B3 adds N2-Z and N2-F.

## Traps
- The card has no Commands table and left out KD-1 (PROVE_LOCKING default and select list), KD-5, KD-16 and the report header strings, so a second small card or a Commands table is the human's call.
- The family settings of stock kernels (KD-15) stay not checked.
- The host kernel moved from 7.3.5-1 to 7.3.6-2-default during the survey; the card figures are for the 7.3.6-2 tree.
- Four cards crossed 600 tokens through the links (warnings 181 to 185); nine of the 13 E4 cards measured 610 to 688 tokens before the links (the N1 handoff said four).
- One provider ECONNREFUSED stopped a helper before it wrote anything and a fresh retry worked; two prompt acceptance lines were rebuilt because they could not pass while other lanes' uncommitted files were in the tree; one helper wrote scratch files to /tmp itself and deleted them.

## Next
Next run: N3-0 - tier H - the human has pushed the commits and approved the exact D4 tool list; N3 holds the second detectors card, D4 and the skill debug-artifact-building.

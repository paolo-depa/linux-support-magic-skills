# N12 phase handoff

## State
- Epic N12 (the level-B judgement re-run, the capstone of the B1 to B5 fix set) complete; HEAD before the batch 49d8cb6 (N11-Z); the batch commits follow in git log; nothing pushed (the branch is 16 commits ahead of origin/main after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no code or card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1100 tests OK (unchanged; no code in this batch).
- Done: N12-B - the level-B re-judgement on the N11 report, written to the new document dev/log-eval-levelb-rejudgement.md: headline figure 16 of 19 (84%) with found-words counted as a pass, strict 13 of 19 (68%); the spec target is met for every message the tool can judge (16 of 16); B3 resolved Nos 3, 12, 13 and 17; No 18 is unchecked; Nos 4 and 19 remain (B6 and B7 territory); DRIFT is now 11; the per-tag grid and class totals were independently re-derived by the orchestrator (0 mismatches).
- Not done: B6, B7, B8; the found-words reading choice and the No 18 handling (decisions entry 47 (a) and (b)); the COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note; the level C eval; the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N12 plan (the level-B judgement re-run), candidate (a) to the human.
- Still open: entry 47 (a) the found-words reading (headline 84% versus strict 68%) and (b) the No 18 handling (hand-checked fact versus a tool rule); B6, B7, B8; entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); the level C eval (named model, runner, grader); the push.

## In flight
- None. All N12 lanes are merged in the batch commits (N12-0, N12-B, N12-Z).

## Traps
- The re-judgement document dev/log-eval-levelb-rejudgement.md is a snapshot of the N11 report: if the tool or the cards change, re-derive it, do not edit it. The original section 2 of dev/log-eval-report.md stays frozen as the pre-B3 record.
- The counting rule (found-words counts as a pass for the headline figure) is a policy choice stated in the document; the strict figure is printed beside it. If the human picks the strict reading, Nos 3, 12 and 13 become "needs a reading".
- Message matching in the N11 report: No 2's quote "Failing path %s." is a substring of No 1's "%s: Failing path %s."; match by card id plus exact text, not substring alone. No 18 has a sibling record with a <COMM>[<PID>] prefix (same result).
- Carried over (N10, N11): the check-kmsg cache path and the ROOT-relative defaults (a /tmp copy needs --fixtures and --cards-dir plus a dev/cache symlink); the span_is_message redundant guard; taskcommit's check chain and the manifest in /tmp/opencode/N12/manifest.txt (no allow-protected needed: no tools/ paths).

## Next
- Next run: N13-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) B6 (37 of 130 messages without a verdict; H confirmation, the D3 fetch for the TCP and martian lines; the sources.txt header); (b) B8 (the crash tool warning label, L); (c) the COMMAND_STARTS noise fix for stress-ng and valgrind (tiny M); (d) decisions entry 47 (a) and (b): the found-words reading and the No 18 handling (human decisions, no lanes needed); (e) the core-fixture lab epic (entry 7; needs its own epic plan with images/packages named per ADR 0014); (f) the level C eval (human steps: named model, runner, grader); (g) the push (16 commits local).

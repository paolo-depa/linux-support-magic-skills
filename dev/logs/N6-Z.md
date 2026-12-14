# N6-Z: N6 batch close (handoff, decisions ledger, commit batch)

Files changed: dev/logs/N6-handoff-1.md, dev/decisions.md, this log (dev/logs/N6-Z.md).

## Batch

Whole-deck retag (candidate a of the N5 handoff), plan approved by the human 2026-12-14 with
two named approvals: N6-D (tools/ edit) and N6-R (the man-check run, cache-only).

Lanes and verdicts:
- N6-0 (L): preflight; state per the N5 handoff; the handoff's push claim was wrong (origin unchanged).
- N6-D (M): check-man demote fix (names_path_or_script); 28 tests OK; orchestrator-verified
  (the predicate selects exactly the 40 N5-F path/-ex rows; 7 lab rows stay lab).
- N6-R (L): whole-deck dry run, cache-only, ~1 s, no pull or install; results identical to N5-F
  on all 721 rows; 40 demoted; report dev/logs/man-check-n6-2026-12-14.{json,md}.
- N6-W1-ba/sb/sl/kl/pk/pc/vm (M): per-topic --apply; 58 tag-cell flips + 8 forced verified: lines;
  orchestrator-verified diff vs HEAD (nothing else changed); lanecheck 11/11 on every lane.
- N6-RV (H): fresh review; approved ba, sb, sl, pk, pc, vm; rejected x86-page-fault-error-code-decode
  (row 1 names a literal <KERNEL_SRC>/... path the N6-D guard misses) with a fix instruction.
- N6-FX (M): applied the fix (revert the card to HEAD); folded into the N6-W1-kl commit, as in N5.
- N6-RV re-review: fixed confirmed; 58 of 59 flips and 8 of 9 verified-line flips stand.
- N6-VC (plain commit, human-approved 2026-12-14, ac4852f): deck/cards/vmcore/vmcoreinfo-note-contents.md
  (2 lines). tools/taskcommit refuses this file: its debug-artifact guard (DEBUG_GLOBS, vmcore*)
  matches the last path component with no allow override (dev/taskcommit.md line 81). The human
  approved one plain orchestrator commit for this single .md file (local, no push); decisions
  entry 41 (a) records the answer and the guard refinement as a follow-up. No other taskcommit
  refusal was bypassed.

Closing procedure: tools/taskcommit dry run (clean after allow-protected for the two tools/
files and removing the vmcoreinfo card from the manifest), then --apply: one commit per task,
the generated entry (deck/index.jsonl + changed skill references) last. No push.

STATUS: DONE
cost: in=12000 out=4000 (estimate)

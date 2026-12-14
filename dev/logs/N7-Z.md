# N7-Z: N7 batch close (handoff, decisions ledger, man-check doc line, commit batch)

Files changed: dev/logs/N7-handoff-1.md, dev/decisions.md, dev/man-check.md, this log (dev/logs/N7-Z.md).

## Batch

Tooling follow-ups from decisions entry 41, approved by the human 2026-12-14 with the two
named tools/ edits (N7-A, N7-B); no network. No card changes in the batch, so no generated entry.

Lanes and verdicts:
- N7-0 (L): preflight; state per the N6 handoff (HEAD 9d78645, 26 ahead, clean, validate 0/2,
  212/13/379/20/24).
- N7-A (M): taskcommit guard refinement - the debug-name refusal now applies only when the last
  component does not end in .md; deck/cards/vmcore/vmcoreinfo-note-contents.md passes, while
  vmcore, vmlinux, core, core.x, *.debug and the folder deck/cards/vmcore/ stay refused; one new
  test; dev/taskcommit.md doc line updated. Note: the acceptance named x.core, but core.* is a
  prefix glob, so the test uses core.x (logged in N7-A).
- N7-B (M): check-man demote extension - names_path_or_script also demotes a token starting with
  < and holding /; 2 new tests; whole-deck dry run (cache-only, --offline): proposed man
  111 -> 110, sole delta x86-page-fault-error-code-decode row 1 (man -> unverified), all 721
  results unchanged; report dev/logs/man-check-n7-2026-12-14.{json,md}.
- N7-R (H): fresh review; both changes approved, no fix list; minor notes logged (the demote
  also catches <PID>/-style tokens, only erring towards unverified; the guard checks the last
  path component only); one doc line for dev/man-check.md item 6 specified with exact wording
  and delegated to the orchestrator.
- Orchestrator: applied the doc line to dev/man-check.md (item 6 sub-line) with N7-R's exact
  wording, per the delegation in dev/logs/N7-R.md.

Full test suite: 1068 tests OK (1065 + 1 N7-A + 2 N7-B).

Closing procedure: tools/taskcommit dry run (clean), then --apply: one commit per task
(N7-0, N7-A, N7-B, N7-R, N7-Z). No push.

STATUS: DONE
cost: in=12000 out=4000 (estimate)

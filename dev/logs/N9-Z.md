# N9-Z: N9 batch close (handoff, decisions ledger, commit batch)

Files changed: dev/logs/N9-handoff-1.md, dev/decisions.md, this log (dev/logs/N9-Z.md).

## Batch

The check-kmsg extractor gate (decisions entry 8: B1 and B2 of the T167 log-eval fix
list), approved by the human 2026-12-14 with the tools/ edit named (N9-K); no network
(the report re-run is --offline); no card changes, so no generated entry.

Lanes and verdicts:
- N9-0 (L): preflight; state per the N8 handoff (HEAD 7dfa583, origin in sync after the
  push, clean, validate 0/2, counts unchanged).
- N9-K (M): B1 (<NAME> and 0x<NAME> substituted to a variable token before the is_message
  checks; arrow and pipe command forms still rejected) and B2 (a 3+ word span with a
  sources.txt family match accepted only in kernel-log and system-log cards; the keyword
  gate untouched for other topics); 6 new tests (8 to 14); offline re-report: 49 to 130
  messages, 0 missing, 0 changed, 81 added; coverage figures recomputed (kernel-log
  112/19/90 to 148/22/95; system-log 3/0/2 to 26/2/4). The orchestrator re-derived the
  delta independently (the cache-symlink trap is in the handoff).
- N9-R (H): fresh review; approved the code, the delta and the figures; one test gap F1
  (the pipe case was masked by the keyword gate, so the pipe-reject mutation survived).
- N9-FX (M): applied F1 (the pipe case "I/O error on <DEV> | tee out.txt",
  mutation-verified); folded into the N9-K commit, as in N6.
- N9-R re-review: approved with F1 fixed; deferred side effects logged (COMMAND_STARTS
  names for stress-ng and valgrind; hyphen-leading markers).

Full test suite: 1074 tests OK.

Closing procedure: tools/taskcommit dry run (clean), then --apply: one commit per task
(N9-0, N9-K, N9-R, N9-Z). No push.

STATUS: DONE
cost: in=12000 out=4000 (estimate)

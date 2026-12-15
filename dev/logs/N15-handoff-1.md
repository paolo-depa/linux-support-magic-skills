# N15 phase handoff

## State
- Epic N15 (D3 fetch: v5.1/v5.2 and the TCP and martian sources; B6 remainder and B7 closed; final level-B snapshot; two card corrections) complete; HEAD before the batch b0d44c0 (in sync with origin after the push); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; two cards corrected in text, no cards added or removed).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1114 tests OK (1111 from N14, plus 3 from N15-M).
- Done: N15-F/N15-F2 - the D3 fetch (include/net/tcp.h and net/ipv4/fib_frontend.c at all 7 tags; arch/x86/mm/fault.c at v5.1 and v5.2; N15-F BLOCKED because the prompt's path arch/x86/kernel/fault.c does not exist at those tags, N15-F2 corrected it with the mm path). N15-M (M) - the three unconfirmed sources rows verified: all three confirmed, two with path corrections (the martian row is net/ipv4/route.c, ip_handle_martian_source, not fib_frontend.c which holds only a comment at v6.1 and later; the two TCP rows are net/ipv4/tcp.c, tcp_check_oom, pr_fmt "TCP: ", not include/net/tcp.h which holds only declarations); the B7 boundary CONFIRMED (v5.1 line 647 old wording, v5.2 line 635 new wording; the oops card unchanged); 3 new tests (48 to 51 kmsg tests); the n15 re-report (dev/logs/kmsg-check-n15-2026-12-15.{json,md}) has 0 record-level changes against n14 (139 messages, 967 checks; found 389, found-words 164, changed 62, absent 82, not-checkable 250, unchecked 20; not-checkable = 196 no mapping + 41 too generic + 13 no cached source for v4.18; fixtures 80/362) - the three rows are documentation-only (no quoted span or fixture line matches them). N15-B (H) - the final level-B snapshot (dev/log-eval-levelb-rejudgement-3.md): the 19-row table identical to the N14 page (headline 16 of 19 84%, strict 13 of 19 68%, 16 of 16 judgable, no-verdict Nos 4, 18, 19); B7 recorded as verified at the source. N15-R (H) - approved, no fix list (independent re-derivations, the 3 new tests mutation-tested). N15-FX (M) - the two cards whose cache-coverage claims the fetch made stale corrected (martian-source-and-reverse-path-drops: the fib_frontend.c attribution plus the "not in the cached tree" hedges; nf-conntrack-table-full-and-tcp-memory-lines: the "not in the cached tree" and "no cached file" claims), every new claim verified in the cache, a 7-row dev/AUDIT.md section (including the line-21 boundary note, now re-run). N15-R2 (H) - re-review approved, two notes (AUDIT row 6's section label is off by one section; the conntrack card sits exactly at the 700-token ceiling).
- Not done: the lab epic (approved; four batches from N16), level A (D2 and D5 answered), level C (C2 approved; C1 needs the model name), entry 6 (per-tool reading approved; ADR draft next), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go with your recommendations" - the five-item sequence: (1) the D3 fetch (this batch); (2) the lab epic, minimum set (gdb for sles, elfutils for the three families, stretch row in, no image rows); (3) level A (D2: two classes; D5: approve A1 and A4); (4) level C (C2 now; C1 when the model is named); (5) entry 6 (per-tool reading; draft the ADR first).
- Still open: the level C model name (C1); entry 47 (a) the found-words reading and (b) the No 18 handling; the push.

## In flight
- None. All N15 lanes are merged in the batch commits (N15-0, N15-F, N15-F2, N15-M, N15-B, N15-R, N15-R2, N15-FX, N15-Z, and the generated entry last).

## Traps
- Carried over: a /tmp copy of any tool that imports _lib needs the bin/ plus symlink pattern (copy the script and _lib.py into <root>/bin/ and symlink the needed repo trees such as deck and dev/cache into <root>); otherwise ROOT resolves to an empty tree.
- The oops headline file is arch/x86/mm/fault.c, not arch/x86/kernel/fault.c (the N15-F prompt slip; sources.txt rows 16-17 carry the mm path).
- The martian row maps to net/ipv4/route.c (ip_handle_martian_source) and the two TCP rows to net/ipv4/tcp.c (tcp_check_oom; the printed line is "TCP: out of memory -- consider tuning tcp_mem"); fib_frontend.c holds only a comment (v6.1 and later) and include/net/tcp.h only declarations.
- Sources rows can be documentation-only: they carry no report record when no quoted span or fixture line matches them (the martian card quotes a two-word span; the TCP card the short form).
- Level-B snapshots: dev/log-eval-levelb-rejudgement.md (N11), -2.md (N14) and -3.md (N15, final) are frozen; re-derive, never edit.
- The N15-F log ends STATUS: BLOCKED (its 404s) and is committed with allow-status; N15-F2 is the correction.
- taskcommit: tools/ paths are always protected (is_protected hard-coded); the N15-M entry carries allow-protected for its two tools/ files.
- nf-conntrack-table-full-and-tcp-memory-lines sits exactly at the 700-token ceiling; a later edit must not grow it.
- Report deltas: compare per-tag results, not check totals (carried from N10).

## Next
- Next run: N16-0 - tier L - preflight: git state against this note, then the lab-epic batch 1 (six scenario TOMLs over three M lanes, the four approved dev/lab/sources.txt rows, H review, close). The epic runs in four batches: N16 authoring, N17 exploration run, N18 anchored checks plus the real --apply run, N19 the hedge-removal card edits through the review gate.

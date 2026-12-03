# WF-A ADR 0010 artifacts value live, ADR 0011 topics packages and time-dns-tls, decisions 25

Lanes: A.

## Lane A

Task WF-A, lane WF-A, role editor, tier M. Recorded the human decisions of 2026-12-03 at the E11 retrospective. Fact sources used: the task prompt, ADR 0008, ADR 0009, and `dev/decisions.md`.

## Files changed

1. `dev/adr/0010-artifact-value-live.md` (new). Front matter `status: accepted`, `approved: 2026-12-03 (human decision at the E11 retrospective)`, `amends: 0004`. Decisions: new `artifacts` value `live` for output of commands run on a live host; distinct from `kernel-log` and `log`; existing values stay valid; file changes in `tools/_lib.py`, `dev/card-spec.md`, `tools/test_validate.py` as separate tasks; relabelling about 40 to 50 cards postponed to a separate task after a topic re-check; new cards use `live` from the next epic. Considered options and consequences as instructed. Check: `grep -n "status: accepted|approved: 2026-12-03|amends: 0004"` matched lines 2 to 4.
2. `dev/adr/0011-topics-packages-and-time-dns-tls.md` (new). Front matter `status: accepted`, same `approved` line, `amends: 0005`. Decisions: topic `packages` (worded "package manager state, RPM database, solver conflicts, locks and livepatch state", folder `deck/cards/packages/`); topic `time-dns-tls` (worded "clock sync, name resolution, TLS and crypto-policy probes", folder `deck/cards/time-dns-tls/`); `live-system` keeps its original wording; nine named cards move with IDs unchanged (five to `packages`, four to `time-dns-tls`); where the change is made by separate tasks; a re-check follows. Considered options and consequences as instructed. Check: same grep matched lines 2 to 4.
3. `dev/decisions.md` (modified). Appended entry 25, `Decisions after E11 (2026-12-03)`, in the existing Context/Options/Recommendation/Status shape, status answered 2026-12-03, with one bullet per decision as listed in the task. It states that it answers items (b) and (c) to (i) of entry 24 as written and that entry 24 is unchanged. Check: `grep -n "^25\. |answering items|Status: answered 2026-12-03"` matched lines 168 and 172.

## Scope

`git status --short` shows my three files (`M dev/decisions.md`, `?? dev/adr/0010-...`, `?? dev/adr/0011-...`). Other listed changes (workflow templates, `tools/mkmanifest`, `tools/test_mkmanifest.py`, the modified briefs and PROTOCOL) belong to other lanes and were not touched.

## Validator

`python3 tools/validate.py`: 153 cards, 13 skills, 0 errors, 176 warnings (pre-existing size warnings). No leftovers created.

Result: both ADRs and entry 25 written, validator clean.

lane-cost: in=11000 out=2300 (estimate)

STATUS: DONE
cost: in=11000 out=2300 (sum of the lane estimates)

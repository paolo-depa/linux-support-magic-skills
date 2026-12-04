---
status: accepted
approved: 2026-12-02 (human decision at the E10 handoff)
amends: 0005
---
# Topics `performance` and `live-system`

The topic list is fixed by ADR 0005 and extended by ADR 0007. A new topic needs a human decision recorded here. Epic E10 plans 29 cards that fit no existing topic well (`dev/e10-fact-survey.md` section 0.1, decision D1). The human decided on 2026-12-02 to add two topics.

## Decisions

1. **Topic `performance`.** Add it to the topics of ADR 0005. It holds live counters and sampling tools, sysstat data files, tracing with bpftrace and BCC, and benchmark tools and method. Folder `deck/cards/performance/`. Card spec wording: "performance counters, sysstat archives, tracing and benchmark output". 21 cards are planned, in tasks T101 to T104.
2. **Topic `live-system`.** Add it next to `performance`. It holds live `/proc` state and stuck-process evidence: D state, strace attach, lsof and fuser. Folder `deck/cards/live-system/`. Card spec wording: "live /proc state and stuck-process evidence". 8 cards are planned, in tasks T105 and T106.
3. **Where the change is made.** The validator topic list in `tools/_lib.py`, `tools/convert`, the topic rows of `dev/card-spec.md` and the tests that list the topics get the two names. A separate task, E10-0b, makes those edits. This record changes none of them.
4. **What does not change.** No skill is added or changed. No card id changes. No front-matter key or enum changes, except the allowed values of `topic`.

## Considered options

- **Put every E10 card in `kernel-log`.** Rejected: about 29 cards would be added to its 34 and dilute per-topic recall. The survey says this.
- **Put the five sysstat cards in `system-log`.** Rejected for now: one topic for all tool-output cards keeps retrieval filters simple.
- **One new topic for all 29 cards.** Rejected: `/proc` and stuck-process state is not a performance measurement.

## Consequences

- Two more topics, and 29 more cards when the E10 tasks finish. No card exists in either folder yet.
- The `artifacts` field has no value for live counters. The new cards use the nearest existing value, `kernel-log`, as E5 did for the hung-task and NFS cards. A new `artifacts` value would need its own ADR and is not decided here.
- The two topics start with no eval questions of their own. The per-topic recall check applies to them only after the E10 questions are added.
- No card id, tag, section or skill changes, so nothing is deprecated.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md. The survey dev/e10-fact-survey.md named above was retired the same day; its evidence is in git history and in dev/logs/E10-S0.md.

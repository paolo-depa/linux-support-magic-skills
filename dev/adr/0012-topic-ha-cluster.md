---
status: accepted
approved: 2026-12-03 (human decision during epic E12)
amends: 0005
---
# Topic `ha-cluster`

The topic list is fixed by ADR 0005 and extended by ADR 0007, 0009 and 0011. A new topic needs a human decision recorded here. The E12B survey (`dev/e12b-fact-survey.md`, decision D3) found that no topic names cluster state, and that `live-system` fits a cluster-status command only loosely. The human decided on 2026-12-03 to add one topic and keep `live-system` as it is.

## Decisions

1. **Topic `ha-cluster`.** Add it to the topics of ADR 0005. Folder `deck/cards/ha-cluster/`. Card spec wording: "high-availability cluster state: corosync membership and quorum, Pacemaker fencing, SBD and DLM evidence".
2. **Seven cards are planned in it:**
   - corosync token loss and node eviction;
   - corosync votequorum two-node and quorum status;
   - Pacemaker quorum loss and split-brain evidence;
   - STONITH fencing loop evidence and delay options;
   - SBD device and watchdog evidence;
   - SBD timeouts, watchdog, msgwait and stonith-timeout relations;
   - DLM lock-stall evidence.
3. **Nothing else moves.** No existing card moves and no card id changes. `live-system` keeps its original meaning and wording. The three NFS cards of the same epic use existing topics.
4. **Where the change is made, by separate tasks:** the topic list in `tools/_lib.py`, the artifact default of the topic in `tools/convert`, the topic row of `dev/card-spec.md`, the tests that list topics (`tools/test_validate.py`) and the topic list in `README.md`. This record changes none of them.

## Considered options

- **Put four cluster cards in `live-system`.** Rejected by the human.
- **Hold those cards until a topic decision.** Rejected by the human.
- **Name the topic `cluster`.** Rejected by the human in favour of `ha-cluster`.
- **Use `ha-cluster` for the five live-command cards only.** Rejected by the human.

## Consequences

- One more topic, and seven more cards when the E12 cluster tasks finish. No card exists in the folder yet.
- No existing card changes, so no per-topic recall of an existing topic changes.
- No card id, tag, section or skill changes, so nothing is deprecated.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md.

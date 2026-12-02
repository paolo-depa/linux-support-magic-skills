# G5-R record G5 decisions

Task: record the human's G5 decision (2026-12-02) in `dev/skill-map.md` and `dev/decisions.md`. No skill, card, tool, ADR, INDEX.md or EXECUTION.md was touched; nothing was committed.

## What changed

- `dev/skill-map.md`: status header now `interim, approved as working map 2026-12-02 (G5)`; new section `0. G5 decisions (2026-12-02)` with the eight points; readiness lines for `kernel-hang-analysis` (T094 first), `kernel-oops-triage` (held on T156), `user-core-analysis` (split approved, names from finding 1 option 2), `debug-artifact-building` (weak fit dropped), `hardware-memory-evidence` (T142 kept), `support-archive-reading` (T097 starts, no layout task), `performance-measurement` (hand empty), `vendor-escalation-package` (weak fit dropped), `log-triage` (17 cards plus routing); section 2 counts and weak-fit table; section 3 hand sizes; findings 1, 2, 5, 6 and 7; section 5 task order and the resolved decision list.
- `dev/decisions.md`: new last item 17 (G5), in the file's bullet style, status answered 2026-12-02.

## Counts, old and new

Coverage was computed from `deck/index.jsonl` (105 records): I built the 23 hands from section 1 of the map, summed the `tokens` field per hand, and counted for each card id how many hands hold it. Then I removed the four weak-fit assignments and re-counted. The scratch script was run once and deleted; it is not part of the deliverable.

| Check | Before G5 | After G5 |
| - | - | - |
| Cards in the index | 105 | 105 |
| Cards assigned to at least one skill | 105 | 105 |
| Cards unassigned | 0 | 0 |
| Cards in exactly 1 skill | 71 | 74 |
| Cards in more than one skill | 34 (29 in 2, 5 in 3) | 31 (27 in 2, 4 in 3) |
| Card slots over all hands | 144 | 140 |

Removed four assignments: `kernel-memory-growth-slab-pagetables-kernelstack` from `performance-measurement`, `kernel-taint-flags-decode` from `vendor-escalation-package`, `debuginfo-package-per-family` from `kernel-oops-triage` and from `debug-artifact-building`.

Hands that changed (cards / tokens, index values):

| Skill | Before | After |
| - | - | - |
| `kernel-oops-triage` | 11 / 6865 | 10 / 6228 |
| `debug-artifact-building` | 7 / 4419 | 6 / 3780 |
| `performance-measurement` | 1 / 622 | 0 / 0 |
| `vendor-escalation-package` | 3 / 1800 | 2 / 1176 |

Other hands kept their card counts. Three totals were stale in the proposal, because cards were edited on 2026-12-02 after the map was written; they are now the index values in both section 1 and section 3: `kernel-crash-analysis` 9905 to 9911, `kernel-hang-analysis` 6314 to 6318, `kernel-oops-triage` 6865 to 6867 before the removal (6228 after).

## Items for the human

- `x86-user-trap-lines-ip-sp-error` kept in both `kernel-oops-triage` and `user-core-analysis`: dropping the weak fit would leave the card in no skill.
- `log-auth-lines-are-data` kept in both `log-triage` and `access-control-forensics`: dropping it would leave the card in no skill.
- The T091 split names are the map's own proposal (finding 1, option 2), not invented here: `user-core-analysis` (20 cards, 12766 tokens) and `binary-reverse-engineering` (13 cards, 8284 tokens).
- T093 `kernel-oops-triage` is held until the separate read-only T156 check reports.
- The 105-card check and `python3 tools/validate.py` (0 errors) were run after the edits.

STATUS: DONE

cost: in=30000 out=5000 (estimate)

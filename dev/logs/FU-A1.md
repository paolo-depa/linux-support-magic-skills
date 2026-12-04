# FU-A1 - note tools/convert removal in six ADRs

Lane FU-A1, editor tier M. Human approved adding these notes on 2026-12-04; the diff is seen before commit.

## Preconditions
- `dev/logs/E10-S0.md` exists.
- Each of the six ADRs names `tools/convert`: 0005 line 42, 0007 line 12, 0009 line 14, 0011 line 22, 0012 line 22, 0013 line 26. None skipped.

## Edits
Appended, after a blank line, a `## Note 2026-12-04` heading and the two-sentence note to each ADR:
- dev/adr/0005-deck-vocabulary.md - check: `git diff` shows 4 added lines, 0 removed.
- dev/adr/0007-log-inspection.md - check: 4 added, 0 removed.
- dev/adr/0009-performance-and-live-system-topics.md - check: 4 added, 0 removed; includes the extra survey-retired sentence.
- dev/adr/0011-topics-packages-and-time-dns-tls.md - check: 4 added, 0 removed.
- dev/adr/0012-topic-ha-cluster.md - check: 4 added, 0 removed.
- dev/adr/0013-topic-hardware.md - check: 4 added, 0 removed.
Front matter and body unchanged in all six; diff is additions only at the file end.

## Repo state
Other modified/untracked paths present but not mine: LICENSE, dev/taskcommit.md (modified), dev/logs/FU-LIC.md, dev/logs/FU-V.md (untracked).

## Validation
`tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings (pre-existing size warnings, unrelated).

Result: six ADR notes appended, nothing else changed.
STATUS: DONE
cost: in=5200 out=1400 (estimate)

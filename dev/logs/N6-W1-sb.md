# N6-W1-sb: retag topic support-bundles (check-man apply)

Task N6-W1-sb. Lane: N6-W1-sb. Role: editor. Tier: M.
May change only: `deck/cards/support-bundles`, `dev/logs/N6-W1-sb.md`.
Fact source: `python3 tools/check-man --apply --topic support-bundles` (warm man-cache, no
container, pull or install). Expected flips: the 16 `support-bundles` rows of
`/tmp/opencode/N6/flips-59.json`.

## Command (command, exit code, one result line)

| # | Command | Exit | Result |
| - | - | - | - |
| 1 | python3 tools/check-man --apply --topic support-bundles | 0 | wrote /tmp/opencode/man-check/man-check-2026-12-14.{json,md}; "applied 16 card change(s)"; no pull/run/install line |

The 16 applied changes printed by the tool are exactly the fixture rows: 6 + 2 + 7 + 1 across the
four cards listed below; `xfs-metadump-...` got none.

## Diff verification (git diff -U0 -- deck/cards/support-bundles)

| Check | Expect | Got |
| - | - | - |
| changed lines (numstat added + removed) | 16 + 16 | evidence 6/6, sosreport 2/2, support-state 7/7, supportconfig 1/1 = 16/16 |
| every removed line | `| <fam> | <cmd> | unverified |` | 16/16, nothing else |
| every added line | same `<fam>` and `<cmd>`, tag `man` | 16/16, nothing else |
| each (card, row) is a fixture pair | 16/16 match | 16/16 match, incl. the two `rpm -V <PACKAGE>` rows (rhel row 10, sles row 11) and `dpkg -V` row 14 |
| `verified:` lines changed | none | 0 diff lines contain `verified:`; all five cards still `verified: unverified` |
| files outside the topic | none from this lane | none; `tools/check-man`, `tools/test_check_man_out.py` were already modified before this lane, and the other modified card topics are parallel lanes, not mine |

Cross-check that the change is tag-only downstream: exported this topic's five cards to
`/tmp/opencode/N6-W1-sb/cards` with `tools/export.py --cards-dir ... --out ...` (exit 0) and
compared each record with `deck/index.jsonl`: row-text differences 6/2/7/1/0, zero non-table-row
differences, `meta` identical for all five. So `build.py`/`export.py` will propagate tag cells
only, and the card-level `verified` cannot move while unverified rows remain (`du -sh`, `df -h`,
`cat /etc/os-release`, `rpm -qi`, `zypper lifecycle`, `mokutil`, `xfs_*`).

## Validator

`python3 tools/validate.py`: exit 1, 212 cards, 20 skills: 24 errors, 2 warnings.
- Both warnings are the two pre-existing CONFIRM WITH HUMAN heuristics named in N6-0
  (debug-artifacts kernel-module-identity, live-system stuck-process): unchanged.
- No error names any support-bundles card file. Every error is staleness of generated output
  ("differs from its source card; run tools/build.py", 23 reference copies; "deck/index.jsonl:
  out of date", 1) caused by the in-flight `--apply` of all seven parallel W1 lanes. Six of the 23
  copies are this topic's (vendor-escalation-package x3, support-archive-reading x2,
  storage-latency-analysis x1), each differing from its card only in Commands rows.
- Generated artifacts (`deck/index.jsonl`, `skills/*/references/`, `dist/`) are outside this
  lane's allowed files and are assigned to N6-C/N6-Z (N6-0, line 25), so 0 errors is not reachable
  from this lane; the acceptance's 0-error clause presumes that later rebuild.

## Leftovers

Removed: `/tmp/opencode/N6-W1-sb/` (scratch card copies + export). Also removed the two default
report files this run wrote, `/tmp/opencode/man-check/man-check-2026-12-14.json` and `.md`
(N6-R's report lives in `dev/logs/`, not there). No repository file was deleted; `tools/__pycache__`
and `dev/cache` were not touched.

## Result

All 16 support-bundles flips applied, matching the fixture pairs exactly, tag cells only; no
`verified:` line and no other text changed; nothing outside `deck/cards/support-bundles` was edited
by this lane. Validator errors are generated-artifact staleness from the parallel apply lanes.
STATUS: DONE
cost: in=21000 out=1700 (estimate)

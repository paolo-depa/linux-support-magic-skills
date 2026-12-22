# TC-2: fresh review of TC-1 (merge-audit carrier-H1 refusal)

## Verdict
`approved` - the refusal in `audit_body` is the same text and test as `log_body`, fails closed, and is covered by a test that fails without it; no fix needed.

## Checks
- Rule parity: `audit_body` (tools/taskcommit 552-553) and `log_body` hold the identical line pair `if not lines[first].startswith("# "): raise Refusal(f"{lane.raw}: the first non-blank line must be an H1")`, both after the same empty-file check. The only diff of `tools/taskcommit` is those 2 added lines.
- Five cases driven on in-memory texts (`audit_body`, `log_body` called side by side, scratch in /tmp/opencode):
  - (a) `"## card\n\n| a | b |\n| - | - |\n| 1 | 2 |\n"`: expected Refusal naming the lane and "must be an H1"; actual `dev/logs/LANE.md: the first non-blank line must be an H1` (`log_body` gives the same text).
  - (b) `"# C\n\n## card\n\n| a | b |..."`: expected `## card` and the table kept; actual body `'## card\n\n| a | b |\n| - | - |\n| 1 | 2 |'`.
  - (c) leading blanks then a `## R5 title`, then `## card` and a table (carrier-less, the T076-e11 R5 shape): expected refused; actual same H1 Refusal.
  - (d) blank-only (`"\n  \n\n"`) and empty (`""`): expected the old empty-lane Refusal; actual `an empty lane file` (not the new text).
  - (e) `"# C\n\n\n\n## card\n\ntext\n"`: expected card heading kept; actual `'## card\n\ntext'`.
- Test audit: `test_merge_audit_refuses_a_lane_without_a_carrier_h1` asserts exit 1, the lane path and "must be an H1" in stderr, `dev/AUDIT.md` bytes unchanged (read before and after) and HEAD unchanged. It runs the repo's own `tools/taskcommit` via the `TOOL`/copy path, so a copy tests the copy.
- Mutation (copy of tools/taskcommit, test_taskcommit.py, _lib.py in /tmp/opencode/tc2/mut, the 2 refusal lines deleted, diff confirmed to be exactly those 2 lines): the new test then gives `Ran 1 test` / `FAILED (failures=1)`. Verified once, as the lane claimed.
- Blast radius: every merge-audit lane text in the test file carries an H1 (`# T6 carrier`, `# C`, `# C` at lines 502, 526, 537); the other merge-audit users, tools/test_mkmanifest.py (lines 105, 130, 874), only build manifests and do not run `audit_body`. `python3 -B -m unittest discover -s tools -p test_taskcommit.py`: `Ran 22 tests` / `OK`. No legitimate H1 carrier is refused (cases (b), (e)).
- Docs: `git diff dev/taskcommit.md` shows exactly 2 lines changed: line 73 gained "; a lane whose first non-blank line is not an H1 is refused" and acceptance 6 (line 95) gained the same clause. Nothing else changed.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3` -> `Ran 1309 tests` / `OK` (same count as TC-1). One earlier run, taken while a writer lane's new card `system-log/sssd-...` was mid-edit (~766 tokens), failed 2 test_validate tests on that card's hard limit; the re-run passed. Not related to taskcommit.
- Validate: `python3 -B tools/validate.py | tail -1` -> `216 cards, 24 skills: 2 errors, 0 warnings`; the errors are `deck/index.jsonl: out of date` and the `system-log/sssd-...` card at ~725 tokens (>700), both from the concurrent writer lanes (new cards, index not re-exported). This lane touched no card; the validate state is an input for those lanes, not a verdict input here.
- Scope (`git status --short`): TC lane = tools/taskcommit, tools/test_taskcommit.py, dev/taskcommit.md, dev/logs/TC-1.md (+ this log). MC1 = tools/man-check/packages.txt, deck/cards/support-bundles/{sosreport,supportconfig}-collect-low-impact-archive.md and the 4 skills/*/references copies of them, dev/logs/MC-1.md. DH1 = dev/skill-map.md, dev/worker-brief.md, dev/decisions.md, dev/logs/DH-4.md. Writer lanes = untracked new cards (support-bundles/case-summary-fields-..., system-log/sssd-..., time-dns-tls/systemd-resolved-...) and deck/index.jsonl churn. dev/logs/S-0.md is untracked and belongs to none of the named lanes (not mine; left alone).

## Fixes applied
None.

STATUS: DONE
cost: in=45000 out=3500 (estimate)
- Push done 2026-12-22 at the human's request: ba97397..7ab6f67  main -> main.

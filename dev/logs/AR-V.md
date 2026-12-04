# AR-V: state check before the architecture cleanup (baseline)

Lane: AR-V. Role: check. Tier: L.

Purpose: record the clean baseline (tree state, HEAD, counts, recall, test results) before the architecture cleanup run. Template steps 3 and 5 skipped as instructed by the task.

## Commands and results

| Command | Exit code | Result |
| --- | --- | --- |
| `git status --short` (before) | 0 | empty output, tree clean |
| `git log --oneline -1` | 0 | `58cbcfe WF5-5: phase handoff template (lane rule 12 is in the WF5-0 commit)` |
| `git rev-list --count origin/main..HEAD` | 0 | `7` |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` | 0 | `196 cards, 19 skills: 0 errors, 171 warnings`; among the warnings: `makedumpfile-dump-levels.md` ~644 tokens, `read-kernel-release-from-vmcore.md` ~626, `vmcore-read-kernel-log.md` ~612 over the 600-token budget |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --check` | 0 | `196 records OK: deck/index.jsonl` |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py --check` | 0 | `19 skills, references up to date` |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py` | 0 | recall@k: prose 0.99 (282 questions), log 0.96 (67 questions), overall 0.98 |
| `ls deck/cards \| wc -l` | 0 | `13` (topics) |
| `ls skills \| wc -l` | 0 | `19` (skills) |
| `wc -l deck/eval/questions.jsonl` | 0 | `349` |
| `git ls-files runbooks \| wc -l` | 0 | `13` |
| `git status --short` (after) | 0 | empty output, tree clean; difference before/after: none |

## Test files (run one by one with `PYTHONDONTWRITEBYTECODE=1 python3`)

All 18 pass, each exit code 0, final line `OK`:

- tools/test_check_man_out.py
- tools/test_claimcheck.py
- tools/test_eval_export.py
- tools/test_fetch_sources.py
- tools/test_fixtures.py
- tools/test_hedgelint.py
- tools/test_kgrep.py
- tools/test_kmsg.py
- tools/test_lane_brief.py
- tools/test_lanecheck.py
- tools/test_ledger.py
- tools/test_man.py
- tools/test_mkmanifest.py
- tools/test_mkprompt.py
- tools/test_skeleton.py
- tools/test_snapshot.py
- tools/test_taskcommit.py
- tools/test_validate.py

## Baseline counts

- cards: 196
- topics (`deck/cards/` subdirectories): 13
- eval questions: 349
- skills: 19
- recall: overall 0.98 (prose 0.99 over 282, log 0.96 over 67)
- tracked runbook files: 13 (collection: 2, kernel: 9, memory: 2)

## Note for the orchestrator

The task context expected 19 tracked runbook files; the measured count is 13 (`git ls-files runbooks`). The context figure is not reproducible from this tree; the recorded baseline is 13. All other expected figures match exactly (196 cards, 13 topics, 349 questions, 19 skills, recall 0.98).

Result: tree clean before and after, HEAD is `58cbcfe`, 7 commits ahead of `origin/main`; validate/export/build all pass (0 errors, 171 warnings), recall 0.98, all 18 test files pass. Only discrepancy: runbook count 13 vs 19 expected in the task context.

STATUS: DONE
cost: in=3400 out=520 (estimate)

# L0-V: baseline check before Phase 0

Task L0-V. Lane: L0-V. Role: check. Tier: L.

Purpose: record the clean baseline (tree, HEAD, unpushed count, test files, validate counts, recall) before Phase 0. Check-template steps 3 and 5 (snapshot, lanecheck/ledger) skipped; the spec lists only the commands run here.

## Commands

| Command | Exit | Result |
| --- | --- | --- |
| git status --short (before) | 0 | clean (no output) |
| git log --oneline -3 | 0 | ea4ff6b FU-D5: decisions entry 35 records the second push; c229f3d FU-D4: tool round done; 0942f7e FU-C: final check |
| git rev-list --count origin/main..HEAD | 0 | 1 |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py | 0 | 196 cards, 19 skills: 0 errors, 171 warnings |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --check | 0 | 196 records OK: deck/index.jsonl |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py --check | 0 | 19 skills, references up to date |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py --fail-under 0.8 | 0 | overall recall@3 0.98 (349 questions, 196 records) |
| git status --short (after) | 0 | clean (no output) |

All python invocations ran with PYTHONDONTWRITEBYTECODE=1.

## Test files

19 files, run one by one with PYTHONDONTWRITEBYTECODE=1 python3; every file exit 0 and finished OK. Total 283 tests.

| File | Exit | Result |
| --- | --- | --- |
| tools/test_check_man_out.py | 0 | Ran 6 tests, OK |
| tools/test_claimcheck.py | 0 | Ran 22 tests, OK |
| tools/test_eval_export.py | 0 | Ran 16 tests, OK |
| tools/test_fetch_sources.py | 0 | Ran 44 tests, OK |
| tools/test_fixtures.py | 0 | Ran 5 tests, OK |
| tools/test_hedgelint.py | 0 | Ran 12 tests, OK |
| tools/test_kgrep.py | 0 | Ran 10 tests, OK |
| tools/test_kmsg.py | 0 | Ran 8 tests, OK |
| tools/test_lane_brief.py | 0 | Ran 17 tests, OK |
| tools/test_lanecheck.py | 0 | Ran 9 tests, OK |
| tools/test_ledger.py | 0 | Ran 9 tests, OK |
| tools/test_lib.py | 0 | Ran 9 tests, OK |
| tools/test_man.py | 0 | Ran 8 tests, OK |
| tools/test_mkmanifest.py | 0 | Ran 32 tests, OK |
| tools/test_mkprompt.py | 0 | Ran 11 tests, OK |
| tools/test_skeleton.py | 0 | Ran 10 tests, OK |
| tools/test_snapshot.py | 0 | Ran 11 tests, OK |
| tools/test_taskcommit.py | 0 | Ran 20 tests, OK |
| tools/test_validate.py | 0 | Ran 24 tests, OK |

No failing files.

## Baseline counts

- cards: 196 (validate.py and export.py agree)
- skills: 19 (validate.py and build.py agree)
- validate errors: 0
- validate warnings: 171 (token-budget and one heuristic CONFIRM line)
- eval questions: 349
- test files: 19 (283 tests total, all pass)

## recall@3 (step 5)

- overall: 0.98
- by class: prose 0.99 (282 questions), log 0.96 (67 questions)
- by topic: vmcore 1.00 (18), kernel-log 0.94 (78), system-log 1.00 (56), process-core 1.00 (17), binary-analysis 1.00 (10), debug-artifacts 1.00 (5), support-bundles 1.00 (10), performance 0.98 (56), live-system 0.97 (32), packages 1.00 (10), time-dns-tls 1.00 (8), ha-cluster 1.00 (14), hardware 1.00 (35)

## git status difference

Before: clean. After: clean. Difference: none (only the new file dev/logs/L0-V.md).

## Note for the orchestrator

The task context carried an unverified claim of 16 test suites; the measured count is 19 test files (283 tests). The two earlier check logs (FU-V, AR-V) recorded 18 because both omitted tools/test_lib.py. Every other expected figure matches exactly (clean tree, HEAD ea4ff6b, 1 ahead, 196 cards, 19 skills, 0 errors / 171 warnings, recall 0.98).

Result: baseline clean and consistent; tree clean before and after, HEAD ea4ff6b, 1 commit ahead of origin/main; validate/export/build pass, recall 0.98, all 19 test files pass. Only correction to prior context: 19 test files, not 16.

STATUS: DONE
cost: in=140000 out=7000 (estimate)

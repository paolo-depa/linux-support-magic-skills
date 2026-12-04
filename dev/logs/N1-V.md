# N1-V: preflight check before run N1

Task N1-V. Lane: N1-V. Role: check. Tier: L.
Check goal: record repository state, run every test file, validate, export and build checks, and save the per-topic recall of tools/eval.py as the baseline.
May write only: /tmp/opencode/N1-V/, /tmp/opencode/baseline/n1v-eval.txt, dev/logs/N1-V.md

Expected state: clean tree, HEAD 5981ac6, 0 commits ahead, 196 cards, 22 test files.
Actual matches the expectation on all five points; no difference found.

## Commands

All python commands run with PYTHONDONTWRITEBYTECODE=1.

| Command | Exit | Result |
|---|---|---|
| git status --short | 0 | (empty; clean tree) |
| git log --oneline -3 | 0 | HEAD 5981ac6 L0-F2: final check of Phase 0; before 15cabd3, 0a9953d |
| git rev-list --count origin/main..HEAD | 0 | 0 |
| tools/state | 0 | cards 196; topics 13; questions 349; skills 19; test-files 22 |
| python3 tools/test_check_man_out.py | 0 | OK |
| python3 tools/test_claimcheck.py | 0 | OK |
| python3 tools/test_eval_export.py | 0 | OK |
| python3 tools/test_fetch_sources.py | 0 | OK |
| python3 tools/test_fixtures.py | 0 | OK |
| python3 tools/test_hedgelint.py | 0 | OK |
| python3 tools/test_kgrep.py | 0 | OK |
| python3 tools/test_kmsg.py | 0 | OK |
| python3 tools/test_lane_brief.py | 0 | OK |
| python3 tools/test_lanecheck.py | 0 | OK |
| python3 tools/test_ledger.py | 0 | OK |
| python3 tools/test_lib.py | 0 | OK |
| python3 tools/test_man.py | 0 | OK |
| python3 tools/test_mkmanifest.py | 0 | OK |
| python3 tools/test_mkprompt.py | 0 | OK |
| python3 tools/test_room.py | 0 | OK |
| python3 tools/test_skeleton.py | 0 | OK |
| python3 tools/test_snapshot.py | 0 | OK |
| python3 tools/test_state.py | 0 | OK |
| python3 tools/test_task.py | 0 | OK |
| python3 tools/test_taskcommit.py | 0 | OK |
| python3 tools/test_validate.py | 0 | OK |
| python3 tools/validate.py | 0 | 196 cards, 19 skills: 0 errors, 171 warnings |
| python3 tools/export.py --check | 0 | 196 records OK: deck/index.jsonl |
| python3 tools/build.py --check | 0 | 19 skills, references up to date |
| python3 tools/eval.py (stdout saved to /tmp/opencode/baseline/n1v-eval.txt) | 0 | overall 0.98 recall over all expected ids (349 questions) |
| git status --short (after) | 0 | (empty; clean tree) |

22 test files found, all 22 run, all exit 0.

## Validate warnings (recorded only)

171 warnings total: 170 are "over the 600 budget; split the card" (token count over 600 on individual cards across all 13 topics), 1 is a heuristic "command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)" on deck/cards/live-system/stuck-process-first-split-by-state-letter-and-syscall.md. No errors.

## Baseline

/tmp/opencode/baseline/n1v-eval.txt (369 lines) holds the full eval output including the per-topic recall section:

```
--- recall@k by topic (349 questions, 196 records) ---
vmcore             1.00  (18 questions)
kernel-log         0.94  (78 questions)
system-log         1.00  (56 questions)
process-core       1.00  (17 questions)
binary-analysis    1.00  (10 questions)
debug-artifacts    1.00  (5 questions)
support-bundles    1.00  (10 questions)
performance        0.98  (56 questions)
live-system        0.97  (32 questions)
packages           1.00  (10 questions)
time-dns-tls       1.00  (8 questions)
ha-cluster         1.00  (14 questions)
hardware           1.00  (35 questions)
```

by class: prose 0.99 (282), log 0.96 (67), overall 0.98.

## Git status difference

Before: clean. After: clean. No difference; nothing in the repository was edited.

## Notes

- No snapshot files were named in the fact sources, so no snapshot step was run.
- /tmp/opencode/N1-V/prompt.txt pre-existed before this task; it was left untouched.
- /tmp/opencode/baseline/n1v-eval.txt is a deliverable and was not deleted.

Result: preflight passed; clean tree at 5981ac6, 0 ahead, 196 cards, 22/22 tests exit 0, validate 0 errors (171 warnings), export and build checks exit 0, baseline saved.
STATUS: DONE
cost: in=2400 out=1800 (estimate)

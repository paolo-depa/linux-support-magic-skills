# N2-V check log

Task N2-V. Lane: N2-V. Role: check. Goal: record the repository state, run every test file, the validator, the export and build checks, and save the eval output as the new baseline. All python commands run with `PYTHONDONTWRITEBYTECODE=1`; every test file with `python3 -B`.

## State
- HEAD: b94fda9 (N1-F: final check of run N1)
- commits ahead of origin/main: 29
- tools/state: cards 209, topics 13, questions 375, skills 19, test-files 22

## Command table
| Command | Exit | Result |
| --- | --- | --- |
| git status --short (before) | 0 | clean (no output) |
| git log --oneline -3 | 0 | b94fda9 N1-F (HEAD) |
| git rev-list --count origin/main..HEAD | 0 | 29 |
| python3 -B tools/state | 0 | 209 / 13 / 375 / 19 / 22 |
| python3 -B tools/test_check_man_out.py | 0 | ok |
| python3 -B tools/test_claimcheck.py | 0 | ok |
| python3 -B tools/test_eval_export.py | 0 | ok |
| python3 -B tools/test_fetch_sources.py | 0 | ok |
| python3 -B tools/test_fixtures.py | 0 | ok |
| python3 -B tools/test_hedgelint.py | 0 | ok |
| python3 -B tools/test_kgrep.py | 0 | ok |
| python3 -B tools/test_kmsg.py | 0 | ok |
| python3 -B tools/test_lane_brief.py | 0 | ok |
| python3 -B tools/test_lanecheck.py | 0 | ok |
| python3 -B tools/test_ledger.py | 0 | ok |
| python3 -B tools/test_lib.py | 0 | ok |
| python3 -B tools/test_man.py | 0 | ok |
| python3 -B tools/test_mkmanifest.py | 0 | ok |
| python3 -B tools/test_mkprompt.py | 0 | ok |
| python3 -B tools/test_room.py | 0 | ok |
| python3 -B tools/test_skeleton.py | 0 | ok |
| python3 -B tools/test_snapshot.py | 0 | ok |
| python3 -B tools/test_state.py | 0 | ok |
| python3 -B tools/test_taskcommit.py | 0 | ok |
| python3 -B tools/test_task.py | 0 | ok |
| python3 -B tools/test_validate.py | 0 | ok |
| python3 -B tools/validate.py | 0 | 209 cards, 19 skills: 0 errors, 180 warnings |
| python3 -B tools/export.py --check | 0 | 209 records OK: deck/index.jsonl |
| python3 -B tools/build.py --check | 0 | 19 skills, references up to date |
| python3 -B tools/eval.py | 0 | stdout saved to /tmp/opencode/baseline/n2v-eval.txt |
| git status --short (after) | 0 | only ?? dev/logs/N2-V.md |

## Eval baseline
- Saved to /tmp/opencode/baseline/n2v-eval.txt (375 questions, 209 records).
- Per-topic recall@3: vmcore 1.00, kernel-log 0.94, system-log 1.00, process-core 1.00, binary-analysis 1.00, debug-artifacts 1.00, support-bundles 1.00, performance 0.98, live-system 0.97, packages 1.00, time-dns-tls 1.00, ha-cluster 1.00, hardware 1.00.

## Snapshot
- N/A: fact sources list commands, not files to snapshot.

## git status difference
- before: clean
- after: ?? dev/logs/N2-V.md (the new log only)

## Differences from expected
- none: HEAD b94fda9, 29 commits ahead, 209 cards, 13 topics, 375 questions, 19 skills, 22 test files, all tests exit 0, validate 0 errors / 180 warnings, export --check exit 0, build --check exit 0, per-topic recall kernel-log 0.94 / performance 0.98 / live-system 0.97 / all others 1.00.

Result: every check matches the expected values; the eval baseline was saved.
STATUS: DONE
cost: in=32000 out=4000 (estimate)

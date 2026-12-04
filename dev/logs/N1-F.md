# N1-F: final check of run N1

Task N1-F. Lane: N1-F. Check goal: final check of run N1
May write only: dev/logs/N1-F.md, /tmp/opencode/N1-F/
Fact sources: git status --short; git log --oneline -4; git rev-list --count origin/main..HEAD; tools/state; python3 for each tools/test_*.py; tools/validate.py; tools/export.py --check; tools/build.py --check; tools/eval.py (stdout to /tmp/opencode/N1-F/eval.txt); tools/eval.py --baseline /tmp/opencode/baseline/n1v-eval.txt (stdout to /tmp/opencode/N1-F/compare.txt)
Acceptance: every test file exits 0; validate reports 0 errors (warning count recorded); export --check and build --check exit 0; baseline compare exits 0 with no topic below baseline; log lists the expected state and each difference; log ends STATUS: DONE

## Commands

| Command | Exit | Result |
|---|---|---|
| git status --short (before work) | 0 | M dev/decisions.md; ?? dev/logs/N1-Z.md; ?? dev/logs/N1-handoff-1.md |
| git log --oneline -4 | 0 | fcc60ef N1-Q: regenerate the index for the 13 E4 cards; 6573c57 N1-Q: retrieval questions; 7f76fd5 N1-W5; cdb714e N1-W4 |
| git rev-list --count origin/main..HEAD | 0 | 27 |
| python3 tools/state | 0 | cards 209; topics 13; questions 375; skills 19; test-files 22 |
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
| python3 tools/validate.py | 0 | 209 cards, 19 skills: 0 errors, 180 warnings (178 token-budget, 2 CONFIRM-heuristic) |
| python3 tools/export.py --check | 0 | 209 records OK: deck/index.jsonl |
| python3 tools/build.py --check | 0 | 19 skills, references up to date |
| python3 tools/eval.py | 0 | 395 lines saved to /tmp/opencode/N1-F/eval.txt |
| python3 tools/eval.py --baseline /tmp/opencode/baseline/n1v-eval.txt | 0 | 437 lines saved to /tmp/opencode/N1-F/compare.txt |

All python commands ran with PYTHONDONTWRITEBYTECODE=1.

## Per-topic recall (eval.txt block)

```
--- recall@k by topic (375 questions, 209 records) ---
vmcore             1.00  (18 questions)
kernel-log         0.94  (78 questions)
system-log         1.00  (56 questions)
process-core       1.00  (17 questions)
binary-analysis    1.00  (10 questions)
debug-artifacts    1.00  (27 questions)
support-bundles    1.00  (10 questions)
performance        0.98  (60 questions)
live-system        0.97  (32 questions)
packages           1.00  (10 questions)
time-dns-tls       1.00  (8 questions)
ha-cluster         1.00  (14 questions)
hardware           1.00  (35 questions)
```

## Baseline compare (compare.txt block, baseline /tmp/opencode/baseline/n1v-eval.txt)

```
--- baseline compare (tolerance 0.00) ---
vmcore             1.00 -> 1.00  same
kernel-log         0.94 -> 0.94  same
system-log         1.00 -> 1.00  same
process-core       1.00 -> 1.00  same
binary-analysis    1.00 -> 1.00  same
debug-artifacts    1.00 -> 1.00  same
support-bundles    1.00 -> 1.00  same
performance        0.98 -> 0.98  same
live-system        0.97 -> 0.97  same
packages           1.00 -> 1.00  same
time-dns-tls       1.00 -> 1.00  same
ha-cluster         1.00 -> 1.00  same
hardware           1.00 -> 1.00  same
```

Per-question detail (printed only, not a gate): 26 questions appear only now, all n/a to 1.00: 22 in debug-artifacts (new T042 debuginfo build cards), 4 in performance (new T044 perf.data and trace-cmd cards). No regressions.

## Expected state vs actual

| Item | Expected | Actual | Match |
|---|---|---|---|
| cards | 209 | 209 | yes |
| topics | 13 | 13 | yes |
| questions | 375 | 375 | yes |
| skills | 19 | 19 | yes |
| test files | 22 | 22 | yes |
| HEAD | the commit of N1-Z or earlier | fcc60ef N1-Q (earlier than N1-Z) | yes |
| uncommitted paths | only dev/logs/N1-Z.md, dev/logs/N1-handoff-1.md, dev/decisions.md, dev/logs/N1-F.md | before this log: dev/decisions.md (M), dev/logs/N1-Z.md (??), dev/logs/N1-handoff-1.md (??); after this log: the four expected paths exactly | yes |

## Differences from the expected state

None. All acceptance criteria met: 22 of 22 test files exit 0; validate 0 errors (180 warnings recorded); export --check exit 0; build --check exit 0; baseline compare exit 0 with no topic below its baseline.

## Git status difference

Before work: 3 paths (dev/decisions.md modified; dev/logs/N1-Z.md and dev/logs/N1-handoff-1.md untracked). After work: the same 3 plus this log dev/logs/N1-F.md untracked. No other paths changed; no tracked file was modified by this check.

Result: run N1 final check passes; state matches the expected state with no differences.
STATUS: DONE
cost: in=30000 out=2000 (estimate)

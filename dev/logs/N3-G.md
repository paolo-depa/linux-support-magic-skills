# N3-G Check Log

Task N3-G. Lane: N3-G. Check goal: regenerate the skill card copies and the deck index after the new card and the new questions, then check validation and the retrieval eval against the baseline.
May write only: deck/index.jsonl, skills/ (generated), dev/logs/N3-G.md, /tmp/opencode/baseline/n3g-eval.txt
Fact sources: tools/build.py, tools/export.py, tools/validate.py, tools/eval.py, /tmp/opencode/baseline/n3v-eval.txt, tools/state

## Commands

| Command | Exit | Result |
|---------|------|--------|
| git status --short (before) | 0 | 3 modified tracked files (questions.jsonl, AUDIT.md, e4a-fact-survey.md) plus untracked files left by other lanes |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py | 0 | 20 skills, 183 references: 0 written, 0 removed |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py | 0 | wrote 211 records to deck/index.jsonl |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/build.py --check | 0 | 20 skills, references up to date |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --check | 0 | 211 records OK: deck/index.jsonl |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py | 0 | 211 cards, 20 skills: 0 errors, 185 warnings |
| tools/state | 0 | cards 211, topics 13, questions 379, skills 20, test-files 22 (all match) |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py | 0 | saved to /tmp/opencode/baseline/n3g-eval.txt (379 questions, 211 records) |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py --baseline /tmp/opencode/baseline/n3v-eval.txt | 0 | all 13 topics same; 2 per-question changes, both new |
| git status --short (after) | 0 | 4 modified tracked files (adds deck/index.jsonl) |

## Per-topic recall@3 side by side (baseline n3v -> n3g)

| Topic | n3v (questions) | n3g (questions) |
|-------|-----------------|-----------------|
| vmcore | 1.00 (18) | 1.00 (18) |
| kernel-log | 0.94 (78) | 0.94 (78) |
| system-log | 1.00 (56) | 1.00 (56) |
| process-core | 1.00 (17) | 1.00 (17) |
| binary-analysis | 1.00 (10) | 1.00 (10) |
| debug-artifacts | 1.00 (29) | 1.00 (31) |
| support-bundles | 1.00 (10) | 1.00 (10) |
| performance | 0.98 (60) | 0.98 (60) |
| live-system | 0.97 (32) | 0.97 (32) |
| packages | 1.00 (10) | 1.00 (10) |
| time-dns-tls | 1.00 (8) | 1.00 (8) |
| ha-cluster | 1.00 (14) | 1.00 (14) |
| hardware | 1.00 (35) | 1.00 (35) |

By class: prose 0.99 (307) -> 0.99 (308); log 0.96 (70) -> 0.96 (71); overall 0.98 -> 0.98.

## Differences versus the baseline

- Total: 377 -> 379 questions, 210 -> 211 records.
- debug-artifacts: 29 -> 31 questions, recall unchanged at 1.00. The two new questions, both recall 1.00:
  - 'WARNING: possible circular locking dependency detected, and after that no other lockdep warning shows up for the rest of the boot'
  - 'lockdep complains MAX_LOCKDEP_KEYS too low, how can I check how many lock classes the kernel uses compared with the limit'
- No other per-question change; no topic below its baseline; overall recall unchanged at 0.98.

## Git status

`git status --short` after the work:

```
 M deck/eval/questions.jsonl
 M deck/index.jsonl
 M dev/AUDIT.md
 M dev/e4a-fact-survey.md
?? deck/cards/debug-artifacts/kernel-lockdep-and-kmemleak-report-strings-and-table-limits.md
?? dev/lab-sheet.md
?? dev/logs/N3-LS.md
?? dev/logs/N3-P2.md
?? dev/logs/N3-Q.md
?? dev/logs/N3-S.md
?? dev/logs/N3-SC.md
?? dev/logs/N3-SR.md
?? dev/logs/N3-SW.md
?? dev/logs/N3-V.md
?? dev/logs/N3-W2.md
?? dev/logs/N3-X2.md
?? dev/spot-check-T068.md
?? skills/log-triage/
```

Difference before -> after: only ` M deck/index.jsonl` was added; every other line is identical. This lane changes no tracked file except deck/index.jsonl (211 records, one per card) and the new untracked log.

## skills/ check

`git status --short -- skills` prints only `?? skills/log-triage/` (untracked, left by another lane). The build wrote 0 files, so this lane changed no file under skills/ outside skills/log-triage/ and no tracked file under skills/ at all.

Result: build and export regenerated in sync (both --check exit 0); validation 0 errors with 185 warnings; tools/state matches all five expected counts; the eval matches the baseline per topic with the expected 2 new debug-artifacts questions at recall 1.00.
STATUS: DONE
cost: in=12000 out=2500 (estimate)

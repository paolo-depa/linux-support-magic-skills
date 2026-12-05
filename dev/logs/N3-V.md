# N3-V Check Log

Task N3-V. Lane: N3-V. Check goal: verify repository state from HEAD and regenerate the eval baseline.
May write only: dev/logs/N3-V.md, /tmp/opencode/baseline/n3v-eval.txt
Fact sources: tools/state, tools/validate.py, tools/eval.py, git, /tmp/opencode/baseline/n2v-eval.txt

## Commands

| Command | Exit | Result |
|---------|------|--------|
| git status --short | 0 | (clean, nothing printed) |
| git rev-parse --short HEAD | 0 | 117ee32 |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/state | 0 | cards 210, topics 13, questions 377, skills 19, test-files 22 |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py | 0 | 210 cards, 19 skills: 0 errors, 185 warnings |
| PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py | 0 | saved to /tmp/opencode/baseline/n3v-eval.txt |

## Per-topic recall@3 (n3v)

```
vmcore             1.00  (18 questions)
kernel-log         0.94  (78 questions)
system-log         1.00  (56 questions)
process-core       1.00  (17 questions)
binary-analysis    1.00  (10 questions)
debug-artifacts    1.00  (29 questions)
support-bundles    1.00  (10 questions)
performance        0.98  (60 questions)
live-system        0.97  (32 questions)
packages           1.00  (10 questions)
time-dns-tls       1.00  (8 questions)
ha-cluster         1.00  (14 questions)
hardware           1.00  (35 questions)
```

## Diff from n2v-eval.txt

- 2 new questions added under debug-artifacts (KASAN memory overhead, lockdep off message).
- Total: 375 → 377 questions, 209 → 210 records.
- debug-artifacts: 27 → 29 questions (recall unchanged at 1.00).
- prose: 306 → 307, log: 69 → 70 (class counts reflect the 2 new questions).
- No per-topic recall changed; overall recall unchanged at 0.98.

## Git status difference

Before and after work: clean (nothing printed). No tracked files changed.

Result: All acceptance numbers match; eval baseline regenerated with 2 new debug-artifacts questions; no recall regression.
STATUS: DONE
cost: in=8500 out=2000 (estimate)

# N4-V lane check

Task N4-V. Lane: N4-V. Check goal: repository state from HEAD, D4 man-check cache, eval baseline.
May write only: dev/logs/N4-V.md, /tmp/opencode/baseline/n4v-eval.txt

## Command table

| Command | Exit | Result |
|---|---|---|
| `git status --short` (before) | 0 | (empty — working tree clean) |
| `git rev-parse --short HEAD` | 0 | 530130b |
| `git rev-list --count origin/main..HEAD` | 0 | 14 |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/state` | 0 | cards 211, topics 13, questions 379, skills 20, test-files 22 |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` (tail) | 0 | 211 cards, 20 skills: 0 errors, 185 warnings |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/eval.py > /tmp/opencode/baseline/n4v-eval.txt` | 0 | 379 questions, 211 records, overall 0.98 |
| `find dev/cache/man-check -name '*.man' -newer tools/check-man` | 0 | (empty — no .man file newer than tools/check-man) |
| `ls dev/cache/man-check` | 0 | almalinux_10, almalinux_9, _candidates.json, debian_13, registry.suse.com_bci_bci-base_15.6 |
| `git status --short` (after) | 0 | (empty — working tree clean) |

## D4 man-check cache

`find dev/cache/man-check -name '*.man' -newer tools/check-man` returned no output.
The human has not added new .man files to the cache since `tools/check-man` was last modified.
Cache contents: almalinux_10, almalinux_9, debian_13, registry.suse.com_bci_bci-base_15.6 (images) plus _candidates.json.

## Eval baseline

Saved to `/tmp/opencode/baseline/n4v-eval.txt`.
Per-topic recall:

```
vmcore             1.00  (18 questions)
kernel-log         0.94  (78 questions)
system-log         1.00  (56 questions)
process-core       1.00  (17 questions)
binary-analysis    1.00  (10 questions)
debug-artifacts    1.00  (31 questions)
support-bundles    1.00  (10 questions)
performance        0.98  (60 questions)
live-system        0.97  (32 questions)
packages           1.00  (10 questions)
time-dns-tls       1.00  (8 questions)
ha-cluster         1.00  (14 questions)
hardware           1.00  (35 questions)
```

Difference vs n3g-eval.txt: **identical** (byte-for-byte match via `diff`).

## Git status difference

Before work: empty. After work: empty. No tracked file changed.

## Acceptance summary

| Criterion | Expected | Actual | OK |
|---|---|---|---|
| `git status --short` before log | empty | empty | yes |
| `git rev-parse --short HEAD` | 530130b | 530130b | yes |
| `git rev-list --count origin/main..HEAD` | 14 | 14 | yes |
| `tools/state` | 211/13/379/20/22 | 211/13/379/20/22 | yes |
| `tools/validate.py` | 0 errors, 185 warnings | 0 errors, 185 warnings | yes |
| eval baseline saved | n4v-eval.txt | n4v-eval.txt | yes |
| per-topic recall vs n3g | identical | identical | yes |
| D4 cache (no new .man) | reported | no new .man files | yes |
| no tracked file changed | only N4-V.md | only N4-V.md | yes |

Result: All acceptance criteria met. D4 cache has no new .man files. Eval baseline identical to N3-G.

STATUS: DONE
cost: in=4200 out=900 (estimate)

# N2-F: final check of run N2

Task N2-F. Lane: N2-F. Check goal: state, every test file, validate, export and build checks, and the recall per topic against the baseline.
May write only: dev/logs/N2-F.md, /tmp/opencode/N2-F/
All python run with PYTHONDONTWRITEBYTECODE=1.

## Commands

| # | Command | Exit | Result |
|---|---------|------|--------|
| 1 | git status --short | 0 | ` M dev/decisions.md`, `?? dev/logs/N2-Z.md`, `?? dev/logs/N2-handoff-1.md` |
| 2 | git log --oneline -4 | 0 | HEAD `abec710 N2-GI: regenerate the index ...`; then c8493ca, 704bbff, 43fe68d |
| 3 | git rev-list --count origin/main..HEAD | 0 | `39` |
| 4 | tools/state | 0 | cards 210, topics 13, questions 377, skills 19, test-files 22 |
| 5 | python3 -B tools/test_*.py (22 files) | 0 | every file exit 0 (test_check_man_out, claimcheck, eval_export, fetch_sources, fixtures, hedgelint, kgrep, kmsg, lane_brief, lanecheck, ledger, lib, man, mkmanifest, mkprompt, room, skeleton, snapshot, state, taskcommit, task, validate) |
| 6 | tools/validate.py | 0 | `210 cards, 19 skills: 0 errors, 185 warnings` |
| 7 | tools/export.py --check | 0 | `210 records OK: deck/index.jsonl` |
| 8 | tools/build.py --check | 0 | `19 skills, references up to date` |
| 9 | tools/eval.py (stdout to /tmp/opencode/N2-F/eval.txt) | 0 | 377 questions, 210 records; overall 0.98 |
| 10 | tools/eval.py --baseline /tmp/opencode/baseline/n2v-eval.txt (stdout to /tmp/opencode/N2-F/compare.txt) | 0 | every topic `same` (tolerance 0.00); no topic below baseline |

## Per-topic recall (recall@3)

| topic | recall | questions | baseline | delta |
|-------|--------|-----------|----------|-------|
| vmcore | 1.00 | 18 | 1.00 | same |
| kernel-log | 0.94 | 78 | 0.94 | same |
| system-log | 1.00 | 56 | 1.00 | same |
| process-core | 1.00 | 17 | 1.00 | same |
| binary-analysis | 1.00 | 10 | 1.00 | same |
| debug-artifacts | 1.00 | 29 | 1.00 | same |
| support-bundles | 1.00 | 10 | 1.00 | same |
| performance | 0.98 | 60 | 0.98 | same |
| live-system | 0.97 | 32 | 0.97 | same |
| packages | 1.00 | 10 | 1.00 | same |
| time-dns-tls | 1.00 | 8 | 1.00 | same |
| ha-cluster | 1.00 | 14 | 1.00 | same |
| hardware | 1.00 | 35 | 1.00 | same |

By class: prose 0.99 (307), log 0.96 (70), overall 0.98.
Baseline compare: 13/13 topics `same`; no topic below baseline.

## Diffs from expected values

None.
- HEAD abec710: expected abec710. match
- commits ahead of origin/main: 39 (expected 39). match
- cards 210, topics 13, questions 377, skills 19, test-files 22: all match expected
- git status --short before this log: exactly `M dev/decisions.md`, `?? dev/logs/N2-Z.md`, `?? dev/logs/N2-handoff-1.md`. match
- all 22 test files exit 0: match
- validate 0 errors, 185 warnings (185 expected): match
- export --check 210 records, exit 0: match
- build --check exit 0: match
- baseline compare exit 0, no topic below baseline: match

## git status before / after

Before (before this log): ` M dev/decisions.md`, `?? dev/logs/N2-Z.md`, `?? dev/logs/N2-handoff-1.md`
After (this log written): adds `?? dev/logs/N2-F.md`
Difference: one new untracked file, dev/logs/N2-F.md. No tracked file changed by this check.

Result: all acceptance criteria met; no differences from expected values.

STATUS: DONE
cost: in=140000 out=4000 (estimate)

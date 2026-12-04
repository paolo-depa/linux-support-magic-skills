# FU-E1: retire the E3, E5 and E10 fact surveys

Lane FU-E1, role editor. Human decision of 2026-12-04: the three surveys are retired.

## Grep before editing

Searched the repo, excluding `dev/logs`, `dev/cache`, `dev/research` and the three files themselves, for `e3-fact-survey`, `e5-fact-survey` and `e10-fact-survey`. Every hit:

- `dev/adr/0009-performance-and-live-system-topics.md` lines 8 and 32 (allowed by the task)
- `dev/taskcommit.md` line 22 (the worked example)
- `dev/decisions.md` lines 3, 17, 118 and 308 (owned by another task)
- `tools/kmsg-check/sources.txt` line 241 (comment)

No hit outside the listed files, so no stop.

## Deletes

`rm` on the three tracked files. `git status --short` now shows ` D dev/e3-fact-survey.md`, ` D dev/e5-fact-survey.md`, ` D dev/e10-fact-survey.md`. `ls` on all three fails with "No such file or directory".

## dev/taskcommit.md

Rewrote the worked manifest example in lines 18 to 24 only: `batch: E3` -> `batch: E11`, `commit: E3-0` -> `commit: E11-0`, the subject to `E11-0: fact-source survey for epic E11`, `path: dev/e3-fact-survey.md` -> `path: dev/e11-fact-survey.md`, and both `dev/logs/E3-0.md` lines to `dev/logs/E11-0.md`. `dev/e11-fact-survey.md` and `dev/logs/E11-0.md` both exist.

Check: `git diff dev/taskcommit.md` shows exactly this hunk plus the earlier line 109 hunk from FU-T1, which is left untouched.

## tools/kmsg-check/sources.txt

Line 241: `(dev/e5-fact-survey.md)` -> `(the E5 survey, retired 2026-12-04, kept in git history)`. `git diff` of the file shows this one line only.

## Checks

- `grep -rn -E 'e3-fact-survey|e5-fact-survey|e10-fact-survey' .` outside `dev/logs`, `dev/cache`, `dev/research`, `dev/decisions.md` and ADR 0009: no hits.
- `python3 tools/test_kmsg.py`: 8 tests OK.
- `python3 tools/test_taskcommit.py`: 19 tests OK.
- `python3 tools/validate.py`: 0 errors, 171 warnings.

Other paths shown by `git status --short` belong to other lanes, not to this task: `LICENSE`, `dev/adr/0005`, `0007`, `0009`, `0011`, `0012`, `0013`, `dev/skill-map.md`, `dev/skill-set.md`, and the untracked logs `FU-A1.md`, `FU-LIC.md`, `FU-R.md`, `FU-S1.md`, `FU-T1.md`, `FU-V.md`.

Result: three surveys retired, the example and the comment repointed, tests and validator pass.

STATUS: DONE
cost: in=18000 out=2600 (estimate)

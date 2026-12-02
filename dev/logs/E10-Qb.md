# E10-Qb questions for the wave b cards (M tier, 2026-12-02)

One lane; questions reviewed with the cards in T072-b.

## Lane E10-Qb

Lane: E10-Qb. Role: writer. Tier: M.

## Step 1 - draft files checked (acceptance 1)

| file | lines | valid JSON | keys present | expect ids on disk |
| --- | --- | --- | --- | --- |
| /tmp/opencode/B1/Q.jsonl | 8 | yes | yes | yes |
| /tmp/opencode/B2/Q.jsonl | 8 | yes | yes | yes |
| /tmp/opencode/B3/Q.jsonl | 10 | yes | yes | yes |

Total 26 lines, as required. Every line is valid JSON with exactly the keys
`q`, `expect`, `k`, `topic`, `class`, in that order. A local script resolved every
`expect` id against the card file names under `deck/cards/*/*.md` (134 cards on
disk): no id was missing. No line was reworded; the H-reviewed lines were taken
verbatim.

Topic mix of the 26 new lines:

| file | performance | live-system |
| --- | --- | --- |
| B1 | 8 (7 prose, 1 log) | 0 |
| B2 | 2 prose | 6 prose |
| B3 | 8 prose | 2 prose |
| total | 18 (17 prose, 1 log) | 8 prose |

## Step 2 - append (acceptance 2)

- Appended B1, then B2, then B3, in that order, to `deck/eval/questions.jsonl`.
- 198 lines before, 224 after (198 + 26). Key order and spacing unchanged:
  `{"q": ..., "expect": [...], "k": 3, "topic": ..., "class": ...}`, the same style
  as the existing lines.
- Before/after byte check: the old file was saved in memory and the appended file
  starts with those exact bytes, so no existing line was reordered, edited or
  deleted. `git diff --numstat` reports `26 0` for the file.
- LF endings, no CR anywhere in the new lines; the file ends with exactly one
  newline (`od`-level check on the last two bytes: `}\n`). All 224 lines parse as
  JSON, and no new `q` duplicates an existing one.

## Step 3 - temporary index and eval run (acceptance 3)

- `PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --out /tmp/opencode/E10-Qb/index.jsonl`
  -> wrote 134 records (all cards currently on disk, including the 13 wave b cards).
  The default `deck/index.jsonl` was not written.
- `python3 tools/eval.py --chunks /tmp/opencode/E10-Qb/index.jsonl --questions deck/eval/questions.jsonl --show-misses`
  -> exit 0, output saved to `/tmp/opencode/E10-Qb/eval-after.txt`.

## Step 4 - recall after wave a and now (acceptance 4)

Before figures come from `/tmp/opencode/E10-Qa/eval-after.txt` (198 questions,
121 records). Now figures come from `/tmp/opencode/E10-Qb/eval-after.txt`
(224 questions, 134 records).

### Per topic

| topic | after wave a | now | questions after wave a | questions now | change |
| --- | --- | --- | --- | --- | --- |
| vmcore | 1.00 | 1.00 | 18 | 18 | unchanged |
| kernel-log | 0.93 | 0.93 | 72 | 72 | unchanged |
| system-log | 1.00 | 1.00 | 40 | 40 | unchanged |
| process-core | 1.00 | 1.00 | 17 | 17 | unchanged |
| binary-analysis | 1.00 | 1.00 | 10 | 10 | unchanged |
| debug-artifacts | 1.00 | 1.00 | 5 | 5 | unchanged |
| support-bundles | 1.00 | 1.00 | 4 | 4 | unchanged |
| performance | 1.00 | 0.98 | 24 | 42 | -0.02 (one new question misses) |
| live-system | 0.88 | 0.94 | 8 | 16 | +0.06 |

Exact fractions: performance 24/24 before, 41/42 now; live-system 7/8 before,
15/16 now. The only recall change among the 198 older questions is none: their
per-question recall values are identical to the wave a run. What did change is the
ranking below the top 3 for 34 older questions, because the 13 new cards enter the
BM25 corpus and shift scores; no older question moved between hit and miss.

### Per class

| class | after wave a | now | questions after wave a | questions now |
| --- | --- | --- | --- | --- |
| prose | 0.98 | 0.98 | 147 | 172 |
| log | 0.94 | 0.94 | 51 | 52 |
| overall | 0.97 | 0.97 | 198 | 224 |

### Every miss now, with expected and returned ids

| topic | expected | returned | question |
| --- | --- | --- | --- |
| kernel-log | oops-address-to-source-line | pie-address-to-file-offset-in-a-core, kernel-bug-at-line-and-report-fields, x86-general-protection-fault-line-fields | Jan  1 00:00:01 db01 kernel: RIP: 0010:nvme_probe+0x3a/0x120 |
| kernel-log | oops-saved-log-decode-script | strace-output-line-formats, strace-last-syscalls-before-a-crash, oops-address-to-source-line | 2026-11-30T10:11:12.123456+01:00 db01 kernel: Call Trace: |
| kernel-log | segfault-ip-to-library-offset | segfault-line-fields-and-visibility, log-alarming-wording-but-informational, x86-user-trap-lines-ip-sp-error | app[4411]: segfault at 7f12a0001000 ip 7f12b1c3a456 sp 7ffd1c2f3a10 error 4 in libc.so.6[7f12b1be0000+155000] |
| kernel-log | hung-task-blocked-report-lines-decode | nfs-hang-d-state-and-killable-waits, hung-task-knobs-and-live-d-state-evidence, d-state-storage-wait-causes-and-first-evidence | Why does a process in uninterruptible sleep sometimes never produce a hung-task warning at all? |
| kernel-log | oom-kill-log-lines-global-versus-cgroup | log-line-triage-by-context, log-sources-journald-and-rsyslog, log-audit-record-fields | From the kernel log, how do I decide whether the whole machine or only one container ran out of memory? |
| live-system | d-state-storage-wait-causes-and-first-evidence | vmstat-columns-and-first-sample, lsof-and-fuser-find-holders-of-a-file-or-mount, mpstat-and-pidstat-per-cpu-and-per-task | what should I check first when processes are waiting on block I/O |
| performance | sar-read-a-saved-sysstat-data-file | sysstat-collection-restart-marks-and-retention, sar-cpu-run-queue-memory-and-swap-reports, log-auth-lines-are-data | how do I read a sar data file copied from a crashed host |

The first six are the same questions that missed after wave a; the seventh is the
only new miss (a wave b B1 question). Reported, not fixed: no card and no question
was edited.

## Step 5 - STOP condition (acceptance 5)

- Tolerance: the effect of one question is 1 divided by the topic's question count.
- performance: drop 1.00 - 0.98 is exactly 1/42 = 0.0238, the effect of one of its
  42 questions, so the drop is not more than one question's effect. It is also
  below 1/24 = 0.0417, the wave a count.
- live-system, kernel-log and the other six topics: no drop at all (live-system
  and the unchanged topics are equal or higher).
- Overall 0.97 is above 0.8.
- Therefore the STOP condition does not trigger. The lower performance figure comes
  from adding 18 questions of which one misses, not from a regression of an older
  question.

## Step 6 - validation (acceptance 6)

`PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `134 cards, 3 skills:
0 errors, 158 warnings`. The warnings are the token-budget and placeholder warnings
already present in the deck; this task added no card.

## Temporary files

Kept under `/tmp/opencode/E10-Qb/`: `eval-after.txt` (the required eval output),
`index.jsonl` (the required temporary index) and this log. No scratch copy of the
question file was written; the pre-append bytes were held in memory. `deck/index.jsonl`
was not written or touched. The pre-existing `tools/__pycache__` and `scripts/__pycache__`
directories predate this task (latest mtime 15:16, this run started 15:48) and were
left alone; `PYTHONDONTWRITEBYTECODE=1` was set for export and validate. Nothing
committed.

STATUS: DONE
cost: in=31000 out=3500 (estimate)

# E10-Qa questions for the wave a cards (M tier, 2026-12-02)

One lane; questions reviewed with the cards in T072-a; per-topic recall unchanged for existing topics.

## Lane E10-Qa

Lane: E10-Qa. Role: writer. Tier: M.

## Step 1 - draft files checked (acceptance 1)

| file | lines | valid JSON | keys present | expect ids on disk |
| --- | --- | --- | --- | --- |
| /tmp/opencode/A1/Q.jsonl | 8 | yes | yes | yes |
| /tmp/opencode/A2/Q.jsonl | 8 | yes | yes | yes |
| /tmp/opencode/A3/Q.jsonl | 8 | yes | yes | yes |
| /tmp/opencode/A4/Q.jsonl | 8 | yes | yes | yes |

Total 32 lines; every line has `q`, `expect`, `k`, `topic`, `class`. Checked with
a local script against the card filenames under `deck/cards/*/*.md`: every
expected id resolves to a card file. No line reworded; the lines were taken
verbatim from the H-reviewed drafts.

## Step 2 - append (acceptance 2)

- Appended A1, then A2, A3, A4, in that order, to `deck/eval/questions.jsonl`.
- Key order and spacing unchanged: `{"q": ..., "expect": [...], "k": 3, "topic": ..., "class": ...}`,
  the same style as the existing lines.
- 166 existing lines before, 198 after (166 + 32). LF endings, file ends with one newline
  (verified with `wc -l` and `od -c` on the tail, `file` reports "New Line Delimited JSON text data").
- `diff` of the first 166 lines against a copy taken before the append: identical, so no
  existing line was reordered, edited or deleted.
- Every line parses as JSON after the append.

## Step 3 - temporary index and eval run (acceptance 3)

- `PYTHONDONTWRITEBYTECODE=1 python3 tools/export.py --out /tmp/opencode/E10-Qa/index.jsonl`
  -> wrote 121 records (the 121 cards currently on disk, including the 16 new ones).
  The default `deck/index.jsonl` was not written.
- `python3 tools/eval.py --chunks /tmp/opencode/E10-Qa/index.jsonl --questions deck/eval/questions.jsonl --show-misses`
  -> exit 0, output saved to `/tmp/opencode/E10-Qa/eval-after.txt`.

## Step 4 - recall before and after (acceptance 4)

Before figures come from `/tmp/opencode/E10-0b/eval-before.txt` (166 questions, 105 records).
After figures come from `/tmp/opencode/E10-Qa/eval-after.txt` (198 questions, 121 records).
`performance` and `live-system` did not exist before, so they carry no before figure.

### Per topic

| topic | before | after | questions after | verdict |
| --- | --- | --- | --- | --- |
| vmcore | 1.00 | 1.00 | 18 | unchanged |
| kernel-log | 0.93 | 0.93 | 72 | unchanged |
| system-log | 1.00 | 1.00 | 40 | unchanged |
| process-core | 1.00 | 1.00 | 17 | unchanged |
| binary-analysis | 1.00 | 1.00 | 10 | unchanged |
| debug-artifacts | 1.00 | 1.00 | 5 | unchanged |
| support-bundles | 1.00 | 1.00 | 4 | unchanged |
| performance | n/a (new) | 1.00 | 24 | new topic, no earlier recall |
| live-system | n/a (new) | 0.88 | 8 | new topic, no earlier recall |

No existing topic is lower after than before. The overall figure is 0.97 after (0.97 before),
which is above 0.8, so the STOP condition of acceptance 5 does not trigger.

### Per class

| class | before | after | questions after |
| --- | --- | --- | --- |
| prose | 0.98 | 0.98 | 147 |
| log | 0.94 | 0.94 | 51 |
| overall | 0.97 | 0.97 | 198 |

### Misses after (every miss, with expected and returned ids)

| topic | class | expected | returned | question |
| --- | --- | --- | --- | --- |
| kernel-log | log | oops-address-to-source-line | pie-address-to-file-offset-in-a-core, kernel-bug-at-line-and-report-fields, x86-general-protection-fault-line-fields | Jan  1 00:00:01 db01 kernel: RIP: 0010:nvme_probe+0x3a/0x120 |
| kernel-log | log | oops-saved-log-decode-script | strace-output-line-formats, strace-last-syscalls-before-a-crash, oops-address-to-source-line | 2026-11-30T10:11:12.123456+01:00 db01 kernel: Call Trace: |
| kernel-log | log | segfault-ip-to-library-offset | segfault-line-fields-and-visibility, log-alarming-wording-but-informational, x86-user-trap-lines-ip-sp-error | app[4411]: segfault at 7f12a0001000 ip 7f12b1c3a456 sp 7ffd1c2f3a10 error 4 in libc.so.6[7f12b1be0000+155000] |
| kernel-log | prose | hung-task-blocked-report-lines-decode | nfs-hang-d-state-and-killable-waits, hung-task-knobs-and-live-d-state-evidence, d-state-storage-wait-causes-and-first-evidence | Why does a process in uninterruptible sleep sometimes never produce a hung-task warning at all? |
| kernel-log | prose | oom-kill-log-lines-global-versus-cgroup | log-sources-journald-and-rsyslog, log-line-triage-by-context, log-audit-record-fields | From the kernel log, how do I decide whether the whole machine or only one container ran out of memory? |
| live-system | prose | d-state-storage-wait-causes-and-first-evidence | vmstat-columns-and-first-sample, lsof-and-fuser-find-holders-of-a-file-or-mount, mpstat-and-pidstat-per-cpu-and-task | what should I check first when processes are waiting on block I/O |

`performance` has no miss (24 of 24 at recall@3=1.00).

### Note on the kernel-log miss set

The count is unchanged (5 of 72, so 0.93 both sides), but the membership moved:
before, the miss "How do I make the kernel panic on the next hung task so that kdump can
capture it" failed and "Why does a process in uninterruptible sleep sometimes never produce
a hung-task warning at all?" passed; after, that pair swapped, so the hung-task prose question
now misses while the panic-on-hung-task question now hits. The oom prose miss and the three
log-excerpt misses are the same before and after. Reported, not fixed: the card text was
not touched and no question was edited.

## Step 5 - validation (acceptance 6)

`PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py` -> `121 cards, 3 skills: 0 errors, 145 warnings`.
The warnings are the token-budget warnings already present in the deck, none introduced by this task.

## Temporary files

Kept under `/tmp/opencode/E10-Qa/`: `eval-after.txt` (the required eval output), `index.jsonl`
(the required temporary index) and this log. A scratch `questions.before.jsonl` (pre-append
copy used for the diff) was deleted after use. `deck/index.jsonl` was not written or touched.
No `__pycache__` or bytecode left behind (`PYTHONDONTWRITEBYTECODE=1` was set for export and
validate). Nothing committed.

STATUS: DONE
cost: in=26000 out=3000 (estimate)

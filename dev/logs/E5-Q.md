# E5-Q retrieval questions for the E5 cards

Integration of the reviewed drafts in `/tmp/opencode/e5/Q-{A,B,C,D,E}.jsonl` into
`deck/eval/questions.jsonl`, then validation, regeneration and measurement.

## Counts

- Existing questions: 128 -> 166 (+38).
- New questions per lane: A 8, B 8, C 6, D 8, E 8 = 38.
- Cards covered: 19 (kernel-log 15, system-log 2, support-bundles 2), exactly 2 questions each.
- New questions by class: prose 27, log 11 (whole file after: prose 118, log 48).
- Structural checks on the 38 drafts: all lines parse as JSON with keys q, expect, k, topic, class
  in that order; every expect id exists as `deck/cards/<topic>/<id>.md` and its folder equals
  `topic`; k is 3; class is prose or log; no duplicate q inside the drafts or against the
  existing lines; no question reproduces a card title. 0 problems.

## Per-topic recall@3, before and after

| topic | before | after |
| --- | --- | --- |
| vmcore | 1.00 (18 q) | 1.00 (18 q) |
| kernel-log | 0.93 (42 q) | 0.93 (72 q) |
| system-log | 1.00 (36 q) | 1.00 (40 q) |
| process-core | 1.00 (17 q) | 1.00 (17 q) |
| binary-analysis | 1.00 (10 q) | 1.00 (10 q) |
| debug-artifacts | 1.00 (5 q) | 1.00 (5 q) |
| support-bundles | (topic absent) | 1.00 (4 q) |
| overall | 0.98 (128 q) | 0.97 (166 q) |

Per-class after: prose 0.98 (118 q), log 0.94 (48 q). Per-class before was not recorded;
replaying the old 128 questions against the new index gives prose 1.00 (91 q), log 0.92 (37 q).

New questions alone: kernel-log 0.93 (30 q), system-log 1.00 (4 q), support-bundles 1.00 (4 q);
prose 0.93 (27 q), log 1.00 (11 q); overall 0.95.

No topic falls. The overall figure moves 0.98 -> 0.97 only because the denominator grew: two of
the 38 new questions miss, and every old question keeps its previous result. Replaying the old 128
lines against the regenerated index reproduces the baseline exactly (0.98 overall, kernel-log
0.93, all other topics 1.00), so no previously passing old question was displaced by a new card.

## Misses among the new questions

1. q: `How do I make the kernel panic on the next hung task so that kdump can capture it, and what must be ready first?`
   - expected: `hung-task-knobs-and-live-d-state-evidence`
   - retrieved: `kdump-capture-chain`, `kdump-failure-modes`, `crash-triage-first-commands`
   - reason: the question is about the hung-task sysctl, but its nouns (panic, kdump, capture)
     are the vocabulary of three older kdump cards, which outrank the target. The sibling
     question on the same card ("Which setting caps how many hung-task reports appear ...")
     retrieves it at rank 1, so the card is reachable; this is a wording effect, and the
     question was approved as written, so nothing was reworded.
2. q: `From the kernel log, how do I decide whether the whole machine or only one container ran out of memory?`
   - expected: `oom-kill-log-lines-global-versus-cgroup`
   - retrieved: `log-sources-journald-and-rsyslog`, `log-line-triage-by-context`, `log-audit-record-fields`
   - reason: deliberately generic prose with no `oom`, `memcg` or `cgroup` token, so the log-triage
     cards win on the words "kernel log" alone. The sibling pasted-excerpt question for the same
     card retrieves it at rank 1. Report only; no rewording.

## Misses that predate E5 (unchanged, present in the baseline run)

- q: `Jan  1 00:00:01 db01 kernel: RIP: 0010:nvme_probe+0x3a/0x120` -> expected `oops-address-to-source-line`;
  retrieved `pie-address-to-file-offset-in-a-core`, `kernel-bug-at-line-and-report-fields`,
  `x86-general-protection-fault-line-fields`.
- q: `2026-11-30T10:11:12.123456+01:00 db01 kernel: Call Trace:` -> expected `oops-saved-log-decode-script`;
  retrieved `strace-output-line-formats`, `strace-last-syscalls-before-a-crash`, `oops-address-to-source-line`.
- q: `app[4411]: segfault at 7f12a0001000 ip 7f12b1c3a456 sp 7ffd1c2f3a10 error 4 in libc.so.6[7f12b1be0000+155000]`
  -> expected `segfault-ip-to-library-offset`; retrieved `segfault-line-fields-and-visibility`,
  `log-alarming-wording-but-informational`, `x86-user-trap-lines-ip-sp-error`.

These three are the misses the baseline already had. No new card displaced them: replaying the
old 128 questions against the new index still gives 3 misses with the same retrieved ids.

## Label changes to the reviewed drafts

The reviewer-only `(synthetic ...)` note was removed from 7 q texts; no other text was touched.
Removing the note is the only edit; the remaining excerpt text is verbatim.

| file:line | removed label | q before -> after (tail) |
| --- | --- | --- |
| Q-A.jsonl:2 | ` (synthetic excerpt; header text as a cached older kernel prints it)` | `SysRq : Show Blocked State (...)` -> `SysRq : Show Blocked State` |
| Q-A.jsonl:6 | ` (synthetic excerpt)` | `...121 seconds. (...)` -> `...121 seconds.` |
| Q-B.jsonl:2 | ` (synthetic excerpt; CPU, seconds, task and pid are invented)` | `...stuck for 23s! [kworker/3:1:7412]` |
| Q-B.jsonl:4 | ` (synthetic excerpt; counters and numbers are invented)` | ends at `(t=2100 jiffies g=4817 q=4)` |
| Q-B.jsonl:6 | ` (synthetic excerpt; names and numbers are invented)` | ends at `shmem-rss:0kB` |
| Q-C.jsonl:4 | ` (synthetic excerpt; host name and address are invented)` | ends at `not responding, still trying` |
| Q-E.jsonl:4 | ` (synthetic excerpt; number and unit form are invented, the rendered form is not checked)` | `Suppressed 1204 messages from sshd.service` |

The `log` class is what marks these lines as excerpts, so the note was redundant as well as
reviewer-facing.

## Verification run

- `python3 tools/validate.py`: 105 cards, 2 skills, 0 errors, 102 warnings (token-budget
  warnings only, none from this task).
- `python3 tools/export.py`: wrote 105 records to `deck/index.jsonl`.
- `python3 tools/export.py --check`: `105 records OK`.
- `python3 tools/eval.py --fail-under 0.8`: passes, overall 0.97 (see tables above).
- `for f in tools/test_*.py`: test_fixtures 5 OK, test_kmsg 8 OK, test_man 8 OK,
  test_skeleton 10 OK, test_taskcommit 10 OK, test_validate 10 OK.
- `python3 tools/build.py --check`: exit 0, one pre-existing warning (`kernel-hang-analysis` has
  `no references.txt yet`). No diff, so build was not run.
- `deck/index.jsonl` was produced by `tools/export.py` only; not hand-edited.
- Nothing committed.

STATUS: DONE
cost: in=52000 out=4200 (estimate)

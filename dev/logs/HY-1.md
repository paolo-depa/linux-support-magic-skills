# HY-1: skill-map figures refresh + six orphan verify lines deleted

## Part 1: skill-map.md

Measure: the map's own wording says token counts are the `tokens` field of `deck/index.jsonl`, summed over the whole dealt cards. Cards dealt = the non-comment ids in `skills/<name>/references.txt`. All ids exist in the index (no missing card). Only the figure text was changed; prose, verdicts and card lists were not rewritten.

Per-skill "Hand now" line, before -> after (cards, tokens):

- kernel-crash-analysis: 17 cards, 9911 -> 16 cards, 9350 (the card list in the line still names 17 ids; not re-derived)
- kernel-hang-analysis: 10 cards, 6318 -> 10 cards, 6317
- hardware-memory-evidence: 15 cards, 8875 -> 16 cards, 9460
- support-archive-reading: 9 cards, 5457 -> 9 cards, 5446
- performance-measurement: 0 cards, 0 -> 12 cards, 7283 (the verdict and "cards still missing" lines still say blocked/empty; not edited)
- bpftrace-bcc-tracing: 0 cards, 0 -> 5 cards, 3161 (verdict still says blocked; not edited)
- benchmarking: 0 cards, 0 -> 4 cards, 2475 (verdict still says blocked; not edited)
- procfs-sysfs-inspection: 0 cards, 0 -> 4 cards, 2405 (verdict still says blocked; not edited)
- stuck-process-debugging: 5 cards, 3161 -> 9 cards, 5675
- systemd-investigation: 8 cards, 4856 -> 12 cards, 7139
- access-control-forensics: 4 cards, 2456 -> 8 cards, 4759
- package-and-livepatch-forensics: 0 cards, 0 -> 5 cards, 2737 (verdict still says blocked; not edited)
- time-dns-tls: 2 cards, 1283 -> 6 cards, 3624
- vendor-escalation-package: 2 cards, 1176 -> 4 cards, 2293
- network-drop-analysis: 10 cards, 5559 -> 10 cards, 5796
- storage-latency-analysis: 11 cards, 6216 -> 11 cards, 6422
- nfs-analysis: 8 cards, 4228 -> 8 cards, 4547
- ha-cluster-analysis: 7 cards, 3498 -> 7 cards, 3813
- gpu-hpc-fabric: 10 cards, 5834 -> 10 cards, 5832

The five zero-hand lines ("0 cards, 0 tokens. none") now read "N cards, M tokens (figures refreshed by HY-1; card list not re-derived)"; "none" was removed because it was no longer true.

Four entries added, before the existing "Verdict count" line, in the map's heading and bullet format (sections 25 to 28). Each has Trigger (pointer to the skill's SKILL.md description, no new prose), Hand now, "Cards still missing: not checked", and "Verdict: not assessed in this map":

- 25 `debug-artifact-building`: 15 cards, 9064 tokens
- 26 `kernel-oops-triage`: 10 cards, 6224 tokens
- 27 `user-core-analysis`: 21 cards, 12949 tokens (E-1 logged 20 cards, 12347 at its build time; the manifest now lists 21 ids, and `kernel-oops-triage` and `user-core-analysis` show uncommitted edits from other lanes in git status, so the figure reflects the working tree now)
- 28 `binary-reverse-engineering`: 13 cards, 7974 tokens (matches E-2)

Not changed, flagged for the human:
- The "Verdict count ... (total 23)" line now sits after 27 entries.
- `log-triage` is a skill in `skills/` with 18 cards, 11111 tokens, and no entry in the map. It is not one of the four named in the task, so it was not added.
- Verdict and "cards still missing" lines of the five skills that now have hands are stale.

Scratch helper scripts used for the sums and the edit were in /tmp/opencode and are removed (see Leftovers).

## Part 2: verify orphans

- The six "orphan lines" are six result files, not lines in a text baseline. `verify --all` prints one `PROBLEM` line per result file. The N19 handoff (dev/logs/N19-handoff-1.md, line 11) identifies them as the six orphaned result files of the pre-split all-family grep row; the N25 handoff lists them as open with the human's choice DELETE.
- Tool: `tools/lab verify --all` (cmd_verify / verify_result in tools/lab). Baseline: `dev/lab/results/*.json` (`lib.LAB_RESULTS`). A result is a PROBLEM when no Commands row of its card has its fingerprint (the row changed or is gone).
- Deleted (verbatim filenames; each reported "no Commands row of x86-64-syscall-registers-at-a-crash has this fingerprint (the row changed or is gone)"):
  1. dev/lab/results/20261215-0e26df3c.json
  2. dev/lab/results/20261215-0f62210f.json
  3. dev/lab/results/20261215-2914d83f.json
  4. dev/lab/results/20261215-4519700c.json
  5. dev/lab/results/20261215-513b9b70.json
  6. dev/lab/results/20261215-fc704fe4.json
- Before the delete, the summary was: `--- lab verify: 579 result(s), 6 problem(s)` (exit 1). Before the delete, the six ids were not referenced by any card, skill or deck file; they appear only in gitignored dev/cache/lab session and report files, which were left alone.
- Deletion done with `rm` (no git write). The six files are tracked, so the deletion shows in `git status` as `D` for the later commit lane.
- After the delete: `--- lab verify: 573 result(s), 0 problem(s)` (exit 0). Zero `PROBLEM` lines. The stand-in notes printed by verify are unchanged in kind (informational, not problems).
- No test encoded the six files or the 579 count: `tools/test_lab.py` and `tools/test_validate.py` use temporary results directories. No test was edited.

## Checks

- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`
- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1156 tests in 53.470s` / `OK`
- `python3 -B tools/lab verify --all` before: `579 result(s), 6 problem(s)`; after: `573 result(s), 0 problem(s)`

## Leftovers

- Removed scratch under /tmp/opencode: hy_sum.py, hy_edit.py, hy_log.txt, hy_verify_before.txt, hy_verify_after.txt, hy_suite.txt (created by this lane).
- No `__pycache__` or `*.pyc` created by this lane (all python run with -B or PYTHONDONTWRITEBYTECODE=1).
- Git write commands: none.

STATUS: DONE
cost: in=260000 out=20000 (estimate)

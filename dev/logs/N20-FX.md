# N20-FX: N20 review fixes (three log corrections per N20-R)

Files changed: dev/logs/N20-Q.md, dev/logs/N20-F.md

Lane N20-FX, tier M. The fresh review `dev/logs/N20-R.md` returned `VERDICT: fixed` with exactly three defects, all in the wording of two lane logs. The tool (`tools/eval.py`), its tests and the question set (`deck/eval/questions.jsonl`) are sound and were not touched. Each corrected figure below was re-derived here before it was written; none was copied from the review.

## Fixes

### Defect 1: N20-Q below-1.00 count (`dev/logs/N20-Q.md`, section "Final eval", item c)

Before: "20 questions, 7 of them pre-existing and untouched, 13 changed or added by this lane".
After: "19 questions, 7 of them pre-existing and untouched and 12 changed or added by this lane (1 extended at line 40 and 11 of the 20 new questions at 380 to 399)".

Verification: counted the 19 rows of the log's own below-1.00 table with `awk` + `grep -c '^| [0-9]'`. The origin column splits 7 `pre-existing` (8, 9, 48, 133, 141, 198, 199), 1 `extended` (40) and 11 `new` (380, 381, 382, 385, 388, 389, 390, 391, 392, 394, 395): 19 = 7 + 1 + 11. The table and the review agree, so the summary sentence was wrong and only it changed.

### Defect 2: N20-Q 27 proposals, present by card versus by wording

Before: "**27 of 27 rows present, 0 missing, nothing added in step 1**", which reads as if the proposed wordings worked.
After: "**27 of 27 proposals are present by card mapping, 0 missing**" plus the verbatim re-probe: "**26 of 29 expected ids in the top 3 (0.90)**, against 25 of 29 (0.86) on Dec 1", with the three remaining misses named as open A3 gaps (not approved in this run): the `log-journalctl-filter-flags` wording, the clock-jump pasted lines (`log-clock-jumps-and-time-source`) and the segfault line with the library offset (`segfault-ip-to-library-offset`). Journal persistence now hits.

Verification: transcribed the 27 question texts and expected ids from `dev/log-eval-report.md` section 1 "Proposed questions" (the `\n` markers written as real line breaks, 29 expected ids because two rows name two cards) into a temporary JSONL with `k=3` and a valid `topic` per row, then ran `python3 -B tools/eval.py --questions /tmp/opencode/n20fx-prop.jsonl --chunks deck/index.jsonl --show-misses`. Run result: exit 0, 27 questions, 212 records, `overall 0.90` over 29 expected ids. 24 questions scored 1.00, two scored 0/1 and one scored 1/2, so 26 of 29 ids: the misses are exactly `log-journalctl-filter-flags` (top 3 was three unrelated cards), `log-clock-jumps-and-time-source` (top 3 was link-state, NIC statistics and boot targets) and `segfault-ip-to-library-offset` (the sibling `segfault-line-fields-and-visibility` hit, rank 1). `log-journal-persistence-check` was retrieved at rank 3. 26 of 29 matches the review.

### Defect 3: N20-F Dec 1 comparison (`dev/logs/N20-F.md`, "Per-fixture summary")

Before: "the mean is 0.55; the Dec 1 probe measured 0.60 for the same shape of test, so the two agree within the noise" - a mean of per-fixture means compared against a slot figure.
After: "the like-for-like figure is 28 of 50 expected-id slots in the top 3 (0.56), against 30 of 50 (0.60) on the Dec 1 probe, with the index at 212 cards now and 60 then", and the 0.55 mean is marked as a different quantity, not used for the comparison.

Verification, two ways. From the `python3 -B tools/eval.py --fixtures` output plus each fixture's `expect.json`: hits = `len(cards) - len(miss)` summed over the 21 fixtures, cross-checked against the printed `recall@3` (every fixture agreed within 0.01). Per fixture (hits/cards): clock-jump-backwards 0/2, inject-ext4-command 1/2, inject-pagefault-line 1/2, kernel-bug-invalid-opcode 1/2, multi-conntrack-auth 3/3, multi-ext4-readonly 2/3, multi-gpf-link 2/3, multi-nvme-reset 2/3, multi-scsi-hung 1/3, netdev-watchdog-queue 1/2, pagefault-kernel 2/3, segfault-repeated 1/3, segfault-single 2/2, service-restart-loop 2/2, sshd-auth-failures 2/3, storage-device-offline 2/2, noise-clean-shutdown 0/2, noise-daily-jobs 0/2, noise-disk-probe 0/2, noise-link-ready 1/2, noise-routine-logins 2/2. Total **28 of 50 (0.56)**. Independently, a script ranking each fixture's `log.txt` with `BM25`/`FIXTURE_K=3` from `tools/eval.py` gave the same 28 of 50 (0.56). The Dec 1 figure 30 of 50 (0.60) is the report's own probe 1, and its 60 records against today's 212 are confirmed by the eval header.

## Verification

a. `git status --short`: ` M deck/eval/questions.jsonl`, ` M tools/eval.py`, ` M tools/test_eval_export.py`, and untracked `dev/log-eval-levela-rejudgement-1.md`, `dev/logs/N20-0.md`, `dev/logs/N20-F.md`, `dev/logs/N20-Q.md`, `dev/logs/N20-R.md`, `dev/logs/N20-FX.md` (this log). Nothing else. The three modified files are other lanes' work and were not touched by me.
b. `git diff --stat` shows only the other lanes' three files (`deck/eval/questions.jsonl`, `tools/eval.py`, `tools/test_eval_export.py`). The two logs I corrected are untracked, so no `git diff` view of them exists; `git status` lists them as `??` before and after my edits. I changed no code, so the full suite was not run.
c. Temporary files `/tmp/opencode/n20fx_props.py`, `/tmp/opencode/n20fx-prop.jsonl`, `/tmp/opencode/n20fx_slots.py` and `/tmp/opencode/n20fx-fx.txt` are deleted; every command ran with `python3 -B` and `PYTHONDONTWRITEBYTECODE=1`, and `find` shows no `__pycache__` in the tree.

Deviation: the task expected `git diff --stat` to show the two corrected logs; they are untracked files of the batch, so item (b) reports their state through `git status` instead. No figure differed from the review's.

STATUS: DONE
cost: in=48000 out=7500 (estimate)

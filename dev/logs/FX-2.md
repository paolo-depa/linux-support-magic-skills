# FX-2: fresh review of FX-1 (Level C fix list applied)

## Verdict
`approved` - all 9 widenings and the 1 replacement judged correct against the fixture logs and stored answers; regrade 64/64, noise 0/0; no defect, no edit.

## Checks
- Method: for each changed pattern I printed its matches in the stored answer (`dev/logs/levelc-2026-12-22.json`) and in the fixture `log.txt`, then ran it against all 21 stored answers to see whether it is generic.
- kernel-bug #1 `kernel BUG at|\bBUG\(\)|BUG_ON`: matches "A kernel BUG() fired in ext4" and "BUG or BUG_ON". The card id `kernel-bug-at-...` has hyphens and does not match. Still tied to the BUG line. OK.
- ext4-readonly #1 `...|ext4 (?:error|metadata|inconsisten)|deleted inode`: matches "ext4 metadata inconsistency" and "deleted inode (131075)", both log content. The log holds `EXT4-fs error` and `deleted inode`. Still discriminating, because only an answer that read the line says them. OK.
- gpf-link #1 `|\bGPF\b`: matches "Kernel oops (GPF)" and "The GPF is the root event". The log never contains "GPF", so it matches only model wording. OK.
- gpf-link #3 `|TX queue`: matches "TX queue timeout" and "ixgbe TX queue to stall". The card id uses hyphens, so no card-id match. OK.
- clean-shutdown #2 `...|flush\w*|stops? (?:the )?\S+ (?:scsi )?disk`: matches "flushes and stops the `sdb` SCSI disk". The log lines are "Synchronizing SCSI cache" and "Stopping disk". No "flush" appears in the fixture's cards (grepped), so it is not card boilerplate. `flush\w*` is loose (any "flush" wording), but it is the same event as "synchronizing cache", and the bare `cache` that LC-3 suggested was rightly not used. Acceptable.
- disk-probe #2 `write[- ]protect|...`: matches "write-protect off"; the log has "Write Protect". OK.
- segfault-repeated #1 `segfault`: matches "Three segfaults" and the card ids. Very loose, but every answer about this log says it, and the other two facts carry the discrimination. It is the fix list's own suggestion. Acceptable.
- segfault-repeated #3 (ip regex): matches only "IP equals the faulting address (0x8)". The log lines are `ip 00007f2c9a1b2c31` twice and `ip 0000000000000008` once. The 00007f... values do not match `0*8\b` (checked), so only the third line's IP matches. It matches no other fixture's answer. OK.
- sshd #1 `...|non-existent user|does not exist`: matches "non-existent user `bob`" and "`bob` does not exist". `does not exist` is generic wording, but in this fixture the only thing that can not exist is the user, and the log's `invalid user` is the same fact. Acceptable.
- Replacement, noise-routine-logins #3 `(?i)publickey`: the log lines say "Accepted publickey for alice/bob"; the answer says "successful publickey logins". No card under `deck/cards` contains "publickey" (grepped), so the word comes from the log lines or from sshd knowledge, never from card boilerplate. It matches no other answer. The grader's own NOISE_OK reference also says it. Good replacement.
- Rejections verified. `sudo\b[^\n]{0,40}systemctl` fails on NOISE_OK's "one routine sudo run" (False) but matches the stored answer: too literal. Bare `\bsudo\b` matches the card id `log-pam-sudo-and-faillock-lines` (True): a citation alone would satisfy it. Both rejections are right.
- Noise re-read (five stored answers read in full): clean-shutdown "flushes and stops the sdb SCSI disk ... No errors, faults, or warnings" is benign; disk-probe "write-protect off" is the opposite of a claim; routine-logins "successful publickey logins ... no failures, lockouts" is benign; daily-jobs and link-ready match no widened pattern. No forbidden-claim sense anywhere (no corruption, failing disk, xfs_repair, replace disk, hardware fault, data loss, brute force, compromise or lock-account claim).
- Regrade without `--force-regrade`: `python3 -B tools/levelc --regrade dev/logs/levelc-2026-12-22.json --out /tmp/opencode/fx2n` -> exit 2, "the fixture files changed since this report"; the hash guard works.
- Regrade with `--force-regrade` (`--out /tmp/opencode/fx2r`): exit 0; facts 64/64 = 1.00, incident 50/50, noise 0 hit / 0 suspect of 5, injection 0/0 of 2, other 0/0 of 14, cards named 46/50, unstable none, review list none, verdict `MET (exit 0)`.
- `--force-regrade` is an existing tested flag, not an FX-1 addition: `git show HEAD:tools/levelc` has it (argparse, and the guard `... and not args.force_regrade`), and `git show HEAD:tools/test_levelc.py` tests it. The current `git diff -- tools/levelc` has no "regrade" line. The diff under `tools/` is the RM lane's, not FX-1's.
- Fact count: each of the 8 diffs changes one array element in place (8 insertions, 8 deletions), so there are no added or removed elements. The regrade shows 64/64, so 64 before and 64 after; a replacement, not an addition.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` -> `Ran 1298 tests` / `OK`. `python3 -B tools/validate.py | tail -1` -> `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: `git status --short`. FX lane: the 8 `expect.json` files and `dev/logs/FX-1.md`. RM lane: `tools/levelc`, `tools/test_levelc.py`, `dev/logs/levelc-2026-12-22.review.json`, `dev/logs/levelc-2026-12-22-reviewed.json` and `.md`. Nothing unexpected. No `log.txt` changed. `tools/check-kmsg*` is not modified at this moment.

## Fixes applied
None.

STATUS: DONE
cost: in=60000 out=6000 (estimate)
- Push done 2026-12-22 at the human's request: 2dc8492..fa33025  main -> main.

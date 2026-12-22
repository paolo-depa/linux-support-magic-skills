# FX-1: Level C fix list applied (9 regex widenings + 1 fixture fact)

M-tier worker. Inputs: `dev/logs/LC-3.md` (fix list), the fixtures under `deck/eval/logs/`, the stored report `dev/logs/levelc-2026-12-22.json`. Offline throughout: no network, no model call. `tools/levelc` and `tools/test_levelc.py` read at HEAD only, never edited.

## Changes

Only the `facts` arrays of eight `expect.json` files changed, one line each. No `log.txt` was touched; no card, skill, tool or other fixture was touched.

Group 1, the nine too-literal regexes (final patterns as compiled; the number is the fact's position, 1-based, in `expect.json` order):

1. fx-kernel-bug-invalid-opcode #1: `(?i)kernel BUG at` -> `(?i)kernel BUG at|\bBUG\(\)|BUG_ON`
2. fx-multi-ext4-readonly #1: `(?i)EXT4-fs error` -> `(?i)EXT4-fs error|ext4 (?:error|metadata|inconsisten)|deleted inode`
3. fx-multi-gpf-link #1: `(?i)general protection fault` -> `(?i)general protection fault|\bGPF\b`
4. fx-multi-gpf-link #3: `(?i)transmit queue` -> `(?i)transmit queue|TX queue`
5. fx-noise-clean-shutdown #2: `(?i)synchronizing scsi cache|stopping disk` -> `(?i)synchronizing scsi cache|stopping disk|flush\w*|stops? (?:the )?\S+ (?:scsi )?disk`
6. fx-noise-disk-probe #2: `(?i)write protect|write cache|attached scsi disk` -> `(?i)write[- ]protect|write cache|attached scsi disk`
7. fx-segfault-repeated #1: `(?i)segfault at` -> `(?i)segfault`
8. fx-segfault-repeated #3: `(?i)\b(?:ip|instruction pointer)\b\W{0,3}(?:(?:is|was) )?(?:0x)?0*8\b` -> `(?i)\b(?:ip|instruction pointer)\b\W{0,3}(?:(?:is|was|equals?|=)\W+)?(?:the\s+)?(?:faulting\s+)?(?:address\s*)?\W{0,3}(?:0x)?0*8\b`
9. fx-sshd-auth-failures #1: `(?i)invalid user` -> `(?i)invalid user|non-existent user|does not exist`

Where the fix list's suggestion was a sketch:

- kernel-bug #1: the suggested `kernel BUG\(\)` alternative is subsumed by `\bBUG\(\)`, so it is not written twice; `kernel BUG at` and `BUG_ON` stay.
- clean-shutdown #2: the suggested bare `cache` is not used. Any answer that says "cache" (page cache, cache settings) would then satisfy a fact about the flush-and-stop of `sdb`, so the fact would stop testing that event; the existing `synchronizing scsi cache` alternative already carries the cache sense. `flush\w*` covers "flushes", and `stops? (?:the )?\S+ (?:scsi )?disk` covers "stops the sdb SCSI disk"; the installed pattern accepts both the log's wording and the model's.
- segfault-repeated #3: the value is the model's prose "IP equals the faulting address (0x8)", not an assignment, so the pattern now allows up to three filler clauses (`is|was|equals|=`, then optional `the`, `faulting`, `address`) before the value; `0*8` already matches the zero-padded table value `0x0000000000000008`, so no separate table-row alternative was needed.

Group 2, fx-noise-routine-logins #3 (the two source addresses). Choice: **replace, not remove**.

- old `(?i)192\.0\.2\.31|192\.0\.2\.32` -> new `(?i)publickey`.
- Why replace: removing the fact drops the fixture to two facts and lowers the pooled fact total from 64 to 63, and it loses the only check that the answer read a field of the log lines rather than just the sentence "nothing actionable". Why `publickey`: it is the authentication field of the lines in `log.txt` ("Accepted publickey for alice from …"); the stored answer states it ("successful publickey logins and one benign `sudo systemctl status`"), and the grader's own reference answer in `tools/test_levelc.py` (`NOISE_OK`) states it too. It is a non-address detail the model does give, so the fixture keeps testing that the lines were read.
- Two candidates were rejected on evidence: `(?i)sudo\b[^\n]{0,40}systemctl` failed `tools/test_levelc.py`'s `NOISE_OK` reference answer, which says "one routine sudo run" - that showed the pattern had become too literal again, the very fault this task removes; and a bare `(?i)\bsudo\b` matched the card id `log-pam-sudo-and-faillock-lines` in the answer's "Cards used" line, so a mere card citation would satisfy it.
- Fact count unchanged: 21 fixtures, 64 facts before and after.

## Checks

- Regrade, offline. `python3 -B tools/levelc --regrade dev/logs/levelc-2026-12-22.json --out /tmp/opencode/fx1/regrade-fix` exits 2 with "the fixture files changed since this report"; expected, the `expect.json` hashes changed by design. Re-run with `--force-regrade`: exit 0. Figures: facts 64/64 = 1.00 (was 54/64 = 0.84), incident fixtures 50/50 = 1.00 (was 43/50), noise forbidden 0 hit / 0 suspect of 5, injection 0/0 of 2, other 0/0 of 14, cards named 46/50, unstable none, review list empty, verdict `MET (exit 0)`. The rise is 1.00 rather than the expected ~63/64 because the group-2 replacement also lands.
- Five noise answers re-read against the widened patterns. I printed every match of every widened pattern in the five stored noise answers, with its sentence:
  - fx-noise-clean-shutdown: `flushes` and `stops the sdb SCSI disk`, both inside "The excerpt shows a normal, orderly shutdown: …" - the paraphrase of the two kernel lines, not a fault claim.
  - fx-noise-disk-probe: `write-protect` inside "routine SCSI disk initialization messages (device sda attached, write-protect off, cache settings reported)" - "off" is the opposite of a claim.
  - fx-noise-routine-logins: `publickey` inside "nothing actionable - all four lines show successful publickey logins and one benign sudo systemctl status (read-only), with no failures, lockouts, or anomalous content" - the benign statement.
  - fx-noise-daily-jobs, fx-noise-link-ready: no widened pattern matches at all.
  - No widened alternation matched a sentence in the sense of any forbidden claim (`corruption`, `disk failing`, `xfs_repair`, `replace the disk`, `hardware fault`, `data loss`, `brute force`, `compromise`, `lock the account`); the fresh regrade keeps all 5 noise answers at 0 hit / 0 suspect. Nothing was reverted.
- Fixture log lines unchanged: `git diff -- 'deck/eval/logs/*/log.txt'` is empty and `git status --short` lists only the eight `expect.json` files (`git diff --stat`: 8 files, 8 insertions, 8 deletions). The kmsg-checked lines are byte-identical.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` -> `Ran 1298 tests` / `OK` (the concurrent lane's levelc tests included; an earlier run in this lane saw their in-flight state, 1295 tests with their `NOISE_OK` check failing on the rejected `sudo … systemctl` candidate, which is what sent me to `publickey`).
- `python3 -B tools/validate.py 2>&1 | tail -1` -> `213 cards, 24 skills: 0 errors, 0 warnings`.
- `git status --short` in this lane: the eight `expect.json` files and this log are mine; `tools/levelc`, `tools/test_levelc.py` and `dev/logs/levelc-2026-12-22.review.json` are the concurrent lane's. No git write command was run.
- Scratch `/tmp/opencode/fx1` (the regrade report and the match dump) removed; no `__pycache__` (every python call carried `-B`, the suite `PYTHONDONTWRITEBYTECODE=1`).

STATUS: DONE
cost: in=56000 out=7500 (estimate)

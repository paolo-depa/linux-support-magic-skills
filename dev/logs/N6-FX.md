# N6-FX: apply the N6-RV fix (revert x86-page-fault card, close the kl lane log)

Lane N6-FX, role editor, tier M.

Files changed: deck/cards/kernel-log/x86-page-fault-error-code-decode.md (restored to HEAD),
dev/logs/N6-W1-kl.md, dev/logs/N6-FX.md (this log).

## Fix 1: revert the rejected card

`dev/logs/N6-RV.md` rejected lane N6-W1-kl on one row: `x86-page-fault-error-code-decode`
row 1 has the operand `<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h`, a literal repository path
below a placeholder, so the path is the claim and the row stays `unverified` (decision 15,
brief section 4; precedent: the N5-R Module.symvers rows). The N6-D guard missed it because
the token starts with `<`, not `/`. The review's fix instruction is a plain file revert.

Before the edit, `git diff HEAD -- deck/cards/kernel-log/x86-page-fault-error-code-decode.md`
showed exactly the two expected lines: the row 1 cell `unverified` -> `man` and the
front-matter `verified:` `unverified` -> `man`.

Ran `git checkout HEAD -- deck/cards/kernel-log/x86-page-fault-error-code-decode.md`.
Check: `git diff HEAD -- deck/cards/kernel-log/x86-page-fault-error-code-decode.md` prints
nothing; `git diff --stat HEAD -- deck/cards/kernel-log/` now lists 5 cards (7 lines), the
other five kl flips only.

## Check 2: whole-deck diff after the revert

`git diff HEAD -- deck/cards/` (read with anchored greps):

- 28 files, 66 removed and 66 added lines; no other content change.
- 58 removed rows ending `| unverified |` matched by 58 added rows ending `| man |`:
  binary-analysis 16, support-bundles 16, system-log 9, kernel-log 5, packages 6,
  process-core 4, vmcore 2.
- 8 `verified: unverified` -> `verified: man` lines: binary-analysis 3, kernel-log 2,
  process-core 2, vmcore 1.
- No `lab` cell, no `lab_record` and no `man` -> `unverified` line in the diff.

So the batch stands at the 58 flips and 8 verified flips that N6-RV left after its reject.

## Fix 3: closing note in the kl lane log

Appended `## Closing note: N6-RV reject applied (N6-FX)` to `dev/logs/N6-W1-kl.md`, above the
`STATUS:` and `cost:` lines: records the reject reason, the revert command, the effect on that
log's deviation 1 (three `verified:` lines down to two), and the post-revert whole-deck counts.
Check: `grep -n 'Closing note' dev/logs/N6-W1-kl.md` -> line 85; the file still ends with one
`STATUS: DONE` and one cost line.

## Validator

`python3 tools/validate.py --cards-dir deck/cards` -> `212 cards, 0 skills: 0 errors, 2 warnings`,
the two pre-existing CONFIRM WITH HUMAN heuristics
(`debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md`,
`live-system/stuck-process-first-split-by-state-letter-and-syscall.md`).

Full-tree `python3 tools/validate.py`: 23 errors, 2 warnings. All 23 are generated-artifact
staleness (22 `skills/*/references/*.md differs from its source card` plus
`deck/index.jsonl: out of date`), caused by the other lanes' flips; `skills/log-triage/references/x86-page-fault-error-code-decode.md`
already matches the reverted card, so the revert adds no reference error. `tools/build.py` and
`tools/export.py` write outside this lane's may-change set; per N6-0 they belong to N6-Z.

## Not mine

Other modified paths in `git status --short` are the other lanes' card folders, `tools/check-man`,
`tools/test_check_man_out.py`, the other `dev/logs/` entries and the man-check report; untouched here.

Result: card reverted to HEAD, kl lane log closed, cards-only validator 0 errors and 2 warnings.
STATUS: DONE
cost: in=38000 out=3000 (estimate)

# N6-W1-kl: retag topic kernel-log with check-man --apply

Lane N6-W1-kl, role editor, tier M.

## Files changed

- `deck/cards/kernel-log/`: 6 cards, one Commands-table tag cell each,
  `unverified` -> `man`; plus 3 card-level `verified:` values that
  `write_cards` recomputed to `man`.
- `dev/logs/N6-W1-kl.md`: this log.

## Command

`python3 tools/check-man --apply --topic kernel-log --out /tmp/opencode/N6/kl-apply`
exited 0 and printed `applied 6 card change(s)` with the 6 lines below. The
`--out` prefix kept the default report `/tmp/opencode/man-check/man-check-2026-12-14.{json,md}`,
which existed before this run, untouched; nothing in the repository points at
the lane report.

No container ran and no image was pulled: `podman image exists` is true for
`almalinux:10`, `debian:13`, `registry.suse.com/bci/bci-base:15.6`,
`registry.suse.com/bci/bci-base:15.7` and `opensuse/leap:16.0`, and every tool
the topic needs is already cached under `dev/cache/man-check/`, so
`collect_image` returned before its `podman run`.

## Flips applied and checked

| Card | Row | Command | Check |
| - | - | - | - |
| kernel-taint-flags-decode | 3 | `sh <CHKTAINT>` | git diff shows the one cell flip |
| nfsv4-grace-period-stale-clientid-and-state-recovery | 1 | `dmesg -T` | same |
| nvidia-xid-lines-paraphrased-per-code | 1 | `grep "NVRM: Xid" <LOGFILE>` | same |
| segfault-ip-to-library-offset | 3 | `addr2line -f -e <LIB> <LIBADDR>` | same |
| sysrq-dump-blocked-tasks-and-cpu-backtraces | 5 | `dmesg` | same |
| x86-page-fault-error-code-decode | 1 | `grep -n "X86_PF_" <KERNEL_SRC>/arch/x86/include/asm/trap_pf.h` | same |

Row numbers were counted over data rows of `## Commands` (family header and
separator skipped), which matches the `row` field of the report records.

A script compared the 6 `topic == "kernel-log"` entries of
`/tmp/opencode/N6/flips-59.json` with the added `+` lines of
`git diff -U0 -- deck/cards/kernel-log`: 6 fixture rows matched, 6/6, and the
added tag lines number 6, so no row outside the fixture flipped.
`git diff --numstat` shows 1/1 line for three cards and 2/2 for three cards;
no other text changed. No `lab` row and no `lab_record` was touched.

## Deviations from the acceptance line

1. Three `verified:` lines changed as well (`unverified` -> `man`) in the
   nfsv4, nvidia-xid and x86-page-fault cards, so the diff is 9 changed lines
   in 6 files, not 6. The fixture lists row flips only, but `write_cards`
   always rewrites the card-level field to the lowest tag used, and
   `dev/card-spec.md` (line 41, error list line 82) plus `tools/validate.py`
   line 441 make a stale `verified: unverified` an error. Reverting those three
   lines by hand would add three validator errors, so I kept the tool output.
   The parallel lanes' diffs show the same pattern.
2. `python3 tools/validate.py`, run right after the apply: 24 errors, 2 warnings; 212 cards, 20 skills.
   All 24 errors are generated-artifact staleness: 23
   `skills/*/references/*.md differs from its source card` and
   `deck/index.jsonl: out of date`. Five of the 23 are references to cards
   flipped in this topic (`kernel-taint-flags-decode`, `nvidia-xid-lines-paraphrased-per-code`,
   `sysrq-dump-blocked-tasks-and-cpu-backtraces`, `x86-page-fault-error-code-decode`,
   `nfsv4-grace-period-stale-clientid-and-state-recovery`); the rest belong to
   the other lanes. There is no content error anywhere in `deck/cards`. The
   two warnings are the pre-existing CONFIRM WITH HUMAN heuristics
   (`debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md`,
   `live-system/stuck-process-first-split-by-state-letter-and-syscall.md`).
   Reaching 0 errors needs `tools/build.py` and `tools/export.py`, which write
   `skills/` and `deck/index.jsonl`, outside this lane's may-change set and
   mid-run for the other lanes; N6-0 assigns generated artifacts to N6-Z.
3. Other modified paths in `git status --short` are not mine: the card folders of
   the other topics (`binary-analysis`, `packages`, `process-core`, `support-bundles`,
   `system-log`, `vmcore`), `tools/check-man`, `tools/test_check_man_out.py`,
   `dev/logs/N6-0.md`, `N6-D.md`, `N6-R.md`, the other `N6-W1-*` logs and
   `dev/logs/man-check-n6-2026-12-14.{json,md}`.

## Note for the reviewer

The x86-page-fault row 1 command names a source path through the placeholder
`<KERNEL_SRC>`; `names_path_or_script` only flags tokens that start with `/`,
so the row flipped to `man` although `dev/worker-brief.md` section 4 keeps path
rows `unverified`. The fixture lists the row as a flip and the acceptance asks
for it, so I applied it; demoting it is the reviewer's call.

## Closing note: N6-RV reject applied (N6-FX)

`dev/logs/N6-RV.md` rejected this lane on the x86-page-fault row: the operand is a
literal repository path below the placeholder (`<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h`),
so the path is the claim and the row must stay `unverified` (decision 15, brief section 4;
the N6-D guard missed it because the token starts with `<`). This answers the reviewer
question left in the note above: demote, not keep.

N6-FX ran `git checkout HEAD -- deck/cards/kernel-log/x86-page-fault-error-code-decode.md`,
so that card is byte-identical to HEAD again: no tag cell and no `verified:` line changed.
The lane's deviation 1 shrinks accordingly: the three `verified:` lines become two
(nfsv4, nvidia-xid), because the x86-page-fault card has one Commands row and its
card-level value returns to `unverified` with the row.

Whole-deck check after the revert (`git diff HEAD -- deck/cards/`): 28 files, 66 removed and
66 added lines, all of them 58 tag cells `unverified` -> `man` (binary-analysis 16,
support-bundles 16, system-log 9, kernel-log 5, packages 6, process-core 4, vmcore 2)
plus 8 `verified:` lines `unverified` -> `man` (binary-analysis 3, kernel-log 2,
process-core 2, vmcore 1); nothing else. `python3 tools/validate.py --cards-dir deck/cards`:
212 cards, 0 errors, 2 warnings (the two pre-existing CONFIRM WITH HUMAN heuristics).

STATUS: DONE
cost: in=52000 out=4200 (estimate)

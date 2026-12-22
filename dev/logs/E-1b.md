# E-1 (lane E1): entry 5 closed (ldd/valgrind/ASan stay risk: intrusive, human decision)

Human answered option A of `dev/logs/RB-1.md`: keep `risk: intrusive` with a `CONFIRM WITH HUMAN` line for the three reproducer cards. No card edits (none were needed: the tree already matched). One tracked file changed, `dev/decisions.md`, in its two places.

## Path note (why this log is `E-1b.md`)

The task named `dev/logs/E-1.md`, but that path is already a **tracked, committed** log of a different task (`E-1: new skill user-core-analysis (T091)`, commit 0c00014, epic E). Writing this lane's log there would delete a historical record, which `AGENTS.md` Integrity forbids. I first wrote it there, saw `git status` report ` M dev/logs/E-1.md`, restored that file (`git checkout -- dev/logs/E-1.md`, now byte-identical to HEAD and absent from `git status`), and wrote this log instead under the repository's existing collision convention (`dev/logs/K-1b.md`, `K-2b.md`). The orchestrator may rename this file; no content depends on the name.

## Changes

`dev/decisions.md`, entry 5 Status line (RB-1's recorded wording for answer A, date 2026-12-22).

Before:
`   - Status: open; triaged in RB-1 (2026-12-21): the tree already follows the recommendation (the `ldd`, `valgrind` and ASan cards are `risk: intrusive`, each with a `CONFIRM WITH HUMAN` line, `strace` the same), so no card edit is pending; the risk class itself is the human's call, see dev/logs/RB-1.md.`

After:
`   - Status: answered 2026-12-22: keep intrusive with a CONFIRM WITH HUMAN line for ldd, valgrind and ASan reproducer runs (the cards already follow it).`

Open-now bullet deleted (verbatim):
`- entry 5: Risk level of `ldd`, `valgrind` and ASan reproducer runs: intrusive or disruptive.`

Everything else in `dev/decisions.md` byte-identical.

## Verified before-states of the three cards (read only, not edited)

- `deck/cards/binary-analysis/shared-library-needs-without-running-the-binary.md`: line 12 `verified: man`; line 13 `risk: intrusive`; line 32 `CONFIRM WITH HUMAN: ldd may execute the program it is given; use it only on binaries you trust.`
- `deck/cards/process-core/valgrind-memcheck-report-decode.md`: line 12 `verified: lab`; line 13 `risk: intrusive`; line 36 `CONFIRM WITH HUMAN: this runs `<BIN>` with its own inputs and side effects; never a customer binary on a production host.`
- `deck/cards/process-core/asan-report-decode.md`: line 12 `verified: unverified`; line 13 `risk: intrusive`; line 36 `CONFIRM WITH HUMAN: this builds and runs `<SRC>` with its own side effects; never a customer binary on a production host.`

All three are `risk: intrusive` and each carries a `CONFIRM WITH HUMAN` line, so the closing wording is true.

## Checks

- `git diff --stat`: my part is `dev/decisions.md | 3 +--`, 1 insertion and 2 deletions (one Status line swapped, one Open-now bullet removed). The other entries in `git diff --stat` / `git status --short` are the concurrent lanes' known paths (`tools/check-kmsg*`, `tools/check-man*`, `deck/cards/debug-artifacts/`, `deck/index.jsonl`, two `skills/*/references/` copies of the debuginfo card, `dev/logs/K-1b.md`, `K-2b.md`, `M-1.md`, `levelc-2026-12-22.*`), not touched by this lane.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `dev/logs/E-1.md`: restored to HEAD, no diff, gone from `git status`.
- No `tools/__pycache__` after the run.

STATUS: DONE
cost: in=44000 out=2900 (estimate)
- Push done 2026-12-22 at the human's request: 7134991..a53e5c5  main -> main.

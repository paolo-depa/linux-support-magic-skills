# MC-3 handoff (run close, 2026-12-22)

## State
- Run MC-3 (decision 24 (g) flow), gate batch close (lane MC3-Z, one commit per lane by `tools/taskcommit`).
- HEAD before the batch: e81eb24 (level with origin/main). The run's commits after, in order: MC3-V (R2 verdict log merged for the card check), MC3-L (E11 list proposal), MC3-F (packages.txt E11 block), MC3-R (man-check run, dated report), MC3-F2 (sssctl sles row), MC3-R2 (16-card retag), MC3-Z (this note), MC3-R2 (index and 13 reference copies regenerated).
- Nothing pushed: main is 0 commits ahead of origin/main before the batch, 8 after.
- Deck: 216 cards, 13 topics, 400 questions, 24 skills, 26 test files (tools/state); overall recall@3 0.98 (gate 0.8, tools/eval).

## Decisions
- Answered 2026-12-22 (human, entry 24 (g)): the 25-row E11 list in `packages.txt` and the in-image settlement of the two open sles tools; the sssctl sles row settled to `sssd-tools` from the in-image `rpm -qf` settlement.
- Still open:
  - The broader D6 tool-missing list (73 rows, mostly E10 bpftrace/BCC/blktrace and E13 ipmitool/nvme).
  - Entry 24 (k): the taskcommit merge-audit heading fix, in the next tooling plan.
  - T078 final skill map approval.
  - T070 backlog proposals P1 (softnet column order) and P2 (nvme multipath facts need a source).
  - The record line for `deck/eval/routing.jsonl` queued in `dev/card-spec.md`.
  - Optional family split of the systemd-resolved sles row: `resolvectl` is absent from the plain SLES image and `systemd-network` is not in the image's repositories.
- Reviewer deviation to confirm (MC3-R2 section 2): the state-change rows retagged `man` sit under their `CONFIRM WITH HUMAN:` lines; say so if the policy should keep them `unverified`.

## In flight
- None.

## Traps
- The man-check cache under `dev/cache/man-check` grew with this run (git-ignored) and is the tool's own; do not hand-edit it.
- The state-change rows retagged `man` sit under their CONFIRM lines; the reviewer deviation is logged in `dev/logs/MC3-R2.md`.
- `dev/logs/G5C-FX.md` from run G5C is still untracked - leave it alone; this batch whitelisted it with the top-level `pre-staged` manifest key so the expected-set check does not block the batch.

## Next
Next run: G6 - tier human - push (T080), the open decisions above, and the D6 man-check list as the next networked run candidate

- Push done 2026-12-22 at the human's request (T080): e81eb24..564ea41  main -> main.

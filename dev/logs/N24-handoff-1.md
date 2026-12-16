# N24 phase handoff

## State

- N24 (entry 6 completion: the first `tool:` batch) is complete. HEAD before the batch equalled origin/main (0 ahead - the N23 batch had been pushed); after the batch the tree is clean and 6 commits sit local, nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 399, skills 20, test-files 24. Three cards now declare `tool:` (strace-output-line-formats `strace`, rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros `rpmbuild`, log-dmesg-ctime-drift `dmesg`); the other 209 omit it and keep the lowest-over-all rule.
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1145 tests OK.
- eval: overall 0.95 (exit 0); recall unchanged by the batch.
- `tools/lab verify --all`: exit 1 with 579 results and the 6 orphaned PROBLEM lines (orphaned pre-split grep-row results of x86-64-syscall-registers-at-a-crash; accepted baseline).
- Applied in this batch: 3 of the 14 ADR-0015 impact candidates (11 declined, single subject not clear) - one down-move (strace, man -> unverified, logged in dev/AUDIT.md) and two up-moves (rpmbuild and dmesg, unverified -> man, logged in the N24-D and N24-W task logs). deck/index.jsonl carries `meta.tool` and the new `meta.verified` for the 3 records; 2 skill references regenerated; the rpmbuild card is dealt by no skill, so it has no reference copy. No `dist/` exists in this repository state.
- Review (N24-H, verdict approved): all 3 approved against ADR 0015 decision 9; one non-card defect (the missing AUDIT entry) corrected in N24-FX.

## Decisions

- No decision was put to the human at this gate: the batch ran the already-adopted ADR 0015 under its decision 9 criterion and open detail 6 (down-move before up-move). N24 touched neither ADR nor tooling.
- Still open for the human: level C C1 (the runner and grader, blocked on the model name - the only remaining piece of level C); the six orphaned verify --all PROBLEM lines (delete or keep); entry 47 (a) the found-words reading and (b) the No-18 handling; the flaky unit suite (non-deterministic in N22-0, green at every N24 check); the known minor edge case (a card with `tool` and no command rows gets two validator errors, check 2 and check 5 - recorded, not fixed); the remaining 11 declined candidates for a later batch; the push.

## In flight

- None. All N24 lanes are merged in the batch commits (N24-0, N24-D, N24-W, N24-H, N24-FX, N24-Z).

## Traps

- The `tool:` field is OPTIONAL. A card that omits it keeps today's lowest-over-all rule; do not add `tool:` to a card without a single clear subject (decision 9) and a review.
- The `verified` recompute is ONE shared function in tools/_lib.py (`leading_binary` + `subject_verified`), called by validate, check-man and lab. Do not add a divergent local recompute anywhere.
- dev/adr/ and tools/ are PROTECTED paths in taskcommit. N24 touched NEITHER, so no allow-protected override was needed; any future batch that edits them must carry one (human-approved).
- The 3 card changes carry the N24-H verdict log (approved): the taskcommit card gate is satisfied by dev/logs/N24-H.md. A card edit without an approving verdict log will not commit.
- The deck index embeds card text and regenerates on any card change (`tools/build.py`, `tools/export.py`); skill references are copies one level deep and must be regenerated too.
- verify --all stays exit 1 with the 6 orphan PROBLEM lines (accepted baseline pending the human's delete-or-keep decision).
- The unit suite was flaky in N22-0 (non-deterministic) but was green at every N24 check (1145 OK at the close).
- Carried over: the /tmp-copy trap; the taskcommit card gate; a pre must not leave a backgrounded child holding the captured pipes; a down-move must be logged to dev/AUDIT.md (old claim / finding / source) and an up-move to the task log (decision 9).
- A card with `tool` and no command rows gets two validator errors (check 2 "tool must be absent", check 5 "verified must be unverified") - a literal reading of the adopted ADR, recorded, not fixed.

## Next

- Entry 6 is fully in force: the per-subject-tool reading has its first real cards, the deck index carries `meta.tool` for them, and the first down-move/up-move batch is logged.
- The remaining open items above are the human's, starting with the push and the level C C1 model name.

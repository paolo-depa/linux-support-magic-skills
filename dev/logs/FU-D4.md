# FU-D4: update entry 35 bullets (f) and (h) in dev/decisions.md

Task FU-D4. Lane: FU-D4. Role: editor. Tier: L.

## Edits made

1. **Bullet (f):** replaced "is planned for removal in the tool round below (not done yet; `tools/_lib.py` still has it)" with "was removed in lane C1 (see (h))".
   - Fact check: FU-C1.md line 24 "Deleted the `topic` property from `Card`"; FU-R2a.md line 67 "Card.topic is gone"; FU-C.md line 37 confirms. ✓

2. **Bullet (h):** replaced the ending "C1 and C2 are plans until their commits exist;" with "C1 and C2 are done and were approved by the fresh-session reviews FU-R2a and FU-R2b: all 19 test files pass, recall 0.98; one accepted gap: the one-copy guard in tools/test_lib.py matches only def <name> and the double-quoted vmcore glob, so a copy spelled differently would pass it, while the per-tool debug tests still catch a copy that is used;".
   - Fact check: FU-C1.md STATUS: DONE ✓; FU-C2.md STATUS: DONE ✓; FU-R2a.md "## FU-C1: approved" ✓; FU-R2b.md "## FU-C2: approved" ✓; FU-C.md "test files: 19, all passing" ✓; FU-C.md "recall@3 overall: 0.98" ✓; FU-R2a.md line 59 describes the one-copy guard limit exactly as stated ✓.

## Checks

- `git diff -- dev/decisions.md`: exactly two changed lines, one in bullet (f) and one in bullet (h) of entry 35; no other hunks.
- `git status --short`: only `dev/decisions.md` is mine. Other modified/untracked paths (tools/_lib.py, tools/claimcheck, tools/lane-brief, tools/lanecheck, tools/ledger, tools/mkmanifest, tools/snapshot, tools/taskcommit, tools/test_mkmanifest.py, tools/test_snapshot.py, tools/test_taskcommit.py, tools/test_validate.py, dev/logs/FU-C1.md, FU-C2.md, FU-R2a.md, FU-R2b.md, FU-C.md, tools/test_lib.py) belong to lanes C1, C2, R2a, R2b, FU-C and are not mine.
- `tools/validate.py`: 196 cards, 19 skills: 0 errors, 171 warnings.

Result: both edits applied and verified; no mismatch found against the fact sources.

STATUS: DONE
cost: in=12000 out=3000 (estimate)

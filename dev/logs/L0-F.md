# L0-F: Open now list and archive of answered entries

## Files changed
- `dev/decisions.md` (modified)
- `dev/decisions-archive.md` (new)

## Edits

### Step 1: Open now section
Inserted after the intro paragraph and before entry 1:
- H2 `## Open now`
- Entry bullets (ascending number) for entries whose Status line begins with `open` or `one fixed here`:
  - entry 2: Next epic: E4, E5 or stop.
  - entry 3: The E3 fetch list ranked in the E3 survey (retired 2026-12-04, in git history).
  - entry 4: INDEX counts differ from the E3 results for T030, T032, T035, T036.
  - entry 5: Risk level of `ldd`, `valgrind` and ASan reproducer runs: intrusive or disruptive.
  - entry 6: Card-level `verified` read per tool, rather than the lowest tag overall.
  - entry 7: Lab runs on the three families for kernel-written cores, PIE specimens and SI_KERNEL.
  - entry 8: Tooling follow-ups: the check-kmsg extractor gate (log-eval fix list B1 and B2) and check-man reading `env -u NAME cmd` as the tool `NAME`.
  - entry 12: Push.
  - entry 13: Conflicts listed in `dev/taskcommit.md` section 6.
  - entry 24: Open items after E11.
- Fixed bullets from spec:
  - entry 29, D2: an M reviewer for link-only batches; waits for a real link-only batch.
  - entry 29, D4: the man-check cache extension; approved in principle, the tool list is set in a session with network access, nothing is fetched yet.
  - entry 35 (j): the tools/task import and the naive fence toggles stay later options.
- entries holding open items inside: 26, 28, 29, 31, 32
- Closing line: `This list is a pointer; the Status line of each entry is the record.`

Note: the first grep (four leading spaces) was too narrow; entries 2 to 8 write their Status line with three leading spaces and were missed. The corrected grep pattern is `^ +- Status: (open|one fixed here)` (one or more leading spaces).

Corrected grep output (`grep -nE '^ +- Status: (open|one fixed here)' dev/decisions.md`):
22:   - Status: open.  (entry 2)
28:   - Status: open.  (entry 3)
34:   - Status: open.  (entry 4)
40:   - Status: open.  (entry 5)
46:   - Status: open.  (entry 6)
52:   - Status: open.  (entry 7)
58:   - Status: open.  (entry 8)
67:    - Status: open.  (entry 12)
77:    - Status: one fixed here, three open.  (entry 13)
107:    - Status: open.  (entry 24)

### Step 2: Archive answered entries
Moved 16 entries (1, 9, 10, 11, 14, 15, 16, 17, 18, 19, 20, 22, 23, 25, 27, 30) to `dev/decisions-archive.md`. Each left a stub line in `dev/decisions.md`.

Check: `diff` of the removed text (extracted by line range from the original) against the archive body (lines 5 to end) produced no output (identical).

## Acceptance checks
- Each number 1 to 35 has exactly one heading line in dev/decisions.md: verified with a loop over `grep -c "^${i}. "` for i in 1..35; all exactly 1.
- Moved text equals removed text: diff clean (0 difference lines).
- Open now entry bullets match the corrected grep one to one: entries 2, 3, 4, 5, 6, 7, 8, 12, 13, 24.
- Validator: 0 errors.

## Other files in git status not mine
`dev/backlog/EXECUTION.md`, `dev/backlog/templates/writer.md`, `dev/orchestrator-checklist.md`, `tools/test_lib.py`, `dev/digest.md`, `dev/logs/L0-A.md`, `dev/logs/L0-B.md`, `dev/logs/L0-C.md`, `dev/logs/L0-D.md`, `dev/logs/L0-E.md`, `dev/logs/L0-H.md`, `dev/logs/L0-V.md`, `tools/room`, `tools/state`, `tools/test_room.py`, `tools/test_state.py` — other lanes.

Result: both steps completed; all acceptance criteria met.
STATUS: DONE
cost: in=48000 out=10000 (estimate)

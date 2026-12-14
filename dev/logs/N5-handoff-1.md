# N5 phase handoff

## State
- Epic N5 (E4 retag batch), after the fix lane and re-review; HEAD before the batch 3fffdcd; the batch commits are listed by git log after N5-Z; nothing pushed.
- Counts (tools/state):
  - cards 212
  - topics 13
  - questions 379
  - skills 20
  - test-files 24
- validate: 212 cards, 20 skills, 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Done: D4 settled (2026-12-14): the man-check cache is filled for all 8 candidate images (whole-deck run, no pulls, +708 cache files; report dev/logs/man-check-2026-12-14.md); 12 packages.txt rows (D4 gate); the env -u parse fix (entry 8 half, N5-P, tested); the --topic option for check-man (N5-F1, tested); the E4 retag (N3-1): 26 man rows (was 3), 3 cards at verified: man, 8 path/-ex rows kept unverified per decision 15 (N5-FX); lanecheck 18/18 at limit 700.
- Not done: the whole-deck retag (160 confirmable rows in the N5-F report, of which 40 are path/-ex rows check-man should demote itself first - N5-R advisory); the E4 lab runs and the T068 spot-check are the human's.

## Decisions
- Answered at this gate (2026-12-14): D4 (install list as listed; all 12 packages.txt rows; the env -u fix in this batch); after the N5-F escalation the human chose the whole-deck run (all 8 images were already local, so no pulls happened).
- The debuginfod-find guess was partly wrong: libdebuginfod1/libdebuginfod1t64 do not provide the binary on sles/debian (.missing); the binary ships in the AlmaLinux 10 base; the packages.txt comment now records this; the sles/debian rows stay unverified.
- Still open: entry 8 (the check-kmsg extractor gate, B1 and B2); entry 6 (card-level verified semantics); entry 7 (lab runs); the whole-deck retag; the push.

## In flight
- None. All N5 lanes are merged in the batch commits (N5-E, N5-0, N5-D4, N5-P, N5-F0, N5-F1, N5-F, N5-R, N3-1, N3-1b, N5-FX, N5-F2, N5-F3, N5-Z).

## Traps
- load_cards globs <dir>/*/*.md: a flat topic dir matches nothing; scope runs with --topic (N5-F1), not --cards-dir.
- check-man never writes <tool>.<subcommand>.help, so subcommand rows are never confirmable; path rows and -ex/-iex rows must stay unverified (decision 15) - the script tags them man, the validator warns, the reviewer demotes.
- lanecheck's default size limit is 560 (the WRITER limit); reviewed cards in the 560 to 700 band need --limit 700.
- After any card change: tools/build.py and tools/export.py before validate (N3-1b exists for this).
- taskcommit refuses on any untracked file not in the manifest; the stranded N5-E.md was committed with this batch (the edit it logs is already in HEAD); the manifest itself lives in /tmp/opencode, outside the repository.

## Next
- Next run: N6-0 - tier L - the human has pushed the N5 batch; first check git state against this note; the natural next tasks are the whole-deck retag (after the check-man demote fix) or the core-fixture lab epic (entry 7), the human's call.

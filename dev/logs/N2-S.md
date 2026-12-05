# N2-S editor log: E4-KDET lane block

Files changed:
- `dev/e4a-fact-survey.md` (added one lane block, `E4-KDET`)
- `dev/logs/N2-S.md` (this log)

Before editing: saved `tools/lane-brief E4-KDBG` to `/tmp/opencode/N2-S/before.txt` (exit 0, 118 lines).

Edit, `dev/e4a-fact-survey.md`: inserted a block opened by `<!-- lane: E4-KDET -->` and closed by `<!-- /lane -->`, after the closing marker that follows the E4-KDBG block and before `## Open items`. Three parts:
- Part A, `### Rules specific to E4-KDET`: one card only from rows KD-1 to KD-16, aim 500 / hard limit 560; the E4-KDBG host-config bullet (CF-4) and the shared no-distro rule restated; never cut a cost row (KD-2, KD-6, KD-7, KD-8, KD-9, KD-11, KD-12); no run-time percentage for lockdep or kmemleak; cut order (KD-4 and KD-14, the KD-1 select list, KD-16, KD-5, then KD-13 and KD-10 details keeping the `off`-is-irreversible warning); log each cut row under `Cut rows`; `BLOCKED_TOO_COMPLEX` if the cost rows alone do not fit.
- Part B, `### Card split (E4-KDET)`: the table header and the one split row for `kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost` (tokens 500 to 560), copied byte for byte.
- Part C, `### Claims (E4-KDET)`: the claims table header, the CF-4 row and rows KD-1 to KD-16, copied byte for byte.

Checks:
- `git diff --numstat -- dev/e4a-fact-survey.md` -> `40 0 dev/e4a-fact-survey.md` (0 deleted lines).
- `diff` of the `| KD-` lines in the E4-KDBG brief vs the E4-KDET brief -> identical; CF-4 and the split row also identical.
- `tools/lane-brief E4-KDET` -> exit 0, about 3457 tokens; prints the shared block and the new block; count of `Rules specific to E4-KDBG` is 0.
- `tools/lane-brief E4-KDBG` -> byte-identical to `/tmp/opencode/N2-S/before.txt` (`diff -q` clean, exit 0).
- `python3 -B tools/test_lane_brief.py` -> 17 tests OK, exit 0.
- `tools/validate.py` -> 0 errors, 180 warnings (pre-existing card-size warnings).

Working-tree paths changed by other lanes, not mine and left untouched: `dev/backlog/review-core.md`, `dev/lane-brief.md`, `dev/skeleton.md`, `dev/logs/N2-ED.md`, `dev/logs/N2-V.md`.

Result: lane block E4-KDET added; every acceptance check passes.
STATUS: DONE
cost: in=38000 out=2800 (estimate)

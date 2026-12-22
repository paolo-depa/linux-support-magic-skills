# DH-2: fresh review of DH-1 (doc hygiene)

## Verdict
`fixed` - L-1 and archive notes are true and approved; bullets 6, 7, 38 (b), 38 (c) are rightly removed; the entry 8 bullet was wrong (both K-1 items were fixed after K-1), so I removed it and its "8," in the inside-line.

## Checks
- L-1 note 1 (Results paragraph): `endpoint_host` no longer stored. `tools/levelc` `run_model` builds `meta` without it (comment at line 1560) and `build_review` pops it (line 1230). True. `dev/logs/levelc-2026-12-21.json` and `levelc-2026-12-22.json` (committed) both still carry `endpoint_host`. True. The original sentence is unchanged and the note is appended after it in the dated-note style of entry 35 (d). Source for "H-1": dev/logs/H-1.md exists (the commit is titled H-2).
- L-1 note 2 (stdout sample): `header_line()` at `tools/levelc:791-797` prints `levelc: model {model_requested} (server: {returned or 'not reported'}), deal {deal}, runs {runs}, seed {seed}, prompt {PROMPT_VERSION}`. This matches the quoted `levelc: model <requested-model> (server: <returned>), deal expected, runs 1, seed 1, prompt levelc-p1`, and the endpoint segment is gone. The sample block is byte-identical and the note follows the closing fence. LC-2.md shows the old stored header with `endpoint <bare host>`, so "keep the old line as history" holds.
- dev/decisions-archive.md entry 1: answer text untouched, note appended. dev/logs/LC-2.md title is `full Level C live run (21 fixtures, l3llm/default, ...)` and the stored header says `model l3llm/default`. The report JSONs have `model_requested: l3llm/default`. True.
- Removed bullets: entry 6 Status `answered 2026-12-16 by ADR 0015`; entry 7 Status `answered 2026-12-05 by ADR 0014`; entry 38 Status `(a), (b), (c) and (d) answered, (b) and (c) apply from N4`; entry 39 Status `entry 38 (c) done and (h) closed in N4`. All four are correctly removed.
- Entry 8 bullet (reworded by DH-1 to point at two open check-kmsg items): WRONG, both items were fixed after K-1 (2026-12-21).
  - pr_fmt prefix: commit 89bce88 (C-2/C-1) added `pr_fmt_prefix()` and `strip_pr_fmt()`; 742772f (P-2b) limited stripping to `pr_*`/`net_*_ratelimited` call sites; 1dde78f (K-2b) closed the char-literal residual. All three are in HEAD (`git log -- tools/check-kmsg`). dev/logs/C-2.md reproduces `TCP: out of memory -- consider tuning tcp_mem` as `found` at all 7 tags with a stripped-prefix note, where K-1 had `absent`.
  - placeholder in `signature()`: `signature()` now starts with `substitute_placeholders(strip_prefix(text))` (tools/check-kmsg line 305+). C-2 shows `Abort status: 0x<STATUS>` and the nvme CSTS line as `found` at 7 tags, where K-1 had `absent` or `changed`.
  - Tests exist and pass: `test_pr_fmt_*` (about 16 tests), `test_placeholder_is_substituted_in_the_signature`, `test_placeholder_false_absent_is_now_found`, `test_genuinely_absent_placeholder_message_stays_absent`. A filtered run (`-k pr_fmt -k placeholder`, 21 tests) is OK.
  - RB-1 line 7 already says "entry 8 closed earlier", and RB-5 line 94 mentions the "entry 8 wording". Neither is a contradiction.
- Inside-line: 38 stays because entry 38's own Status keeps (e), (f), (g), (h) open. (a) is answered, not open, so DH-1's "(a)" is imprecise, but 38 stays either way: (e) equals entry 29 D2 and (g) is still the human's. (f) was closed by N5 (entry 29 D4 text) and (h) by entry 39; entry 38's Status line was not updated for those two, which is outside this scope. Entry 24 missing from the line is the R lane's. With entry 8 removed, the line reads `26, 28, 29, 31, 32, 36, 37, 38, 39` (the HEAD wording).
- Diff scope: DH-1 touched exactly `dev/logs/L-1.md` (2 hunks), `dev/decisions-archive.md` (1 line) and `dev/decisions.md` (Open now block only). The other `dev/decisions.md` hunk in the working diff (entry 24 body, and the entry 24 bullet) is the R lane's and was not touched. The other modified paths in `git diff --stat` belong to the CK1b, RM and FX lanes.
- `python3 -B tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings` (re-run after the edit).
- Suite: `Ran 1303 tests in 58.017s`, `OK`. This includes the CK1b lane's work in progress.
- No `__pycache__` found.

## Fixes applied
- dev/decisions.md, Open now: removed the line `- entry 8: the two check-kmsg items recorded in dev/logs/K-1.md (the pr_fmt prefix; placeholder substitution in signature()).` and removed `8, ` from `- entries holding open items inside: 8, 26, ...`.
  - Before: entry 8 bullet present; inside-line `8, 26, 28, 29, 31, 32, 36, 37, 38, 39`. After: no entry 8 bullet; inside-line `26, 28, 29, 31, 32, 36, 37, 38, 39`.
  - Re-run: validate 213 cards, 24 skills: 0 errors, 0 warnings; suite 1303 OK (above).
- FOLLOW-UP for the orchestrator or the R commit lane (not done, entry body is out of my scope): the Status line of entry 8 still ends `two new open items recorded in dev/logs/K-1.md: the pr_fmt prefix ... and placeholder substitution in signature() ...`. Suggested replacement for that tail: `the two open items recorded in dev/logs/K-1.md were fixed after K-1: the pr_fmt prefix (C-1/C-2, commit 89bce88; P-2b, 742772f; K-1b/K-2b, 1dde78f) and placeholder substitution in signature() (C-1/C-2, commit 89bce88); entry 8 is closed.` Optional: entry 38 Status could note (f) closed in N5 and (h) closed in N4 (entry 39).

STATUS: DONE
cost: in=60000 out=5000 (estimate)
- Push done 2026-12-22 at the human's request: 1579521..7e199cd  main -> main.

# RM-2: fresh review of RM-1 (levelc not-met on a missed fact)

## Verdict

`approved` - the change does what RM-1 says, no figure or count is wrong, no fix needed.

## Checks

All stub runs: decisions files under `/tmp/opencode` over the stored `dev/logs/levelc-2026-12-22.json` (no model call). Base figures: facts 54/64 regex, incident 43/50.

- Case 1, `not-met` on a miss (fx-noise-routine-logins #3), with the nine committed `met` entries: exit 0, facts 63/64 = 0.98, incident 50/50, noise 0/0 of 5, overrides `0 hits overridden, 9 facts rescued, 0 facts struck`, `10 decided, 0 undecided`, `MET (exit 0)`. Line printed `miss -> not-met: <reason>`; no fix-candidate line for it. As expected. Alone (no other entries): exit 0, facts stay 54/64 = 0.84 (= regex), `1 decided, 9 undecided`, rescued 0, struck 0.
- Case 2, `not-met` on a MATCHED fact (fx-clock-jump-backwards #1): accepted, still the strike path: facts 62/64 = 0.97 (was 63), incident 49/50, `1 fact struck`, `11 decided, 0 undecided`, rescued stays 9. As expected.
- Case 3, `met` on a miss, alone: rescue, facts 55/64, `1 fact rescued`, fix-candidate line `met on miss, regex #3 looks too narrow`. As expected.
- Case 4, `met` on a matched fact: refused, exit 2, `the fact already matched; met changes nothing` (unchanged rule, also in the docstring now). Nothing written.
- Case 5, `not-met` without a reason (empty and whitespace-only): exit 2, `reason is required for a decision (1 to 300 characters)`.
- Case 6, forbidden: `claim` and `not-claim` on a clean item: exit 2, `the item is clean; there is nothing to decide`. On a synthetic copy of the report (one suspect and one hit set by hand) `claim` on a suspect and `not-claim` on a suspect and on a hit are accepted and counted as before (`1 claim`; `2 not-claims`, `1 hit overridden`); `met` on a forbidden item is refused (`does not fit a forbidden`). Untouched by the change.
- Counting: the `not-met` on a miss appears in none of `facts_rescued`, `facts_struck`, `hits_overridden`, `claims`, `not_claims` (code: `decided` counts every non-null decision; rescued needs `met`+miss, struck needs `not-met`+match). 10 decided + 0 undecided = the 10 missed facts. The only trace besides `decided` is the decision line itself.
- Artifacts: `git diff` of `levelc-2026-12-22.review.json` is exactly one line (`decision: null` -> `"not-met"`, reason kept). `-reviewed.json` diff: the same entry, `decided` 9 -> 10, `undecided` 1 -> 0, `decisions_sha256` b50cd134 -> e0fa31e4; `summary` and `summary_regex` equal to the HEAD versions (63/64, 50/50, noise 0/0 of 5, forbidden 0/0, MET). `-reviewed.md`: the header sha, the decided line, the decision line, nothing else. A fresh re-run of `--review` with the committed decisions gives output byte-identical (`cmp`) to the committed `.json` and `.md`. The REGEX-ONLY reports `levelc-2026-12-22.json` / `.md` are not in `git status`; sha256 `2c5e9c8b...` and `0234ca52...` as in RM-1.
- plural(): `plural(n, noun)` returns singular only at n == 1, so 0 and 2+ keep the plural; no over-application (the nouns passed are hit, fact, answer, rescued fact; `hit` in `0 hit, 0 suspect` is not routed through it and stays invariant). The new test pins `1 answer`, `1 hit overridden`, `1 fact rescued`, `MET only through 1 rescued fact`, and the wrong forms. The run (non-review) summary `figure_lines` uses the same helper for the three `of N answer(s)` rows, so a one-answer plain run also reads `of 1 answer`. Remaining singular-sensitive sites, not widened: the template message `decisions template with N entries written` (`1 entries`), `1 run(s) x N fixtures` in `--dry-run`. Cosmetic, no action here. Old committed history texts (`levelc-2026-12-21.md`, C2-R/C2-W/C2-D) quote the old wording; correctly left unedited.
- Backward compatibility: `--regrade` of copies of `levelc-2026-12-21.json` and `levelc-2026-12-22.json`: against the working tree it exits 2 with `the fixture files changed since this report`. This comes from the FX lane's eight edited `expect.json`, not from RM-1 (that is the tool's stale-fixture guard). With the new `tools/levelc` over a `git archive HEAD` tree (committed fixtures) both exit 0, and with `--force-regrade` on the working tree both exit 0. So the old reports still regrade; the exit 2 is the guard seeing the uncommitted FX fixtures, and it will go once FX is committed (re-check then). `--dry-run`: exit 0, `planned calls: 21 (1 run(s) x 21 fixtures)`. `env -u L3LLM_BASE_URL python3 -B tools/levelc`: exit 2, one line.
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1303 tests`, `OK`. `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: RM lane files are `tools/levelc`, `tools/test_levelc.py`, `dev/logs/levelc-2026-12-22.review.json`, `dev/logs/levelc-2026-12-22-reviewed.json`, `dev/logs/levelc-2026-12-22-reviewed.md`, `dev/logs/RM-1.md`, plus this log. Others belong to FX (eight `expect.json`, FX-1, FX-2), CK (`tools/check-kmsg`, `tools/test_kmsg.py`, CK-1) and DH (L-1, decisions-archive, decisions, DH-1). One more untracked file, `dev/logs/RB-4.md`, is outside the listed lanes (not RM; not examined). No `__pycache__`.

## Fixes applied

None.

STATUS: DONE
cost: in=80000 out=9000 (estimate)

- Push done 2026-12-22 at the human's request: 9bdb0bc..f476e19  main -> main.

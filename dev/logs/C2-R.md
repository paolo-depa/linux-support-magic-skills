# C2-R: fresh review of C2-W (Level C reader review modes)

## Verdict

`fixed` - the review modes match the C2-D design; one small robustness defect (a trimmed report crashed `--review` with a traceback and exit 1) was fixed in `tools/levelc` and pinned by a new test; the size is judged a deferral with a logged trigger.

## Checks

- Verdict rule: `build_review` calls the same `summarise` that a run and `--regrade` use, through `eff_state` and `eff_fact`; no copy of the rule. Stub reports built under /tmp/opencode with the real `summarise`, then the real CLI (`--review-template`, hand-filled, `--review`):
  - 79/100 regex-only plus one rescued fact (1 noise suspect `not-claim`): `80/100 0.80 met`, `MET (exit 0)`, line `MET only through 1 rescued facts`.
  - 78/100 plus one rescued fact: `79/100 0.79 not met`, `NOT MET (exit 1)`.
  - Also 7/10 plus one rescue = 8/10 `MET` exit 0; 6/10 plus one rescue = 7/10 `NOT MET` exit 1; 6/10 plus two rescues = 8/10 `MET` exit 0 (the "n rescued" count is exact).
- Anchoring (exit 2, one line, nothing written, no output file created): wrong `answer_sha256` ("stale: the answer differs"), wrong `regex` ("stale: the regex differs"), `state` that the report no longer carries ("the state is miss in the report, match in the decision"), duplicate entry ("duplicate decision for fx-a run 1 fact #41"), empty `reader`.
- Incomplete run: a `complete: false` report (8/10 facts), one rescue filled, reviewed: figures `9/10 0.90 ... not judged`, line `incomplete run: review recorded, verdict not judged`, `NOT JUDGED (incomplete) (exit 3)`, rc 3. A review never completes a run.
- Regex-only summary: `summary_regex` of the reviewed JSON is byte-equal (`json.dumps(indent=2, sort_keys=True)`, `cmp`) to the stored C1 `summary` on the 79/100 stub; also equal on two other stubs. `reviewed_from` present.
- Refusals (all exit 2, one `levelc:` line): review flag with `--dry-run`, `--runs`, `--only`, and an abbreviated `--ru`; `--review` with `--review-template`; `--review` without `--decisions`; `--decisions` without `--review`; `--out` equal to the input ("output would overwrite the input"); missing report (hint to run tools/levelc); already-reviewed report; foreign `{}`; old format (a forbidden item without `state`; no `tool_version`). Empty-results report: template written with `decisions: []` (exit 0), as designed. Partial/incomplete report accepted (see above). The C1 overwrite rule still refuses an existing template without `--out`.
- Size judgment (open risk 5): the review code is one contiguous banner-sectioned block of about 430 lines (`# --- reader review`), plus `eff_state`/`eff_fact` next to `summarise` and `check_review_args`/`given_run_flags` in the CLI section. It depends on only a handful of shared names (`UsageError`, `show`, `clip`, `sha`, `summarise`, `verdict_lines`, `answers_block`, `write_atomic`, `check_output`, `LIMITS`, `FACT_TARGET`, `COUNTED_OK`), so it could be extracted mechanically. But the extraction needs the `_levelc_core` module (the tool is extension-less and the repo shares code only through `tools/_lib.py`), which the design declined for one consumer, and the repo already ships single-file tools well above this size (`tools/lab` 7,701 lines, `check-kmsg`/`taskcommit` about 1,000). The file is navigable. Judgment: **deferral with a logged trigger** (see Observations); not rejected.
- Small readings: reader non-empty (sound: the template writes `""`, so an unfilled template cannot pass as a named review); `--logs-dir` not a run flag (sound: review needs no fixtures; design's own test passes it); duplicate (fixture, run) refused (sound: the anchors and the by-key lookups need uniqueness); output equal to input refused, also for `--decisions` (sound: protects the C1 evidence). Also seen: `--out PREFIX` explicit allows overwriting an earlier reviewed output, the same rule as C1.
- ReviewTest: 43 cases now (42 + one added here). Grep of the class: only `FakeClient` (local stub, regrade and sentinel cases), `ENV` with `llm.example.test` and a `socket.socket` patch that raises; no `HttpClient` or real endpoint use. Every row of the design section 4 table has a case; the `argv=None` defect has `test_cli_without_argv_reads_the_command_line` (mocks `sys.argv`, checks the refusal and the success path).
- Suite and invocations after my fix: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` gives `Ran 1282 tests`, `OK`; `python3 -B tools/test_levelc.py` gives `Ran 100 tests`, `OK`; `python3 -B tools/levelc --dry-run` exit 0, 21 fixture prompt lines (plus one header line); `env -u L3LLM_BASE_URL python3 -B tools/levelc` exit 2, one line (`L3LLM_BASE_URL is not set; ...`); `python3 -B tools/validate.py 2>&1 | tail -1` gives `213 cards, 24 skills: 0 errors, 0 warnings`.
- Scope: `git status --short` shows tools/levelc, tools/test_levelc.py, deck/eval/logs/README.md (C2 lane), dev/logs/C2-D.md, C2-W.md and this log; `dev/decisions.md` and `dev/logs/RB-1.md` belong to the R-bag lane, untouched.

## Fixes applied

- Defect: `load_c1_report` did not require `cards`, `cards_cited` and `seconds` in each result, but `summarise` reads them. A report trimmed to the checked keys passed the template and then `--review` died with `KeyError: 'cards_cited'` (a traceback and exit 1, which collides with the NOT MET code).
- `tools/levelc`, `RESULT_KEYS` (about line 960): before `("fixture", "run", "status", "noise", "answer", "facts", "forbidden")`; after the same tuple plus `"cards", "cards_cited", "seconds"`.
- `tools/levelc`, `check_result` (after the facts/forbidden list check): added a one-line refusal when `cards` or `cards_cited` is not a list, and when `seconds` is neither a number nor null. Real C1 reports always carry these, so no valid report changes.
- `tools/test_levelc.py`, `ReviewTest.test_result_without_cards_cited_or_seconds_is_refused_not_a_traceback` (new): deletes each of the three keys, expects exit 2 and `has no '<key>'`, nothing written.
- Re-run: the suite, `test_levelc.py`, `--dry-run`, the exit-2 invocation and `validate.py` as listed above, all green after the edit; the same trimmed stub now gives `levelc: --review foreign.json: result 1 has no 'cards' (old or foreign format)`, exit 2.

## Observations

- Size deferral trigger: split the review block into a separate module when `tools/levelc` passes about 2,000 lines, or when a second consumer needs `summarise`, or when the next change touches the review block; the cut line is the `# --- reader review` banner, and the shared names above go to a `tools/_levelc_core.py` first.
- Cosmetic: the verdict note reads `MET only through 1 rescued facts` (plural for one); left as designed text, harmless.
- The `undecided` count includes every unreviewed missed fact, so a typical report prints a large "undecided" number next to a MET verdict; correct under the design (only a noise suspect blocks the verdict), but the reader may find it noisy.
- The live check settles what stubs cannot: that a real report from the endpoint passes `load_c1_report` (all keys present), and that the reader's fill step is workable on the real review list size.
- A hand-trimmed or foreign report with more exotic type damage (for example `noise` not a bool) is not fuzzed; the realistic input is a tool-written report, which the checks cover.

STATUS: DONE
cost: in=140000 out=14000 (estimate)
- Push done 2026-12-21 at the human's request: 657d82c..19affd5  main -> main

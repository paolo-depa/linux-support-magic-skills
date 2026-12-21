# C2-W: Level C reader review implementation (tools/levelc --review-template/--review)

Implements `dev/logs/C2-D.md` sections 2 to 6 (interface, judgement rules, failure modes, tests, files). No model call, no network, no fixtures edited, no git write.

## Changes

- `tools/levelc` (modified, 1,128 to 1,621 lines, standard library only; `TOOL_VERSION` stays "1"):
  - `eff_state` and `eff_fact` helpers; `summarise` takes effective states through them. With no decisions they return the stored values, so a C1 run and a regrade are unchanged (existing 56 tests pass).
  - Reader review section: `load_c1_report` (missing, unreadable, not JSON, not a levelc report, old or foreign format, unknown `tool_version`, already reviewed, size cap 32 MiB), `check_result`, `make_template`, `check_decision` (flag-by-flag anchors: regex, answer hash, C1 state; decision word per kind; reason; clean and already-matched refusals), `load_decisions` (size cap 256 KiB, 1,000 entries, exact key sets, `review_version` 1), `build_review` (per-item `reviewed`, `review` counts, reviewed `summary`, `summary_regex` kept from the stored C1 summary, `reviewed_from`, `date`), figure, decision, fix-candidate and verdict renderers, `render_review_text`, `render_review_md`, `write_review`, `review_prefix` (C1 overwrite rule plus a refusal to write over the input), `run_review_template`, `run_review`.
  - CLI: `--review-template REPORT.json`, `--review REPORT.json`, `--decisions FILE.json`; `check_review_args` refuses a review flag combined with a run flag (`--dry-run`, `--regrade`, `--only`, `--force-regrade`, `--model`, `--deal`, `--runs`, `--seed`, `--temperature`, `--max-tokens`, `--timeout`, `--max-seconds`), with each other, or `--decisions` without `--review`. Review dispatch sits in `main` before `validate_args`, the cards and the fixtures.
  - `answers_block` factored out of `render_md` (same output; the C1 md is unchanged).
  - Module docstring: a reader-review paragraph and two usage lines.
- `tools/test_levelc.py` (modified, 1,320 lines): `ReviewTest`, 42 cases (design: about 35). The 56 existing tests are unchanged. New imports: `socket`, `sys`, `unittest.mock`.
- `deck/eval/logs/README.md`: two sentences on the template, the reader's fields and the `--review` command.
- `dev/logs/C2-W.md`: this log.

Test coverage by design section 5: template (4), verdict derivation (incl. `MET PENDING REVIEW` cleared to MET or NOT MET, override and rescue counts with the fix-candidate lines, the 0.79 to 0.80 boundary and the rescue-across-threshold line, incomplete run never completed, subset, injection/other fixtures do not change the gate, two runs per fixture with `unstable` still listed, identical JSON except `date`), input failures (each exit 2 with nothing written), safety (printable and clipped reason and reader, sentinel never in outputs, no socket call, regrade then review keeps valid decisions), plus the flag, overwrite and argv cases.

## Deviations

1. **Size.** `tools/levelc` is 1,621 lines. Design risk 5 says the separate `tools/levelc-review` alternative would be taken above about 1,400 lines. I did not take it: that alternative changes the CLI named in section 2, which the task fixes. This is flagged for the orchestrator or H to decide. No interface, verdict or exit-code change was made.
2. **Test count.** 42 cases against the design's about 35; the extra cases are the flag-combination loop and the argv-none CLI path.
3. **Readings and small additions** (none changes the interface, the verdict rule or the exit codes):
   - `reader` must be a non-empty string of at most 80 characters at review time. The template writes `""`, so the reader has to fill it; the design lists the field without this rule.
   - `--logs-dir` is not a run flag: the design's own test passes it to a review.
   - A C1 report with the same (fixture, run) twice is refused as not a levelc report.
   - A review or template output path equal to its input is refused (protects the C1 report).
   - `summary_regex` is the stored C1 summary copied as it is, not recomputed.
   - Undecided counts every suspect, hit and missed fact with no decision (hits included); clean items are never counted.
   - The reviewed item carries `reviewed` for every entry in the decisions file, including `decision: null`.
   - The "MET only through n rescued facts" line uses the exact regex-only counts, not the rounded figure.
   - Defect found by the smoke run and fixed: with `argv=None` (the CLI path) the review check read `None`; it now reads `sys.argv[1:]`. Covered by `test_cli_without_argv_reads_the_command_line`.

## Checks

- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` gives `Ran 1281 tests`, `OK` (1239 before; +42 review cases). `ReviewTest` alone: 42 OK.
- Dry-run: `python3 -B tools/levelc --dry-run` exits 0 and prints 21 `prompt` lines; "nothing written".
- Exit 2: `env -u L3LLM_BASE_URL python3 -B tools/levelc` exits 2 with one line (`L3LLM_BASE_URL is not set; ...`).
- Review smoke (no model, no network): a stub client (a local class, not an endpoint) ran `--only fx-noise-daily-jobs --only fx-noise-clean-shutdown` into `/tmp/opencode/c2w/levelc-stub` (C1 exit 1, a noise hit). `--review-template` wrote 3 entries (2 fact misses on clean-shutdown, 1 forbidden hit on daily-jobs). Two decisions were filled by hand: `not-claim` on the daily-jobs hit and `met` on clean-shutdown fact #2, each with a reason, plus the reader name. `--review` printed:
  - regex only: facts 3/5 0.60, after review 4/5 0.80;
  - noise fixtures 0 hit, 0 suspect, met;
  - "1 hits overridden, 1 facts rescued, 0 facts struck", "2 decided, 1 undecided";
  - two fix candidates (`not-claim on hit, regex #1 looks too broad`; `met on miss, regex #2 looks too narrow`);
  - verdict `NOT JUDGED (subset)   (exit 0)`, since the stub run used `--only`.
  The reviewed `.json` and `.md` were written beside the template prefix.
- Validate: `python3 -B tools/validate.py 2>&1 | tail -1` gives `213 cards, 24 skills: 0 errors, 0 warnings`.

Leftovers removed: `/tmp/opencode/c2w` (stub runner, debug scripts, smoke outputs); no `__pycache__` created (all Python run with `-B` and `PYTHONDONTWRITEBYTECODE=1`).

STATUS: DONE
cost: in=190000 out=38000 (estimate)

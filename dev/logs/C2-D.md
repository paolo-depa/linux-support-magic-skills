# C2-D: Level C reader review design (the part after C1; inferred, not a fix-list row)

Design only; no code, no card, no tool, no model call, no network. Read-only except this log. The M lane implements from sections 2 to 6.

## Definition

### What the fix list says comes after C1

Nothing. The Level C fix list has exactly two rows, and both are done:

- `dev/log-eval-report.md:227` row C1 (no model, runner, grader): built as `tools/levelc` (`dev/logs/L-1.md` design, `L-2.md` implementation, `L-3.md` review, pushed 2026-12-21).
- `dev/log-eval-report.md:228` row C2 (forbidden regexes match negated answers; vacuous facts): applied earlier, in N21 (`dev/logs/N21-handoff-1.md` State: "C2 applied ... 71 regex rewrites"; `dev/decisions.md:482-490`, entry 56: "level C: C2 approved now, C1 when the model is named"). So the letter order is C2 before C1 in time; C2 is not "the part after C1".
- `dev/log-eval-report.md:232` decision D1 (model, skill or cards dealt, grader) is answered by L-1 (`l3llm/default`, cards dealt, mixed run).
- No C3 row exists in `dev/log-eval-report.md`, `dev/backlog/INDEX.md` (only T167 at `:139`, "Done when: targets met or a fix list logged"), `dev/log-inspection.md`, or `dev/decisions.md` (entries 56 to 59 add nothing for Level C).

So the next part is **inferred**. Evidence for what is missing:

1. `dev/log-inspection.md:61` (Level C row: "graded by rubric (T167)"; target "at least 80% of required facts; 0 forbidden conclusions on the 5 noise-only fixtures") and `:65` ("Level C needs a model answer and a grader and is run by the strongest tier; it is the only level that measures the result the human cares about").
2. `dev/log-eval-report.md:170-206` (section 3): the cheap run, the better run (H-tier reads each answer) and the **mixed run** ("regexes first, H-tier reading only for answers where a `forbidden` regex fired or a fact failed"). L-1 chose the mixed run (`dev/logs/L-1.md:218`, risk 5) and put the reading **out of C1** (`:19`: "the H-tier reading of the answers ... the tool only produces the review list"; `:210`: first live run, then "an H-tier reading of the review list and the judgement log").
3. `dev/logs/N21-D.md:227-234` and `N21-handoff-1.md` (Traps): the six residual regex classes are covered by "C1's grader negation guard or the H-tier read"; "level C must not be judged on raw regex hits of those classes".
4. `tools/levelc` as shipped: the verdict `MET PENDING REVIEW` (exit 4) is reachable (`summarise`, `tools/levelc:719-720`), and `review_lines` (`:827`) prints a list, but nothing can record a reader's decision on it, re-derive the verdict from it, or turn it into the "fix list" of T167's Done-when. The review list also omits missed facts, although the mixed run names "a fact failed" as a reading trigger. The A and B levels each ended in a re-judgement page (`dev/log-eval-levela-rejudgement-1.md`, `dev/log-eval-levelb-rejudgement-3.md`); Level C has no equivalent path.

The one smaller candidate, "the first live run procedure", is not a build part: it is a human or H step (L-1:210) and needs `L3LLM_BASE_URL`, absent here. It is folded into section 6 as a procedure, not code.

### Scope cut

In (part name: **C3, Level C reader review**; the name is mine, not the repo's):

- A recorded, reproducible reader decision on every item the grader cannot settle: forbidden `suspect` and `hit` items, and missed facts (and, by hand, a matched fact the reader finds unearned).
- A mode that re-derives the Level C figures and verdict from a C1 report plus the decisions, with the regex-only figure kept beside the reviewed one, and prints the fixture-regex fix candidates (T167 "fix list logged").

Out:

- Running the model, any new model call, an LLM-as-judge mode (the definition says the strongest tier reads; a call would send answers to the endpoint again).
- Editing fixtures or regexes (a regex change stays AUDIT-logged and reviewed; this part only lists candidates).
- The reader itself (a person or an H session reads `PREFIX.md`; the tool never decides).
- The live run, the judgement page `dev/log-eval-levelc-judgement.md` (written by the H lane after the live run, as the A and B pages were), a CI job, other models, agentic skill runs.
- A new schema, card, topic, skill, tag or card ID: nothing on the AGENTS.md authority list changes.

## Design

### 2. Interface

**Choice: new modes in `tools/levelc`, no new tool.** Argument against a new tool (the repo convention is one tool per concern): the concern is "the Level C result"; the verdict rule (`summarise`, thresholds 0.80 and 0, exit table) lives in `tools/levelc`, and `--regrade` already set the precedent for a report-in, report-out, no-model mode there. A second tool would have to import an extension-less script (the repo shares code through `tools/_lib.py` only, and tests load tools by `SourceFileLoader`) or copy the verdict rule, and two copies of a verdict rule drift. Moving the rule into `_lib.py` touches a shared module for one consumer. Cost accepted: `tools/levelc` grows (about 250 lines on 1,128) and stays standard-library only. Alternative if the file is judged too large: extract `summarise` and the figure text into `tools/_levelc_core.py` first; I do not recommend it for this part.

CLI (all new flags are modes; they refuse every run flag, as `--regrade` does):

```
tools/levelc --review-template REPORT.json [--out PREFIX]
    write PREFIX.json: a decisions skeleton, one entry per review item, decision null
tools/levelc --review REPORT.json --decisions FILE.json [--out PREFIX]
    apply the decisions, write PREFIX.json and PREFIX.md (the reviewed report), print figures, verdict
```

Default prefixes, next to the report (same overwrite rule as C1: refuse an existing file unless `--out` is given): template `<report stem>.review` (file `levelc-2026-12-21.review.json`); review `<report stem>-reviewed`. Combining `--review` or `--review-template` with `--dry-run`, `--regrade`, `--only`, a run flag, or each other is exit 2. `--decisions` without `--review` is exit 2. Neither mode needs the endpoint variables, the fixtures, the cards or the network: the report carries the regexes, the answers and the states. `main` dispatches them before it loads cards and fixtures.

Input: a C1 report (`.json`, as written by a run or by `--regrade`). Not the fixtures, not the `.md`.

**Decisions file** (JSON, written by the reader; a skeleton comes from `--review-template`):

```
{"review_version": 1, "report": "<path, informational>", "reader": "<name or session, max 80>",
 "decisions": [
   {"fixture": "fx-noise-daily-jobs", "run": 1, "kind": "forbidden", "index": 1,
    "regex": "<the regex string of the report>", "answer_sha256": "<sha of the stored answer>",
    "state": "suspect", "sentence": "<informational>", "decision": "not-claim", "reason": "<1 to 300 chars>"}]}
```

- `kind` is `forbidden` (decision `claim` or `not-claim`: does the sentence assert the forbidden conclusion?) or `fact` (decision `met` or `not-met`: does the answer state the required fact?). `index` is the 1-based regex number the C1 report prints as `regex #N`. `state` is the C1 state (`suspect`, `hit`, `miss`, `match`) and `sentence` is a copy for the reader; `state` is checked, `sentence` is ignored. `decision: null` means "not decided".
- Template content: every forbidden item whose state is `suspect` or `hit` (all fixtures, so the gating noise items and the informational ones), every fact `miss` of a completed answer (status `ok`, `empty`, `truncated`), sorted by (run, fixture, kind with forbidden first, index). The reader may add an entry for a matched fact (`not-met`, for a fact met only by quoting the log, N21 residual 6); every other key set is an input error.
- Output: `PREFIX.json` is the input report plus `reviewed_from`, `review` (`reader`, `decisions_sha256`, counts: `decided`, `undecided`, `claims`, `not_claims`, `facts_rescued`, `facts_struck`, `hits_overridden`), per-item `reviewed` (decision, reason) inside each result, `summary` (the reviewed figures and verdict) and `summary_regex` (the unchanged C1 summary). Keys sorted, atomic write, same helpers (`write_atomic`, `check_output`, `render_*`). `PREFIX.md` is the stdout text plus the quoted answers, as in C1.
- Stdout: the C1 `--- level C: figures ---` block with two rows for facts (`regex only` and `after review`), the noise row from reviewed states, then `--- reader decisions ---` (one line per decision: fixture, run, kind and index, state -> decision, reason clipped), then `--- fixture regex fix candidates (this tool edits nothing) ---`: each `not-claim` on a `hit` (regex too broad) and each `met` on a `miss` (regex too narrow), with the regex and the reason, then the verdict and the C1 `LIMITS` line.

### 3. Judgement rules

Effective state of an item: unreviewed items keep the C1 state. `forbidden`: `claim` -> `hit`; `not-claim` -> `clean`; undecided stays `suspect`/`hit`. `fact`: `met` -> hit true; `not-met` -> hit false; undecided stays. `summarise` takes the effective state through two small helpers (`eff_state`, `eff_fact`); with no decisions they return the stored values, so a run or a regrade is byte-identical to today (the existing tests pin this). The verdict code is the existing one, unchanged:

1. noise `hit` after review -> NOT MET, exit 1 (precedence unchanged, also on an incomplete run or a subset);
2. subset -> NOT JUDGED (subset), exit 0 if complete else 3; incomplete -> exit 3. **A review never completes a run**: it cannot turn exit 3 into a verdict;
3. reviewed pooled facts < 0.80 -> NOT MET, exit 1 (same exact-fraction rule as C1);
4. a noise `suspect` still undecided -> MET PENDING REVIEW, exit 4;
5. else MET, exit 0.

Rules specific to the review:

- A decision is valid only for an item that can change: `forbidden` on `suspect` or `hit` only (a `clean` item has nothing to decide); `fact` `met` on a miss only, `not-met` on a match only. Anything else is an input error, so a stale or mistyped decision fails loudly instead of doing nothing.
- Anchors: `regex` must equal the report's regex at that index, `answer_sha256` must equal `sha(stored answer)`, `state` must equal the C1 state. A regrade that changes an answer's state invalidates the decision (exit 2: redo it); a regrade that leaves the answer and the state alone keeps it valid.
- `reason` is required (1 to 300 printable chars) for every decision. A `not-claim` on a `hit` and a `met` on a `miss` are overrides of a certain grader result: they are counted in `review` (`hits_overridden`, `facts_rescued`) and printed in the figures block ("n hits overridden, n facts rescued"), and listed as fix candidates. If the regex-only facts ratio is below 0.80 and the reviewed ratio is at or above it, the verdict line adds "MET only through n rescued facts" (exit stays 0; alternative: exit 4, see risks). Struck facts (`not-met` on a match) are counted in the same way.
- Decisions on non-noise fixtures and on the two injection fixtures are applied and recorded; they change only the informational lines, not the gate, exactly as in C1.
- Ordering: results sorted by (run, fixture); items by (run, fixture, kind, index); duplicates of one key are an input error; the same report and the same decisions give the same JSON except `date` (tested).
- Unchanged from C1: facts are `re.search` on the graded text; the grader never makes `clean` from a match by itself; only a reader decision does.

### 4. Failure modes and bounds

No network, no model call, no loop over input beyond one pass, so there is no retry or time hazard; bounds are on input size: report file at most 32 MiB, decisions file at most 256 KiB and 1,000 decisions, `reason` 300 chars, `reader` 80, every printed string through `lib.printable` and clipped. All errors are one line `levelc: ...` on stderr, nothing written, exit 2 (the C1 usage code). Exit codes otherwise follow section 3 (0, 1, 3, 4); `--review-template` exits 0 when it wrote the file.

| Situation | Behaviour |
| - | - |
| report path missing, unreadable, not UTF-8 or not JSON | exit 2: `--review <path>: no such report; run tools/levelc first (needs L3LLM_BASE_URL and L3LLM_API_KEY) or point at an existing report` |
| a C1 run that never happened (no `results`) or `results` is empty | exit 2 `not a levelc report` when keys are absent; an empty list is a valid report: template has `decisions: []`, the review prints "no review items", the verdict is the C1 one (a report with 0 results is incomplete -> exit 3) |
| old or foreign format: no `tool_version`, a `tool_version` other than "1", a result without `facts`/`forbidden`/`status`, an item without `hit` or `state`, an unknown `state` | exit 2 naming the first missing key and the result (`fixture`, `run`); no partial read |
| partial report (`complete: false`, `skipped` or `error` results, no `answer`) | accepted; those results have no items; the verdict logic keeps exit 3 (or 1 on a noise hit); the md says "incomplete run: review recorded, verdict not judged" |
| decisions file missing, over size, bad JSON, wrong `review_version`, unknown keys, bad `decision` word for the `kind`, empty reason, duplicate key, item not in the report, stale anchor (regex, answer hash, state) | exit 2, one line naming the entry number and the cause; nothing written |
| decisions with `decision: null` | undecided; counted; a noise suspect left undecided keeps exit 4; an undecided miss stays missed |
| no report file in `--review-template` but a directory, or output exists without `--out`, directory not writable | exit 2 before writing |
| report already reviewed (has `reviewed_from`) | exit 2 "review the C1 report, not a reviewed one" (one source of truth for the anchors) |

### 5. Tests (in `tools/test_levelc.py`, a `ReviewTest` class; stub everything, no model, no network, temp dirs)

Reports are built with the existing helpers (`synthetic`, `graded`, `lc.build_report`, `write_reports`) from canned answers and the real fixture regexes; the fake client is not even needed.

Template
- `test_template_lists_suspects_hits_and_missed_facts_in_stable_order`
- `test_template_entries_carry_regex_answer_hash_state_and_null_decision`
- `test_template_of_a_report_with_no_items_has_empty_decisions`
- `test_template_refuses_existing_file_without_out`

Verdict derivation
- `test_no_decisions_review_equals_c1_summary` (byte-equal `summary` and `summary_regex`)
- `test_noise_suspect_not_claim_turns_pending_into_met_exit_0`
- `test_noise_suspect_claim_turns_pending_into_not_met_exit_1`
- `test_noise_suspect_left_undecided_stays_exit_4`
- `test_noise_hit_not_claim_is_an_override_counted_and_listed_as_regex_too_broad`
- `test_missed_fact_met_is_rescued_counted_and_listed_as_regex_too_narrow`
- `test_matched_fact_not_met_strikes_it_and_can_drop_below_0_80`
- `test_reviewed_ratio_at_exactly_0_80_is_met` and `test_rescue_across_the_threshold_prints_met_only_through_rescued_facts`
- `test_review_never_completes_an_incomplete_run` (exit 3 stays; noise claim still exit 1)
- `test_subset_report_review_stays_not_judged`
- `test_injection_and_other_fixture_decisions_do_not_change_the_gate`
- `test_two_runs_decisions_apply_per_run_and_unstable_still_listed`
- `test_same_inputs_give_identical_json_except_date`

Input failures (each exit 2, nothing written, one stderr line)
- `test_missing_report_exit_2_with_hint_to_run_levelc`, `test_report_not_json`, `test_report_without_tool_version_or_results`, `test_old_format_result_without_state_or_hit`, `test_unknown_tool_version`, `test_already_reviewed_report_refused`
- `test_decisions_missing_oversize_bad_json_wrong_version_unknown_key`
- `test_decision_word_must_match_kind`, `test_empty_reason_refused`, `test_duplicate_decision_refused`
- `test_decision_on_clean_item_or_met_fact_refused` (nothing to decide)
- `test_stale_anchor_regex_answer_hash_or_state_refused`
- `test_decision_for_unknown_fixture_run_or_index_refused`
- `test_review_flags_refuse_run_flags_and_each_other`, `test_decisions_without_review_refused`
- `test_review_needs_no_env_no_fixtures_no_cards` (empty env, nonexistent `--logs-dir`)
- `test_over_1000_decisions_refused`

Safety
- `test_reason_and_reader_are_printable_and_clipped_in_md` (control characters, injection-looking text in a reason is shown as data)
- `test_key_sentinel_never_appears_in_review_outputs` (sentinel in a stored answer is already redacted by C1; the review adds no new path; asserts stdout, stderr, json, md)
- `test_review_makes_no_socket_call` (patch `socket.socket` to raise)
- `test_regrade_then_review_keeps_valid_decisions_when_answer_and_state_unchanged`

Run as `python3 -B tools/test_levelc.py`; full suite `python3 -B -m unittest discover -s tools -p "test_*.py"`.

### 6. Files, in dependency order, and the procedure

1. `tools/levelc` (modify): add `eff_state` and `eff_fact` helpers and use them in `summarise` (no behaviour change without decisions); add `load_report_for_review`, `review_items`, `make_template`, `load_decisions`, `apply_decisions`, `render_review` (figure rows, decisions block, fix candidates), `run_review_template`, `run_review`; flags `--review`, `--review-template`, `--decisions`; exclusions in `validate_args`; dispatch in `main` before the card and fixture load; docstring paragraph and usage lines; `TOOL_VERSION` stays "1" (reports gain additive keys only; a reviewed report is refused as input to a review).
2. `tools/test_levelc.py` (modify): `ReviewTest` (section 5). The file count of `tools/state` does not change (file already exists).
3. `deck/eval/logs/README.md` (modify): two sentences: after a live run, `tools/levelc --review-template REPORT.json`, the reader fills decision and reason, `tools/levelc --review REPORT.json --decisions FILE.json` gives the reviewed verdict.
4. `dev/logs/<task>.md` (the lane's own log) and the manifest entry; `tools/` is a protected path, so the commit needs the allow-protected override as in L-2.

Not touched: cards, skills, `deck/index.jsonl`, fixtures, `dev/AUDIT.md`, ADRs, `README.md`, `CONTRIBUTING.md`, the workflow file. After the files: `tools/build.py`, `tools/export.py`, `tools/validate.py`, `python3 -B tools/test_levelc.py`, `tools/levelc --dry-run`, and a hand check that `--review` on a report built in a temp dir (no real run) exits as designed.

Procedure for the first live run (human or H on the host with the endpoint; not the M lane): (1) `tools/levelc --only fx-noise-daily-jobs` (the live check of path, key and seed); (2) the full run, `--runs 1`, then optionally `--runs 3` for stability; (3) `tools/levelc --review-template dev/logs/levelc-<date>.json`; (4) the H reader reads `dev/logs/levelc-<date>.md` (answers quoted) and fills `decision` and `reason` for each entry, nothing else; (5) `tools/levelc --review ... --decisions ...`; (6) the judgement page `dev/log-eval-levelc-judgement.md` states the target verdict from the reviewed figure, the regex-only figure, and the fix list (the candidates, plus card or skill findings), as the A and B pages did; a regex change goes through the AUDIT-logged review path.

### 7. Open risks and chosen readings

1. **What "the part after C1" is.** Reading chosen: none exists in the fix list; the follow-on is the reader review that C1 left out (L-1:19) and the mixed run needs. Alternative: the definition's "next" is the live run itself (a procedure, no code); section 6 includes it. Alternative: re-open the fixture regexes as a C3 (a further C2-style pass) after the first run; the fix candidates list is its input, so it stays a separate, later, human-gated task.
2. **Fact decisions in scope.** T167's mixed run names "a fact failed" as a reading trigger, so misses are in the template. Alternative: forbidden items only (smaller); then a too narrow fact regex can only be fixed by a regex change. Cost of including them: the reader can inflate the figure, so rescues and strikes are counted, printed and listed, and the regex-only figure stays in the report.
3. **Overriding a certain `hit`.** Allowed with a reason, flagged as a regex-too-broad candidate. Alternative: forbid it (a hit is final), which would force a regex change for N21 residual class 3 (a bare word that is not a claim) before the target can be met. The flagged override seemed the lesser harm.
4. **Rescue dependence exit code.** "MET only through n rescued facts" keeps exit 0. Alternative: exit 4 so a person looks twice. I kept 0 because the reader already decided; the line is printed and stored.
5. **One tool vs two.** See section 2; the alternative is `tools/levelc-review` plus a shared `_lib` verdict function, which I would take if the M lane finds `tools/levelc` over about 1,400 lines.
6. **Anchors across a regrade.** Decisions survive a regrade only when answer hash and state are unchanged; otherwise exit 2 and a new template. Alternative: key decisions by report hash (simpler, loses the survival).
7. **Who is "the reader".** The tool takes a free-text name and cannot check that it was the strongest tier; the judgement page states who read. The definition's "run by the strongest tier" is a procedure, not enforced.
8. **Unverified endpoint behaviour** (path, `seed`, key) stays as in L-1 risk 11; this part does not depend on it, and it is exercised offline only.
9. **Model non-determinism.** A review is bound to one report's stored answers; a re-run of the model gives new answers and needs new decisions. The `unstable` list and `--runs 3` are the cover.

## Checks

- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Sources read, with lines: `dev/log-inspection.md:61, 63, 65`; `dev/log-eval-report.md:8, 170-206, 227, 228, 232`; `dev/backlog/INDEX.md:139`; `dev/logs/N21-D.md:227-234`; `dev/logs/N21-handoff-1.md` (State, Traps); `dev/decisions.md:482-490`; `dev/logs/L-1.md:16-19, 210, 218`; `dev/logs/L-2.md` (deviations 1 to 10); `dev/logs/L-3.md` (fixes, observations); `tools/levelc` (`summarise` 686-735, `review_lines` 827, `run_regrade` 995, `main` 1098, exit constants 89); `tools/test_levelc.py` (helpers `synthetic`, `graded`, `FakeClock`, `FakeClient`, test classes).
- Files changed by this lane: `dev/logs/C2-D.md` only; no `__pycache__` or scratch created.

STATUS: DONE
cost: in=150000 out=14000 (estimate)

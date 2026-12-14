# N9-R: review of the check-kmsg extractor gate (B1, B2)

Reviewer: fresh session, tier H. Sources used: `git diff` of `tools/check-kmsg` and `tools/test_kmsg.py`, `dev/logs/N9-K.md`, `dev/logs/kmsg-check-n9-2026-12-14.{json,md}`, `dev/log-eval-report.md` lines 219 and 220 and section 2. No card, no tool and no test file was edited by me; only this log.

## Verdict

Code (B1, B2, the delta, the figures): approved. Tests: one gap, fix list F1 below (a test edit, not a code edit). Because acceptance asks that the tests cover the stated classes, the batch is "approved with fix F1 open"; F1 is small and needs no new review of the code.

## B1: matches the prescription

- Prescription: replace `<NAME>` and `0x<NAME>` by a variable token before the checks; keep rejecting arrow and pipe command forms.
- Diff: `PLACEHOLDER = (?:0x)?<[A-Za-z][A-Za-z0-9_]*>`, `substitute_placeholders` returns the text with `VAR`, and `is_message` calls it on the prefix-stripped text before the word-count, command-start, `|><`, ` -> ` and keyword checks. The reject lines are unchanged. `0x<OP>` is consumed whole.
- Run: the two section-2 examples (EXT4 line, nvme line with `0x<OP>`) pass `is_message`. `python3 -B -m unittest tools.test_kmsg`: 14 tests, OK.
- Not covered by the regex, noted only: a marker with a hyphen, space or digit first, such as `<dev-name>`, is not substituted and the span is still rejected by the `<` `>` rule. The prescription names `<NAME>` only.
- Side effect (the writer reported it, I confirmed it): `is_message` is shared by all topics, so a command with a placeholder and a program name not in `COMMAND_STARTS` now passes. In the 81 added records exactly four are commands: 3 `stress-ng ...` (performance) and 1 `valgrind ...` (process-core). All four have no source mapping, so every check is `not-checkable`; no wrong verdict, only noise. Left for a later item (add the two names to `COMMAND_STARTS`).

## B2: matches the prescription

- Prescription: for spans in kernel-log and system-log cards, accept any span of 3 or more words with a `sources.txt` family match; keep the keyword gate for unmapped ones.
- Diff: `span_is_message(text, topic, sources)` returns true when `is_message` is true, or when the topic (`card.path.parent.name`) is `kernel-log` or `system-log`, the substituted span has 3 or more words, and `pick_source` finds a family. Other topics and unmapped spans keep the old gate. `card_candidates` now takes `sources`; `main` passes it.
- Two extra rejects in the B2 branch (command start, `|><` or ` -> `) are stricter than the prescription and consistent with "keep rejecting command forms". Accepted.
- Observed: the 3-word floor admits fragments such as `kernel BUG at`, `journal superblock for`, `Shutting down filesystem`. That follows from the prescription; the writer counted such fragments in section 2 too. Their checks are real source lookups, so a `found` on a fragment is weak evidence. Reviewers of the next report should read those rows with that in mind.
- The family lookup in the gate uses the substituted text and the later check uses the raw text. For all 74 kernel-log and 3 system-log additions the raw text also maps to a source (list printed and read), so no accepted span ended as an unmapped record.

## The 49 to 130 delta: re-derived

Method: the HEAD extractor (`git show HEAD:tools/check-kmsg`, loaded as a module) and the working-tree extractor, both `card_candidates` over the 212 cards of `deck/cards`, compared by `(id, where, text)`.

- Old 49, new 130. Missing 0. Added 81. The candidate set of the new extractor equals the set of records in `kmsg-check-n9-2026-12-14.json`.
- Changed 0: for each of the 49 old records I re-ran the old `check_message` (offline, the real cache) for all 10 releases and compared result and detail with the new report: 0 differences. The diff does not touch `check_message`, `signature` or the matcher.
- The 81 added: 74 kernel-log body, 3 system-log body, 3 performance (stress-ng), 1 process-core (valgrind). 0 in symptoms. Of the 77 log-topic additions, 31 pass `is_message` (B1 substitution), 46 pass only through the B2 branch (44 kernel-log, 2 system-log). Report totals re-counted from the JSON: 130 messages, 41 cards, 1300 checks, found 435, changed 251, absent 163, not-checkable 451; they equal the md summary.

## Coverage figures: confirmed

Counting distinct backtick spans of 3 or more words per topic over the current 212 cards (my script, not the writer's):

| Set | N9-K figure | My recount |
| - | - | - |
| kernel-log, source-mapped: spans, before, after | 112, 19, 90 | 112, 19, 90 |
| system-log, source-mapped: spans, before, after | 3, 0, 2 | 3, 0, 2 |
| kernel-log, non-command spans: spans, before, after | 148, 22, 95 | 148, 22, 95 |
| system-log, non-command spans: spans, before, after | 26, 2, 4 | 26, 2, 4 |

Consistency with the section-2 baseline (about 21%, 18 of 85, on 60 cards, 19 kernel-log cards, 0 system-log): the baseline set is not recountable on the larger deck, and N9-K says so. The before-fix figures on the current deck (15% of all non-command spans, 17% of mapped spans, 0 system-log mapped) are the same order as the baseline and the 0 system-log result matches. The after figures are therefore the new level-B reach for the current deck, not a like-for-like change on the 60-card set. The 80% (mapped) is inflated a little by fragments (see B2); the unmapped spans remain B6.

## Tests: coverage of the stated classes

Mutation runs on a copy under `/tmp/opencode/n9r/mut` (removed at the end), each mutant run against the new test file:

| Mutant | Result |
| - | - |
| placeholder substitution turned into identity | 2 tests fail (placeholder spans, system-log span) |
| family match removed from B2 (always true) | 1 fails (unmapped kernel-log span) |
| topic gate removed from B2 | 1 fails (mapped span on another topic) |
| arrow reject only removed | no failure (the `>` in `->` is still rejected by the `|><` rule; the two rules overlap, harmless) |
| `|` removed from the `|><` rule, arrow rule kept | no failure: the pipe case is not caught by the tests |
| both `|><` and arrow rules removed | 1 fails (arrow and pipe test) |

Finding: the pipe case `line one | line two here` is rejected by the keyword gate anyway, so it does not test the pipe reject. A pipe form that a keyword would let through, `I/O error on <DEV> | tee out.txt`, returns true when the pipe reject is removed and false now. Acceptance requires that the pipe command form stays rejected, so this class is only partly covered.

## Fix list

- F1 (test, fixed by N9-FX, see the re-review section): in `test_arrow_and_pipe_command_forms_are_still_rejected` replace or add the pipe case with a text that has a keyword and a placeholder, for example `I/O error on <DEV> | tee out.txt`, so the test fails if the pipe reject is removed. Verified by the mutant above. No code change needed.
- Later, not in this batch: add `stress-ng` and `valgrind` to `COMMAND_STARTS`; consider whether `<dev-name>` style markers need the regex widened; B4, B5 stay out of scope (decisions entry 8).

## Not checked

The correctness of the 81 new check results beyond "same unchanged matcher, offline cache" (this review judges the gate, not each message). `tools/validate.py` and `tools/check-man --offline` were not run: no card or skill changed and I edited no tool.

Result (first review): gate B1 and B2 approved; delta 49 to 130 confirmed with 0 missing and 0 changed; figures confirmed; one test fix F1 was open, closed in the re-review below.

## Re-review (after N9-FX)

- Pipe case: `test_arrow_and_pipe_command_forms_are_still_rejected` now holds `error text -> another place`, `I/O error on <DEV> | tee out.txt` and `copy <DEV> -> /tmp/out`. The pipe case has a keyword (`error`) and a placeholder, so only the pipe reject stops it.
- Mutation re-run on a copy under `/tmp/opencode/n9r2` (removed): unmodified, 14 tests OK; `|` dropped from the `|><` rule, 1 failure (this test); only the arrow rule removed, no failure (the `>` rule overlaps, as before). F1 is killed by the mutant and the check is real.
- Scope: `git diff tools/check-kmsg` is unchanged in size and content of the lines I reviewed (41 changed lines; line 143 still `if any(ch in s for ch in "|><") or " -> " in s:`). `git diff tools/test_kmsg.py` is the 42 lines of N9-K with the single pipe case replaced; the other five new tests are as before. No other file under `tools/` changed. `python3 -B -m unittest tools.test_kmsg`: 14 tests, OK.
- Accepted as logged by N9-FX: a mutant that changes only the redundant guard inside `span_is_message` cannot fail a test, because `is_message` rejects first. Harmless, no action.

Re-review result: approved with F1 fixed. All acceptance items of the first review are now met.

STATUS: DONE
cost: in=75000 out=8000 (estimate)

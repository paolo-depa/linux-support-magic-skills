# N9-K: check-kmsg extractor gate, B1 and B2

Task N9-K (editor, tier M). Implements B1 and B2 of the T167 fix list
(`dev/log-eval-report.md` lines 219 to 220); no card was changed.

## Files changed

- `tools/check-kmsg`: B1 placeholder substitution and the B2 span gate.
- `tools/test_kmsg.py`: 6 new tests.
- `dev/logs/kmsg-check-n9-2026-12-14.json` and `.md`: offline re-report.
- this log.

## B1: placeholders are variable tokens

`PLACEHOLDER = re.compile(r"(?:0x)?<[A-Za-z][A-Za-z0-9_]*>")` (line 78) and
`substitute_placeholders` (line 125). `is_message` (line 134) now calls
`substitute_placeholders(strip_prefix(text))` before the word, command-start,
character and keyword checks; the `|`, `<`, `>` and ` -> ` rejects stay.

Check: `grep -n "PLACEHOLDER\|substitute_placeholders\|def is_message" tools/check-kmsg`
shows lines 78, 125 and 134; `python3 -B -m unittest tools.test_kmsg` passes
`test_placeholder_spans_are_messages` (the EXT4 and nvme examples of section 2,
including `0x<OP>`) and `test_arrow_and_pipe_command_forms_are_still_rejected`.

Side effect, reported not fixed: `is_message` is shared by every topic, so a
command whose program name is not in `COMMAND_STARTS` and that carries a
placeholder now passes. The re-report gains 3 `stress-ng` spans (performance)
and 1 `valgrind` span (process-core); they are visible in its Messages table.
Adding those two names to `COMMAND_STARTS` was outside the named edits.

## B2: mapped log spans need no keyword

`KERNEL_LOG_TOPICS = ("kernel-log", "system-log")` (line 81) and
`span_is_message` (line 154). `card_candidates` (line 300) now takes `sources`,
reads the topic as `card.path.parent.name`, and accepts a span when `is_message`
passes, or when the topic is a log topic, the substituted span has 3 or more
words, is not a command form, and `pick_source` finds a `sources.txt` family.
Unmapped spans and all other topics keep the old keyword gate.

Checks: `grep -n "KERNEL_LOG_TOPICS\|def span_is_message\|def card_candidates"`
shows lines 81, 154 and 300. Tests `test_mapped_kernel_log_span_without_keyword_is_a_candidate`
(`nf_conntrack: table full, dropping packet`), `test_mapped_system_log_span_without_keyword_is_a_candidate`
(`<FUNC>: <N> callbacks suppressed`), `test_unmapped_kernel_log_span_still_needs_the_keyword_gate`
and `test_mapped_span_on_another_topic_is_not_a_candidate` pass.

## Re-report and pre-existing records

Before control: the HEAD version of the tool, offline, over the current 212 cards
gave 49 messages and 490 checks (temporary output under `/tmp/opencode/n9k`,
deleted). `python3 -B tools/check-kmsg --offline --out dev/logs/kmsg-check-n9-2026-12-14`
gave 130 messages and 1300 checks.

Compared by `(id, where, text)`: all 49 pre-change records are present with
identical checks (0 missing, 0 changed); 81 records were added, all body spans.
The six section-2 example spans now present include `nf_conntrack: table full,
dropping packet`, the EXT4 and nvme placeholder lines, `Sense Key : <KEY>
[current]`, `Log I/O Error Detected.  Shutting down filesystem` and
`<FUNC>: <N> callbacks suppressed`.

The committed `kmsg-check-2026-11-30.json` is an early 2-record snapshot. Its
`Tainted P W O` record is identical in the new report. Its other record quotes
`unable to handle page fault for address`, which the card no longer contains; the
card now quotes `BUG: unable to handle page fault for address:`, and the new
report carries that text instead. The exact old text cannot reappear without
inventing a card quote.

## Coverage, before and after

T167 (section 2, 60 cards): about 21% (18 of 85) of quoted kernel-log messages
and 0 system-log quotes. The deck has since grown to 212 cards, so the 85 cannot
be recounted. Recomputed on the current deck, counting distinct 3+ word
backtick spans and the source-mapped subset of them (the checkable set):

| Topic | source-mapped spans | before | after |
| - | - | - | - |
| kernel-log | 112 | 19 (17%) | 90 (80%) |
| system-log | 3 | 0 (0%) | 2 (67%) |

Against all non-command 3+ word spans (unmapped and fragments included):
kernel-log 148 spans, 22 (15%) before and 95 (64%) after; system-log 26 spans,
2 (8%) before and 4 (15%) after. The gap in the second set is the 24 unmapped
families T167 names (B6, out of scope here).

## Verification

`python3 -B tools/validate.py`: 212 cards, 20 skills, 0 errors, 2 warnings (both
pre-existing: the debug-artifacts and live-system state-change warnings).

## Follow-up: N9-FX

The reviewer (N9-R) found that `test_arrow_and_pipe_command_forms_are_still_rejected`
did not exercise the pipe reject: its pipe case `line one | line two here` is
rejected by the keyword gate anyway. N9-FX replaced that literal with
`I/O error on <DEV> | tee out.txt` in `tools/test_kmsg.py`; nothing in this
lane's code changed. `python3 -B -m unittest tools.test_kmsg` passes 14 tests,
and the test fails when the pipe character is dropped from the `|><` rule in
`is_message`. Details in `dev/logs/N9-FX.md`.

STATUS: DONE
cost: in=32000 out=4500 (estimate)

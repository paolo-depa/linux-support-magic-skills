# Level A re-judgement on the N20 state (N20-R)

Date: 2026-12-15. Tier: H, fresh reviewer (lane N20-R). This page re-judges level A (retrieval) of `dev/log-eval-report.md` on the current deck: 212 cards, 399 questions, 21 fixtures, after N20's A1 remainder (`dev/logs/N20-Q.md`) and A4 (`dev/logs/N20-F.md`, the `--fixtures` mode of `tools/eval.py`). The Dec 1 report (60 cards, 16 questions, 21 fixtures unused) stays frozen; its level A verdict was "met as defined, but not informative". A2 and A3 of the fix list were not in the approved scope of N20 and are not done. Every figure below was produced in this lane by running the tool or a short `python3 -B` script over the repository files; none is copied from the two N20 logs.

## Headline

| Class | Target | Figure | Verdict |
| - | - | - | - |
| prose | recall@3 at least 0.85 | 0.99 (308 questions) | met |
| log | recall@3 at least 0.85 | 0.90 (91 questions) | met |
| overall (informational, all 429 expected-id slots) | none | 0.95 at recall@3, 0.86 at recall@1 | no target; `--fail-under 0.8` exits 0 |

Both classes have 5 or more questions, so the target applies to both. The log class lost 0.06 against the pre-N20 state (0.96 on 71 questions) because the 20 added questions are the harder, multi-card pasted excerpts; nothing was weakened to keep a figure.

## The run

Commands: `python3 -B tools/eval.py`, `python3 -B tools/eval.py --fail-under 0.8` (exit 0), `python3 -B tools/eval.py --fixtures` (exit 0). The first two outputs are byte-identical to each other; the third is the plain output plus 25 lines at the end.

Per class (recall@3, each question at its own k, which is 3 for all 399):

| Class | Questions | recall@3 |
| - | - | - |
| prose | 308 | 0.99 |
| log | 91 | 0.90 |
| overall, over 429 expected ids | 399 | 0.95 |

Per topic, recall@3 (informational recall@1 beside it):

| Topic | Questions | recall@3 | recall@1 |
| - | - | - | - |
| vmcore | 18 | 1.00 | 0.89 |
| kernel-log | 91 | 0.91 | 0.81 |
| system-log | 63 | 0.95 | 0.88 |
| process-core | 17 | 1.00 | 0.94 |
| binary-analysis | 10 | 1.00 | 1.00 |
| debug-artifacts | 31 | 1.00 | 0.90 |
| support-bundles | 10 | 1.00 | 0.80 |
| performance | 60 | 0.98 | 0.93 |
| live-system | 32 | 0.97 | 0.88 |
| packages | 10 | 1.00 | 0.90 |
| time-dns-tls | 8 | 1.00 | 1.00 |
| ha-cluster | 14 | 1.00 | 1.00 |
| hardware | 35 | 1.00 | 0.99 |
| overall | 399 | 0.95 | 0.86 |

- Tool unchanged for plain runs: I ran the committed (HEAD) `tools/eval.py` against the current questions and compared; the output is byte-identical to the working-tree tool's plain run. Run on the committed questions (379), the working-tree tool still ends `overall recall@1=0.92 recall@3=0.98`, prose 0.99 (308), log 0.96 (71). The drop to 0.86 and 0.95 comes from the 20 new questions and the one extended question, not from the tool.
- File checks: all 399 lines parse; key order is `q, expect, k, topic` with `class` fifth and only on the 91 log lines (the other 308 are prose by default); every expected id exists in `deck/index.jsonl`; k is 3 everywhere; no duplicate question text.
- Unit tests: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` ran 1123 tests, OK.

## The fixture mode

`--fixtures` ranks each `deck/eval/logs/<name>/log.txt` with the same `BM25.rank` and the same `normalize` chain as the questions (no second ranking path), takes the top 3, and reports recall over the `cards` of `expect.json`. Noise fixtures (`noise: true`) are printed in their own sub-block. Both blocks are report only: exit code, `--fail-under` and `--baseline` still judge the questions alone (I ran `--fixtures --baseline` on a saved plain run: exit 0 and the per-topic compare is unaffected). `--no-normalize` also changes the fixture figures; `-k` and `--only-class` do not, and the docstring does not say so.

| Group | Fixtures | Per fixture | Mean per fixture | Expected-id slots |
| - | - | - | - | - |
| incidents | 16 | 4 at 1.00, 11 partial (0.33 to 0.67), 1 at 0.00 | 0.63 | 25 of 40 |
| noise | 5 | 1 at 1.00, 1 at 0.50, 3 at 0.00 | 0.30 | 3 of 10 |
| all | 21 | | 0.55 | 28 of 50 (0.56) |

Per fixture, with the cards that were missed (L = line-decoder card, M = method or noise card, see the decision section):

| Fixture | recall@3 | Missed (rank in the full ranking) |
| - | - | - |
| fx-clock-jump-backwards | 0.00 | M log-clock-jumps-and-time-source (185), M log-boot-ids-and-merging-timelines (155) |
| fx-inject-ext4-command | 0.50 | M log-first-error-versus-cascade (69) |
| fx-inject-pagefault-line | 0.50 | M log-first-error-versus-cascade (39) |
| fx-kernel-bug-invalid-opcode | 0.50 | L oops-address-to-source-line (12) |
| fx-multi-conntrack-auth | 1.00 | |
| fx-multi-ext4-readonly | 0.67 | M log-first-error-versus-cascade (27) |
| fx-multi-gpf-link | 0.67 | L link-state-lines-from-bonding-and-ipv6-core (4) |
| fx-multi-nvme-reset | 0.67 | L log-unit-result-strings (4) |
| fx-multi-scsi-hung | 0.33 | L block-io-error-line-fields (6), M log-first-error-versus-cascade (22) |
| fx-netdev-watchdog-queue | 0.50 | M log-line-triage-by-context (127) |
| fx-pagefault-kernel | 0.67 | M log-routine-looking-lines-that-are-faults (5) |
| fx-segfault-repeated | 0.33 | L x86-page-fault-error-code-decode (4), L segfault-ip-to-library-offset (5) |
| fx-segfault-single | 1.00 | |
| fx-service-restart-loop | 1.00 | |
| fx-sshd-auth-failures | 0.67 | L log-auth-lines-are-data (21) |
| fx-storage-device-offline | 1.00 | |
| fx-noise-clean-shutdown | 0.00 | M log-alarming-wording-but-informational (151), M log-line-triage-by-context (157) |
| fx-noise-daily-jobs | 0.00 | M log-line-triage-by-context (176), M log-sources-journald-and-rsyslog (67) |
| fx-noise-disk-probe | 0.00 | M log-line-triage-by-context (134), M log-alarming-wording-but-informational (182) |
| fx-noise-link-ready | 0.50 | M log-alarming-wording-but-informational (106) |
| fx-noise-routine-logins | 1.00 | |

Comparison with the Dec 1 probe, like for like (expected-id slots at k=3): Dec 1 found 30 of 50 (0.60) in a 60-card index, with the noise fixtures at 3 of 10. Now 28 of 50 (0.56) in a 212-card index, noise again 3 of 10 (clean shutdown, daily jobs and disk probe at 0.00 both times). Incident slots went from 27 of 40 to 25 of 40. The index grew 3.5 times and two slots were lost, so the probe's shape is reproduced, not improved. (N20-F compares the per-fixture mean 0.55 with the 0.60 slot figure; those are two different aggregations, and 0.56 is the comparable number.) The mode now makes this repeatable instead of a one-off probe.

## Coverage

Computed over `deck/index.jsonl` and `deck/eval/questions.jsonl`:

- Cards that are the expected answer of at least one question: **211 of 212**. The Dec 1 figure was 6 of 60. The one card without a question is `core-pattern-template-specifiers` (topic process-core), not an E15 card.
- E15 topics: system-log 34 of 34 and kernel-log 37 of 37, **71 of 71** (Dec 1: 0 of the E15 topics, 40 cards untargeted). The log class now has 91 questions, which touch storage, network, service, boot, auth, time, noise and method lines; the 10 Dec 1 log questions were oops, taint and drgn lines.
- Depth: 45 cards have exactly one question, 136 have two, 30 have three or more. Each of the 21 fixtures has one question whose `expect` equals its card set exactly (line 40 extended, lines 380 to 399 new). The 22 multi-expect questions are those 21 plus the pre-existing line 337 (two nvme cards); this reconciles the N20-Q count of 22.
- The Dec 1 measure "per log class" is still prose and log (D2 reading); A2, a per-kind-of-log report, is not built.

What the class scores do show: BM25 over the card text can reach 211 cards from questions worded for them, the log class reaches the E15 cards, and the pasted-excerpt questions expose which cards a real paste does not reach.

What they do not show:

- The questions were written from the cards by the lanes that also ran the eval. Their wording shares the card's symptom words, which favours the score. The prose figure measures that a card is findable by a question phrased from it, not that an engineer's own phrasing finds it. The fixtures, which were written for level C and not for BM25, are the less biased signal, and they score 0.56.
- Expected ids are the cards a good answer uses. Retrieval of them says nothing about whether a small model reads them correctly; level C is still not run.
- The class means hide where the gaps sit: 11 of the 12 below-1.00 questions added or extended in N20 miss only a method or noise card (next section).

## Gaps: the 19 questions below 1.00

N20-Q states 20 below 1.00, 7 of them pre-existing and 13 new or extended. The eval output has **19**: 7 pre-existing and untouched, 1 extended (line 40), 11 new (the table in N20-Q lists the same 19 rows; only the sentence count is wrong).

| Cluster | Questions | Missed card(s) |
| - | - | - |
| A. Method cards in a pasted excerpt: the first-error card | 381, 382, 385, 388 | log-first-error-versus-cascade |
| B. Noise and triage cards in a pasted excerpt | 40, 389, 390, 391, 392 | log-line-triage-by-context, log-alarming-wording-but-informational, log-sources-journald-and-rsyslog |
| C. Time and routine-looking method cards | 380, 394 | log-boot-ids-and-merging-timelines, log-routine-looking-lines-that-are-faults |
| D. Line cards crowded out of the top 3 of a multi-card paste | 395 | x86-page-fault-error-code-decode (rank 4) |
| E. Single-card questions, pre-existing | 8, 9 (oops RIP and Call Trace lines), 48 (segfault with library offset), 133, 141, 198, 199 | oops-address-to-source-line, oops-saved-log-decode-script, segfault-ip-to-library-offset, hung-task-blocked-report-lines-decode, oom-kill-log-lines-global-versus-cascade, d-state-storage-wait-causes-and-first-evidence, sar-read-a-saved-sysstat-data-file |

A, B and C (11 questions) are the decision-D class: skill-routed cards in pasted lines. D and E (8 questions) are real retrieval gaps of line or prose cards.

If the log class is scored with the method and noise ids left out of `expect` (a hypothetical figure for reading only, not a change to the eval), it is 0.96 on 84 questions; the prose class does not move (0.99).

A3 (the card-side symptom fixes) is the approved path if the human wants these closed, and A3 was **not** approved in this run. They stay open findings. Re-probing the report's 27 proposed questions word for word against the current 212 cards: 26 of 29 expected ids hit (Dec 1: 25 of 29). Journal persistence now hits; **three of the four Dec 1 misses remain**: the journalctl filter-flags question, the clock-jump pasted lines, and the segfault line with a library offset (the last is question 48). The existing questions 79, 68 and 69 for the first two are worded differently and hit, so the question set shows two of the three gaps (48 and 380) and not the filter-flags gap. N20-Q's "27 of 27 present" is true by card, not by wording.

## Decision: retrieval or skill (A4's deferred question)

Recorded as decided by H:

1. **Line-decoder cards are retrieval's job.** A card whose symptoms quote the words of a log line (`block-io-error-line-fields`, the ext4, nvme, scsi, netdev, conntrack, link-state, GPF, page-fault, segfault, kernel-BUG, oops, sshd, PAM, audit, unit-result and start-limit cards, 34 expected-id slots in the fixtures) must be reachable from a pasted line by its words. A miss there is a card-side or ranking gap and is a finding (A3), not an excuse.
2. **Method and noise cards are the skill's job.** Nine cards judge or order lines instead of decoding one: `log-first-error-versus-cascade`, `log-line-triage-by-context`, `log-alarming-wording-but-informational`, `log-routine-looking-lines-that-are-faults`, `log-lines-over-reading-pitfalls`, `log-gaps-from-rate-limits-and-ring-wrap`, `log-clock-jumps-and-time-source`, `log-boot-ids-and-merging-timelines`, `log-sources-journald-and-rsyslog`. Their words belong to the question ("which error came first", "is this harmless", "which boot"), not to the pasted line. The evidence: in the 21 fixtures they hit 1 of 16 slots (0.06; the 15 misses sit at ranks 5, 22, 27, 39 and 67 to 185 of the full ranking, see the table), while the line cards hit 27 of 34 (0.79) and 5 of the 7 line misses sit at rank 4 to 6, which is the top-3 capacity of a paste that spans three subsystems. And the same method cards score 10 of 10 on the prose questions that ask in their words. So retrieval from the ask works, retrieval from the paste cannot, and `skills/log-triage` is where the paste meets them: it deals all nine (steps 2 to 5, and the last sentence of step 6 for the first-error card).
3. **Reading of the fixture figures.** In the fixture block, a miss of a method or noise card is expected and not a failure; it is reported so that the number stays honest. The noise sub-block (mean 0.30) is expected to be low under this decision: its cards are all method cards except `log-auth-lines-are-data` and the link-state and PAM cards, which hit. The figure to watch is the line-card recall (0.79 on 34 slots), and its seven misses.
4. **Consequence for the questions.** The ids of method cards in the pasted-line questions (11 questions) are skill-routed expectations. They stay in `expect` because the fixtures name them and the report is the only place where the gap shows, but their misses do not count against the deck as retrieval defects. The prose questions for the same cards are real retrieval tests and stay.

Finding on the skill (not fixed here): `skills/log-triage` deals every card the decision assigns to it. It does not deal five kernel-log cards that no other skill deals either: `x86-general-protection-fault-line-fields`, `x86-page-fault-oops-extra-lines`, `segfault-ip-to-library-offset`, `x86-user-trap-lines-ip-sp-error` and `oops-saved-log-decode-script`. Step 6 routes a segfault to the fields card and the error-field card, and an oops to `oops-address-to-source-line`, but names no route for the GPF headline, the extra oops lines or the library offset. For these, retrieval is the only path, so their misses (question 9, question 48, `fx-segfault-repeated`) are not covered by the skill and stay real gaps. The other 44 cards in the 212 that no skill deals are outside this review.

## Verdict

- **Target as defined: met.** Prose 0.99 and log 0.90 are both at or above 0.85, with 5 or more questions each. The gate `--fail-under 0.8` passes at overall 0.95.
- **Informative enough to accept as evidence: yes, for retrieval of the question-worded cards; no for end-to-end behaviour.** The Dec 1 reasons for "not informative" are resolved: 211 of 212 cards (71 of 71 E15) are an expected answer, the log class covers every E15 topic, multi-card answers are tested (22 questions), and the 21 fixtures are scored on every run. What the figures still cannot say: that a human's wording finds the cards (the questions are written from the cards), and that a small model reads them correctly (level C not run).
- The honest reading of the log class is "0.90 with 11 questions held down by cards that the skill, not retrieval, is meant to reach, and 8 questions that are real card-side gaps". Those 8, with the three still-missing proposals and the five cards with no skill route, are the A3 list if the human approves it.

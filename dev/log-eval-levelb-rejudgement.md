# Level B re-judgement on the N11 report (N12-B)

Re-run of the level-B judgement of `dev/log-eval-report.md` section 2, with the report written by the finished fix set B1 to B5. Sources: `dev/logs/kmsg-check-n11-2026-12-14.json` (130 messages, 7 tags, 910 checks), the pre-B3 baseline `kmsg-check-n10-2026-12-14.json`, the design `dev/logs/N11-D.md`. The original section 2 stays frozen; this page does not edit it.

## Method

- The 19 messages of the original table were mapped by exact card id plus quote text; each has exactly one record in both JSON files (the No 18 phrase has a sibling record with a `<COMM>[<PID>] ` prefix, same result).
- Every per-tag number below comes from a script over the JSON, not from the Markdown table. Re-deriving the N10 per-tag results for the 19 gives found 61, changed 42, absent 16, not-checkable 14 (133 pairs) and a raw 12 of 19, as in the original section 2: no mismatch.
- New classes, from N11-D: `found-words` = all literal words of the quote form one run inside one string of one source statement, run-time values left out (wording presence, weaker than the full quote). `unchecked` = the phrase has `...`, its head was not found as a quote, the tool gives no verdict.

## Counting rule

- found counts as a pass.
- found-words counts as a pass for the headline figure, with the strict figure printed beside it. Reason: the three messages it rescues (Nos 3, 12, 13) are deliberate shortenings in the cards that cannot match as a whole. No 3 drops `%pB [` and `]`; its full form `Kernel BUG at <SYMBOL> [verbose debug info unavailable]` is a sibling record of the same card, found at all 7 tags. Nos 12 and 13 are the start of a text that v4.18 builds from `BUG: unable to handle kernel %s at %px` plus a string argument of the same call; the detail shows the filled string. found-words does not prove the field order or the text around the quote.
- changed and absent at every tag: fail.
- not-checkable at every tag (no mapping or no source): fail, no verdict. Same convention as the original 12 of 19.
- unchecked at every tag: fail, no verdict. The phrase is no longer treated as a quote, so it is not a wrong verdict either. The no-verdict messages are also shown outside the denominator.
- A message passes when at least one of the 7 tags is a pass.

## Revised per-message table

Tag order: 4.18, 5.14, 5.15, 6.1, 6.4, 6.8, 6.12. F found, W found-words, C changed, A absent, N not-checkable, U unchecked.

| No | Card | Per-tag result | Verdict |
| - | - | - | - |
| 1 | block-io-error-line-fields | A F F F F F F | DRIFT (card states it) |
| 2 | block-io-error-line-fields | F x7 | STABLE |
| 3 | kernel-bug-at-line-and-report-fields | W x7 | STABLE (words); was ARTEFACT, resolved by B3 |
| 4 | kernel-taint-flags-decode | N x7 | ARTEFACT remains: no mapping; sample letters, not a message |
| 5 | link-state-lines-from-bonding-and-ipv6-core | F C C C C C C | DRIFT |
| 6 | link-state-lines-from-bonding-and-ipv6-core | F C C C C C C | DRIFT |
| 7 | link-state-lines-from-bonding-and-ipv6-core | C F F F F F F | DRIFT |
| 8 | link-state-lines-from-bonding-and-ipv6-core | F x7 | STABLE |
| 9 | link-state-lines-from-bonding-and-ipv6-core | F x7 | STABLE |
| 10 | netdev-watchdog-tx-queue-timeout | F F F F F A A | DRIFT |
| 11 | netdev-watchdog-tx-queue-timeout | A A A A A F F | DRIFT |
| 12 | oops-address-to-source-line | W C C C C C C | DRIFT; was ARTEFACT, resolved by B3 |
| 13 | oops-address-to-source-line | W C C C C C C | DRIFT; was ARTEFACT, resolved by B3 |
| 14 | oops-address-to-source-line | C F F F F F F | DRIFT |
| 15 | oops-address-to-source-line | A F F F F F F | DRIFT |
| 16 | segfault-line-fields-and-visibility | F x7 | STABLE |
| 17 | x86-general-protection-fault-line-fields | A F F F F F F | DRIFT; was ARTEFACT, resolved by B3 (macro join) |
| 18 | x86-user-trap-lines-ip-sp-error | U x7 | NO VERDICT: false `changed` x7 became `unchecked` x7; not a pass |
| 19 | crash-bootstrap-and-symbol-check | N x7 | ARTEFACT remains: crash-tool message, no kernel mapping |

Totals: STABLE 5 (Nos 2, 3, 8, 9, 16), DRIFT 11 (Nos 1, 5, 6, 7, 10, 11, 12, 13, 14, 15, 17), no verdict 3 (Nos 4, 18, 19). Before: STABLE 4, DRIFT 8, ARTEFACT 7. Mapping errors 0. Real card errors 0.

Which expected ARTEFACTs B3 resolved (checked against the 22 moved pairs, N10 to N11, among the 19): Nos 3, 12, 13 and 17 yes. No 18 only half: B3 removes the wrong verdict but gives none. I checked it by grep in the cache: v4.18 `traps.c` line 570 prints `general protection ip:`, without "fault"; v5.14 and v6.12 build the text from `%s%s ip:` and the `GPFSTR` macro far away. The card (line 39) says so. Nos 4 and 19 remain as expected, and 18 joins them. No found result changed anywhere among the 19.

## The level-B figure

| Rule | Passes | Denominator 19 | Denominator without no-verdict (16) |
| - | - | - | - |
| Original, N10 (found only) | 12 | 63% | - |
| N11, strict (found only) | 13 (not 3, 12, 13) | 68% | 13 of 16 = 81% |
| N11, found or found-words (headline) | 16 (all but Nos 4, 18, 19) | **84%** | 16 of 16 = 100% |

- Spec target: 100% of quoted messages found at one or more base tag. Not met on the raw tool figure: 16 of 19 (84%) under the stated rule, 13 of 19 (68%) strictly. It is met by every message the tool can judge, but only under the found-words reading, and the 3 messages without a verdict are 16% of the set.
- Manual settlement, unchanged: 18 of 19 are real text at one or more tag (No 4 prefix `Tainted: ` in `kernel/panic.c` at v4.18, v5.14, v6.12, re-checked; No 18 as above); No 19 cannot be checked here. All 18 kernel messages pass.
- Per tag, the 19 messages now read found 67, found-words 9, changed 26, absent 10, not-checkable 14, unchecked 7 (133). N10: found 61, changed 42, absent 16, not-checkable 14.

## The drift question

"Every drift recorded as a per-release row": still met, for 11 messages instead of 8 (the 8 of before, plus Nos 12, 13, 17). I re-read the cards for the new three: `oops-address-to-source-line` line 38 and `x86-general-protection-fault-line-fields` line 41 state the per-release wording by base tag. As in the original, it is prose bullets, not a table row.

- More messages are demonstrable by the tool: Nos 12 and 13 show found-words at v4.18 and changed at the other 6 tags; No 17 shows absent at v4.18 and found at the other 6. Before, these three were shown only by hand grep. The mechanism for 12 and 13 is weaker (wording presence); the other-six verdicts are real full-text mismatches.
- Not demonstrable by the tool: No 18 (the v4.18 line without "fault"), a hand grep.
- The oops card line 38 puts the change at 5.2, citing the tags v5.1 and v5.2. The tool can only show that v4.18 and v5.14 differ.

## Open items

- B6: 37 of 130 messages (22 cards) have no verdict at any tag. Of the 285 not-checkable checks, 231 are "no source mapping", 41 "too generic to have a signature", 13 "no cached source for v4.18". Nos 4 and 19 are in this group. The header of `tools/kmsg-check/sources.txt` was not re-read here (outside the task).
- B7: the v5.1 and v5.2 tags are not in the cache; the 5.2 boundary stays unverified (human decision D3).
- No 18 needs a decision: leave it as a hand-checked fact, or add a rule that checks the tail `ip:` plus the `%s%s` assembly. No tool rule can settle it today.
- The found-words reading is a policy choice: if the human wants the strict reading, the figure is 68%, and Nos 3, 12, 13 become "needs a reading" with the evidence above.
- Not repeated: fixtures (80 lines, results identical in N10 and N11) and the extractor reach (about one fifth of quoted messages).

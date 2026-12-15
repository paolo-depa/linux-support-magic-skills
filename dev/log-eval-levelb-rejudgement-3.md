# Level B re-judgement on the N15 report (N15-B)

This is the snapshot on the N15 report, the one that carries the D3 fetch results. `dev/log-eval-levelb-rejudgement.md` (N12 page, frozen on the N11 report) and `dev/log-eval-levelb-rejudgement-2.md` (N14 page, frozen on the N14 report) are not edited. Section 2 of `dev/log-eval-report.md` stays frozen too. Source of every number below: `dev/logs/kmsg-check-n15-2026-12-15.json` (139 messages, 7 tags, 80 fixture lines), read by a script, not from a summary.

## Method

- The 19 messages of the original table were mapped by exact card id plus quote text, as in the N12 and N14 pages. Each has exactly one record in the N15 JSON, with one check per tag (No 19: one check only).
- Classes: F found, W found-words (all literal words of the quote in one run inside one string of one statement; weaker than the full quote), C changed, A absent, N not-checkable, U unchecked (the tool gives no verdict).
- Cross-check: I compared the 19 records against the N14 JSON, check by check (tag, release list, result, detail). All 19 are identical. A full record-level comparison of the report, keyed by card id, place and quote for messages and by fixture and line for fixture lines, also finds no difference (see "What changed since the N14 snapshot").

## Counting rule

- found counts as a pass.
- found-words counts as a pass for the headline figure; the strict figure (found only) is printed beside it. The messages it rescues (Nos 3, 12, 13) are deliberate shortenings in the cards that cannot match as a whole.
- changed or absent at every tag: fail.
- not-checkable or unchecked at every tag: no verdict. It is not a pass, and it is shown outside the denominator.
- A message passes when at least one of the 7 tags is a pass.

## Revised per-message table

Tag order: 4.18, 5.14, 5.15, 6.1, 6.4, 6.8, 6.12.

| No | Card | Per-tag result | Verdict |
| - | - | - | - |
| 1 | block-io-error-line-fields | A F F F F F F | DRIFT (card states it) |
| 2 | block-io-error-line-fields | F x7 | STABLE |
| 3 | kernel-bug-at-line-and-report-fields | W x7 | STABLE (words) |
| 4 | kernel-taint-flags-decode | N x7 | NO VERDICT: no mapping; sample letters, not a message |
| 5 | link-state-lines-from-bonding-and-ipv6-core | F C C C C C C | DRIFT |
| 6 | link-state-lines-from-bonding-and-ipv6-core | F C C C C C C | DRIFT |
| 7 | link-state-lines-from-bonding-and-ipv6-core | C F F F F F F | DRIFT |
| 8 | link-state-lines-from-bonding-and-ipv6-core | F x7 | STABLE |
| 9 | link-state-lines-from-bonding-and-ipv6-core | F x7 | STABLE |
| 10 | netdev-watchdog-tx-queue-timeout | F F F F F A A | DRIFT |
| 11 | netdev-watchdog-tx-queue-timeout | A A A A A F F | DRIFT |
| 12 | oops-address-to-source-line | W C C C C C C | DRIFT |
| 13 | oops-address-to-source-line | W C C C C C C | DRIFT |
| 14 | oops-address-to-source-line | C F F F F F F | DRIFT |
| 15 | oops-address-to-source-line | A F F F F F F | DRIFT |
| 16 | segfault-line-fields-and-visibility | F x7 | STABLE |
| 17 | x86-general-protection-fault-line-fields | A F F F F F F | DRIFT |
| 18 | x86-user-trap-lines-ip-sp-error | U x7 | NO VERDICT: tool does not treat `...` phrase as a quote |
| 19 | crash-bootstrap-and-symbol-check | U (one check) | NO VERDICT: out of scope for kernel source (user-space `crash` message) |

Totals: STABLE 5 (Nos 2, 3, 8, 9, 16), DRIFT 11 (Nos 1, 5, 6, 7, 10, 11, 12, 13, 14, 15, 17), no verdict 3 (Nos 4, 18, 19). Identical to the N14 page, row by row. Mapping errors 0. Real card errors 0.

Per-tag pairs for the 19: 127, as in N14: found 67, found-words 9, changed 26, absent 10, not-checkable 7, unchecked 8.

## The level-B figure

| Rule | Passes of 19 | Passes of the 16 judgable |
| - | - | - |
| Headline, found or found-words | 16 (all but Nos 4, 18, 19) = **84%** | 16 of 16 = 100% |
| Strict, found only | 13 (not Nos 3, 12, 13) = 68% | 13 of 16 = 81% |

- No-verdict set: Nos 4, 18, 19 (3 of 19 = 16%).
- Unchanged against the N14 page: the 19 per-tag strings, the 127 pairs and the figures are re-derived from the N15 JSON and equal the N14 values (84% headline, 68% strict, 100% and 81% of the judgable).
- Spec target 100% of quoted messages found at one or more base tag: not met on the raw tool figure, met for every message the tool can judge only under the found-words reading. The 3 no-verdict messages are the gap.
- Manual settlement, unchanged: all 18 kernel messages are real text at one or more tag; No 19 is a `crash` tool message that this tree cannot check.

## B7 boundary, now verified at the source

The v5.1 and v5.2 tags are in the cache for the first time (D3 fetch). I grepped both copies of `arch/x86/mm/fault.c` myself (`grep -n "unable to handle"` and `grep -n "page fault for address"`):

| Tag | Line | Statement |
| - | - | - |
| v5.1 | 647 | `pr_alert("BUG: unable to handle kernel %s at %px\n",` with the next line choosing the run-time argument `address < PAGE_SIZE ? "NULL pointer dereference" : "paging request"` |
| v5.2 | 635 | `pr_alert("BUG: unable to handle page fault for address: %px\n",` (else branch of `if (address < PAGE_SIZE && !user_mode(regs))` at line 631) |

- v5.1 has no `page fault for address` text and no `kernel NULL pointer dereference, address` text. v5.2 has no `unable to handle kernel` text; its NULL branch prints `BUG: kernel NULL pointer dereference, address: %px` (line 632).
- Card claim (`deck/cards/kernel-log/oops-address-to-source-line.md`, Pitfalls, line 38): "Fault headline changed at 5.2, not 5.14", from the two `... at` headlines to `BUG: unable to handle page fault for address:` and `BUG: kernel NULL pointer dereference, address:`, source `arch/x86/mm/fault.c` at v5.1 and v5.2.
- Verdict: CONFIRMED. The boundary lies between v5.1 and v5.2, as the card says.
- The card was not changed and no `dev/AUDIT.md` entry is needed: the claim held.

## What changed since the N14 snapshot

- The report has 0 record-level changes against the N14 report. Messages: 139 records, 967 message-tag checks, found 389, found-words 164, changed 62, absent 82, not-checkable 250, unchecked 20, all as in N14. Fixtures: 80 lines, 362 checks, found 33, changed 85, absent 183, not-checkable 28, unchecked 33, all as in N14. Records added 0, removed 0, differing 0; the only difference between the two JSON files is the `date` field.
- Three rows of `tools/kmsg-check/sources.txt` are now confirmed in the cache at all 7 tags, two of them with a path correction: the martian row `net/ipv4/fib_frontend.c` to `net/ipv4/route.c` (`martian source %pI4 from %pI4, on dev %s`); the two TCP rows `include/net/tcp.h` to `net/ipv4/tcp.c` (`out of memory -- consider tuning tcp_mem` and `too many orphaned sockets`, both in `tcp_check_oom`). All three rows now name the file that formats the text.
- Why no figure moves: no record in the N15 JSON has the source `net/ipv4/route.c` or `net/ipv4/tcp.c`, and the string "martian" does not occur in it at all. No quoted span or fixture line matches the three rows: the martian and TCP card spans do not pass the extractor gate as quotes. So the D3 fetch changed the mapping table and the B7 verdict, but no figure.
- The v5.1 and v5.2 tags are in the cache for the first time; the 7 base tags stay the only ones the tool checks.

## Open items

- B6 remainder: closed as far as the three rows go (confirmed, path-corrected, see above). The remaining no-verdict set is unchanged: 35 of 139 messages (20 cards) have no verdict at any tag. Of the 250 not-checkable checks, 196 are "no source mapping", 41 "too generic to have a signature", 13 "no cached source for v4.18" (re-derived from the N15 JSON).
- B7: closed. The 5.2 boundary of the oops headline is verified at the source (section above); the claim held.
- No 18 needs a decision: leave it as a hand-checked fact, or add a rule that checks the tail `ip:` plus the `%s%s` assembly.
- The found-words reading is a policy choice: under the strict reading the figure is 68% and Nos 3, 12, 13 become "needs a reading".
- Not repeated: the extractor reach (about one fifth of quoted messages, original section 2).

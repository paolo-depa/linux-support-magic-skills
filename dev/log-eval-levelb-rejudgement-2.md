# Level B re-judgement on the N14 report (N14-B)

This is the snapshot on the N14 report. `dev/log-eval-levelb-rejudgement.md` is the N12 page, frozen on the N11 report; it is not edited. Section 2 of `dev/log-eval-report.md` stays frozen too. Source of every number below: `dev/logs/kmsg-check-n14-2026-12-14.json` (139 messages, 7 tags, 80 fixture lines), read by a script, not from a summary.

## Method

- The 19 messages of the original table were mapped by exact card id plus quote text, as in the N12 page. Each has exactly one record in the N14 JSON, with one check per tag (No 19: one check only, see below).
- Classes: F found, W found-words (all literal words of the quote in one run inside one string of one statement; weaker than the full quote), C changed, A absent, N not-checkable, U unchecked (the tool gives no verdict).
- Cross-check: I compared the 19 records, tag by tag, against the N11 JSON (the N12 basis) and the N13 JSON. Only No 19 differs.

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

Totals: STABLE 5 (Nos 2, 3, 8, 9, 16), DRIFT 11 (Nos 1, 5, 6, 7, 10, 11, 12, 13, 14, 15, 17), no verdict 3 (Nos 4, 18, 19). Same as N12. Mapping errors 0. Real card errors 0.

Per-tag pairs for the 19, now 127 (N11: 133): found 67, found-words 9, changed 26, absent 10, not-checkable 7, unchecked 8. The only change is No 19: 7 not-checkable pairs became 1 unchecked pair.

## The level-B figure

| Rule | Passes of 19 | Passes of the 16 judgable |
| - | - | - |
| Headline, found or found-words | 16 (all but Nos 4, 18, 19) = **84%** | 16 of 16 = 100% |
| Strict, found only | 13 (not Nos 3, 12, 13) = 68% | 13 of 16 = 81% |

- No-verdict set: Nos 4, 18, 19 (3 of 19 = 16%).
- Unchanged against the N12 page: 84% headline, 68% strict.
- Spec target 100% of quoted messages found at one or more base tag: not met on the raw tool figure, met for every message the tool can judge only under the found-words reading. The 3 no-verdict messages are the gap.
- Manual settlement, unchanged from N12: all 18 kernel messages are real text at one or more tag; No 19 is a `crash` tool message that this tree cannot check.

## What changed since the N11 snapshot

- No 19 (`WARNING: kernel version inconsistency between vmlinux and dumpfile`): was N x7, now one `unchecked` check with the detail "user-space tool (crash) message, not kernel source; read it by hand". This is the B8 fix: the tool now labels the span out of scope itself. It is still no pass (no kernel source), so it stays in the no-verdict set and the figures do not move.
- Four command records left the report: `stress-ng` x3 (cpu, vm, hdd forms) and `valgrind` x1. This is report hygiene (N13 report 143 messages, N14 report 139); the message not-checkable checks fell from 285 to 250. None of the four is among the 19.
- Verified, not assumed: against N11, all other 18 of the 19 have the same result at every tag. The N11 to N14 report also gained 13 records from the B6 sources rows (bonding and addrconf x3, nvme `PCI_STATUS read failed`, NX/SMEP/IDT lines x5 in two cards, XFS reason words x4); none is among the 19, so 130 - 4 + 13 = 139.
- Fixtures: 80 lines, not re-judged here. Their checks moved only from not-checkable to absent (49 to 28, absent 162 to 183), by the same B6 rows.

## Open items

- B6, remainder: 35 of 139 messages (20 cards) have no verdict at any tag. Of the 250 not-checkable checks, 196 are "no source mapping", 41 "too generic to have a signature", 13 "no cached source for v4.18". Strings whose file is not cached (for example `TCP: out of memory` and the martian line) wait for the human fetch, decision D3.
- B7: the v5.1 and v5.2 tags are not in the cache; the 5.2 boundary of the oops headline stays unverified (decision D3).
- No 18 needs a decision: leave it as a hand-checked fact, or add a rule that checks the tail `ip:` plus the `%s%s` assembly.
- The found-words reading is a policy choice: under the strict reading the figure is 68% and Nos 3, 12, 13 become "needs a reading".
- Not repeated: the extractor reach (about one fifth of quoted messages, original section 2).

# FU-1: T068 fixes (sysrq, ipmi-bmc)

## Changes

### sysrq-letters-that-crash-sync-remount-or-reboot
- front matter `tools`: `[sysrq]` -> `[echo]`; the only Commands row leads with `echo`, and `sysrq` is not a binary. No `tool:` key set, so `verified: unverified` stays the lowest tag over the row.
- Summary: rewritten so it holds for all four letters (`c` and `b` end the session by panic or restart; `e` and `i` kill almost every process, sshd included). Two sentences.
- Details, effects line: "all seven tags" replaced by the explicit kernel versions checked (v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12), so the card stands alone.
- Details, mask line: "host proc_sys_kernel(5)" -> "proc_sys_kernel(5) man page" (wording only, same values).
- Details, REISUB and loglevel lines: "cached" / "the cache" -> "sysrq.c" (internal cache names removed; same claims). `f` message: source tag dropped from the line (sysrq.c is named on the effects line).
- Pitfalls: "in the cached file" -> "in sysrq.c"; `k` target sentence shortened to "`k` targets `fg_console`, not the writing session." (the CONFIRM line still names the foreground virtual console).
- Letters, mask bits and message strings: unchanged.

### ipmi-bmc-in-band-access-and-sel-read-first-pass
- not fixed: the three fixes do not fit the 700-token limit. The `sources` key alone costs about 73 tokens, the two if-lines about 60 and the symptom change about 20, which would take the card from 692 to about 850 tokens. Getting back under 700 needs cutting about 150 tokens of Details, Pitfalls and Related text, which changes meaning. The card was reverted to its original text (692 tokens, no edits kept). A split into two cards would need a new card id and is out of this lane.
- Tags, commands and the claim text were not touched.

## Checks
- `tools/room` sysrq-letters-that-crash-sync-remount-or-reboot.md: before 696, after 698 tokens (room700: 2).
- `tools/room` ipmi-bmc-in-band-access-and-sel-read-first-pass.md: before 692, after 692 tokens (unchanged, not fixed).
- `python3 -B tools/validate.py 2>&1 | tail -1`: `212 cards, 20 skills: 5 errors, 2 warnings`. The errors are the generated copies that differ from their source card (sysrq reference copy in skills/kernel-hang-analysis, and the nfs and sosreport copies from other lanes) plus deck/index.jsonl out of date. These are expected until tools/build.py and tools/export.py run in the later lane. No validation error names a card-level rule for either of my cards.

STATUS: DONE
cost: in=45000 out=6000 (estimate)

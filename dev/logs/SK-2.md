# SK-2: fresh review of D1 + LK2 + HY (skill fixes + hygiene)

## Verdict
`fixed` - D1, LK2 and the HY deletions are correct as applied; three small map-text defects (stale oops-triage figure, stale blocked lines, stale count line) and the missing log-triage entry were fixed in dev/skill-map.md.

## Checks
- D1 (user-core-analysis): pointer is at step 4, the first gdb step (steps 1 to 3 run no gdb), worded like binary-reverse-engineering step 2 ("First `references/debuginfod-urls-...md`, before gdb. Then ..."). references.txt has the new id last; `cmp` of the reference copy against `deck/cards/**/debuginfod-urls-make-analysis-tools-contact-servers.md`: identical. The CONFIRM line is intact in step 6 (one in the workflow, one in the generated Rules, as before; not duplicated). The `unverified` line is intact (step 7 and Rules). Body measured with `split_front_matter` + `lib.tokens`: 988 (under 1000). The other edits are wording trims only; no card id was dropped from the workflow.
- D1 gotcha deletion ("Frames without libraries: gdb-core-missing-libraries-and-sysroot"): small loss, accepted. The card is still named in step 4 and still listed in Cards dealt, so the gotcha was not the only pointer. What is lost is the symptom label ("frames without libraries"), which step 4 does not carry. If a later task gets headroom, restore the gotcha. No change needed now.
- LK2 (kernel-oops-triage): the diff matches LK-1's specified strings exactly (step 1 "`#PF`, panic or lockdep line"; the step 2 sentence verbatim; description "kernel-mode page fault, panic, lockdep splat or a Tainted flag:" in references.txt and front matter; the two ids inserted after `x86-page-fault-oops-extra-lines`). Both new reference copies are `cmp`-identical to their cards. Body measured: 974 (the LK-1 figure; room whole-file 1094). The two accepted gaps are absent: no kallsyms card and no lockdep route in log-triage (grep of both SKILL.md).
- HY: all 24 skills' `Hand now` figures recomputed (index tokens summed over references.txt ids). 23 of 24 map entries matched, including the 19 refreshed ones (spot checks: performance-measurement 12/7283, stuck-process-debugging 9/5675, access-control-forensics 8/4759) and the 4 added entries (debug-artifact-building 15/9064, user-core-analysis 21/12949, binary-reverse-engineering 13/7974; kernel-oops-triage see Fixes). The six deleted files (20261215-0e26df3c, 0f62210f, 2914d83f, 4519700c, 513b9b70, fc704fe4) are the six all-family `x86-64-syscall-registers-at-a-crash` row 3 results named by the N19 handoff ("three from the N17 run, three from N18-AP"; N25 handoff lists them as the open "six orphan" lines): ids confirmed in N17-R2/N17-E (4519700c, 2914d83f, 0f62210f) and N18-AP/N18-V (fc704fe4, 0e26df3c, 513b9b70). `python3 -B tools/lab verify --all | tail -2`: `--- lab verify: 573 result(s), 0 problem(s)`.
- End to end: `tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`. `tools/skeleton --check`: `23 skills, up to date`. `tools/room` on user-core-analysis 1111 and kernel-oops-triage 1094 whole-file (validator body 988 and 974, both under 1000). Suite: `Ran 1157 tests` / `OK`.
- Scope: git status shows only the batch paths plus the C-lane files (tools/check-kmsg, tools/test_kmsg.py, dev/logs/C-1.md, C-2.md) and dev/logs/U-1.md, left alone.

## Fixes applied
All in dev/skill-map.md.
- Entry 26 `kernel-oops-triage`, "Hand now": before `10 cards, 6224 tokens.`; after `12 cards, 7373 tokens.` (HY-1 ran before LK-2 dealt the two lockdep cards; recomputed from the index).
- Entries 8, 9, 10, 11, 15 (performance-measurement, bpftrace-bcc-tracing, benchmarking, procfs-sysfs-inspection, package-and-livepatch-forensics), "Cards still missing" and "Verdict" lines: before they named T101/T102, T103, T104, T105, T122 as missing and the verdict `**blocked**` (empty hand). After: `none; the T10x cards are dealt (N cards)` (fio and sysfs cards noted as still postponed with T100) and `**built and reviewed** (T107/T108/T109/T110/T127, T076-e10 or T076-e11)`. Evidence: skills exist with 12/5/4/4/5 cards equal to the task card counts; the T076-e10 and T076-e11 logs give `fixed` for all five.
- New entry 29 `log-triage` (18 cards, 11111 tokens, recomputed), in the same format as HY-1's added entries, verdict "not assessed in this map".
- Verdict count line: before `can start now 6, partly 10, blocked 7 (total 23).`; after `can start now 7, partly 5, built and reviewed 7, not assessed 5, blocked 0 (total 24).` (tallied from the entries' verdict lines after the fixes above).

## Observations
- The verdict count line stays where it is: it ends section 1 after the last entry, which is the natural place for a tally. Not a defect; HY's "odd placement" and "after 27 entries" do not apply (the map has 24 entries, numbered 1, 2, 6 to 22, 25 to 29 after older drops).
- Five other skills (stuck-process-debugging, systemd-investigation, access-control-forensics, time-dns-tls, vendor-escalation-package) still carry "partly" verdicts and "Cards still missing" lines that name tasks now built (T106, T120, T121, T123, T124). Their figures are right; the text was left (outside the five named) and is the same kind of staleness.
- The map header still says it covers 105 cards in 7 topic folders (section intro, dated 2026-12-02); stale, left.
- The gotcha D1 removed in user-core-analysis can return when the skill gains headroom.
- A lockdep splat has no route in log-triage and the kallsyms card has no home; both are the accepted LK-1 gaps.

STATUS: DONE
cost: in=150000 out=14000 (estimate)

# WF-L placeholder definitions in 15 cards, faillock confirmation, topic re-check proposal (16 cards)

Lanes: L1, L2, L3, F.

## Lane L1

Task WF-L, lane WF-L1, writer tier M. Scope: the cards 1 to 5 of the placeholder-warning list, sorted by id:
asan-report-decode, coredumpctl-find-and-extract-a-core, faulting-instruction-to-fault-address,
gdb-core-threads-and-frames, journald-corrupt-journal-files-verify-and-read. No other card touched.

Facts used: the cards themselves and dev/decisions.md entry 16 (a placeholder is defined on a Summary or
Details line, or on a plain line of `## Commands` before the table).

## asan-report-decode

Placeholders fixed: `<SRC>` (and `<BIN>` on the same moved line). Cause: the definition line sat after the
`CONFIRM WITH HUMAN` line, which is the placeholder's first occurrence.

- Old order: `CONFIRM WITH HUMAN: this builds and runs `<SRC>` with its own side effects; never a customer binary on a production host.` then `` `<SRC>` is the reproducer source, `<BIN>` the executable. ``
- New order: `` `<SRC>` is the reproducer source, `<BIN>` the executable. `` then the same `CONFIRM WITH HUMAN` line, unchanged.
- The definition line is moved unchanged (pure move, no characters added or removed).
- Tokens: 699 before, 699 after. Over 650; noted. Under the 700 cap.
- `git diff --stat`: 1 file changed, 2 insertions(+), 2 deletions(-) (the two lines swapped).

## faulting-instruction-to-fault-address

Placeholders fixed: `<BIN>`, `<CORE>`, `<REG>`. Cause: the single definition line sat after the Commands table.

- Old position: definition line `` `<BIN>` is the executable, `<CORE>` its core, `<REG>` a register in the operand. Never run a customer's crashed program. `` after the last table row.
- New position: the same line, unchanged, on the plain line directly after `## Commands` and before the table.
- Pure move, no characters added or removed.
- Tokens: 699 before, 699 after. Over 650; noted. Under the 700 cap.
- `git diff --stat`: 1 file changed, 4 insertions(+), 4 deletions(-) (two hunks).

## journald-corrupt-journal-files-verify-and-read

Placeholder fixed: `<SIZE>`. Cause: the card did define it, but in a form the lint does not accept
("takes", not a definition marker); the first use is inside `--vacuum-size=<SIZE>` on the `CONFIRM` line.

- Old line: `CONFIRM WITH HUMAN: `--vacuum-size=<SIZE>` (`<SIZE>` takes K, M, G or T suffixes) deletes the oldest archived files and cannot be undone.`
- New line: `CONFIRM WITH HUMAN: `--vacuum-size=<SIZE>` (`<SIZE>` is a size that takes K, M, G or T suffixes) deletes the oldest archived files and cannot be undone.`
- Only the parenthetical is reworded to carry the marker; the command, the suffix fact and the rest of the line are unchanged.
- Tokens: 694 before, 698 after. Over 650; noted. Under the 700 cap.
- `git diff --stat`: 1 file changed, 1 insertion(+), 1 deletion(-).
- Validate note: this card is dealt into `skills/support-archive-reading` and `skills/systemd-investigation`, so
  `tools/validate.py` now reports 2 errors ("differs from its source card; run tools/build.py") on those generated
  copies. `tools/build.py` writes files outside this lane's allowed set and the writer template forbids it, so it is
  left to the orchestrator's check chain. The card itself validates: its `placeholder` warning is gone, no new warning.

## coredumpctl-find-and-extract-a-core

Placeholders fixed: `<PID>`, `<FILE>`. Cause: both first uses are on Details lines; `<PID>` had only
"(from `list`)" and `<FILE>` only the `-o` mention, forms the lint does not accept.

- Old line 1: `- Match by `<PID>` (from `list`), COMM (no slash), EXE (has a slash) or `NAME=value`; no match gives a non-zero exit.`
- New line 1: `- Match by `<PID>` from `list`: COMM (no slash), EXE (has a slash) or `NAME=value`; no match gives a non-zero exit.`
- Old line 2: `- `dump` writes the core to stdout or to `-o <FILE>`; `debug` starts gdb by default.`
- New line 2: `- `dump` writes the core to stdout or to `-o <FILE>`: the path; `debug` starts gdb by default.`
- Only the two Details lines change; `-2` and `+10` characters, all from the card's own text (the pid comes from
  `list`; `<FILE>` is the path `dump -o` writes the core to). No command, tag, risk, table row or other line touched.
- Tokens: 698 before, 700 after (at the cap, not over it). Over 650; noted. The `<FILE>` definition is the short
  "`: the path`" because a fuller "the output path" would make the card 701 and fail the hard limit.
- `git diff --stat`: 1 file changed, 2 insertions(+), 2 deletions(-).

## gdb-core-threads-and-frames

Placeholder: `<N>`. No definition sentence exists anywhere in the card: line 26 uses it in `Thread <N> (...)`,
line 27 in `thread <N>` / `frame <N>`, and "`0` being the innermost" defines the frame level, not `<N>`.
The card is at 696 tokens (2436 characters, 14 characters below the hard 700 cap), so even the shortest
accepted definition ("`<N>` is a number", 17 characters with its separator) pushes it over 700.

- needs a fact: gdb-core-threads-and-frames — the definition of `<N>` (a thread or frame number gdb prints) is not
  in the card's own words, and one cannot be added within the 700-token cap. Card left unchanged, no edit, no diff.
- Tokens: 696 before, 696 after. Over 650; noted.

## Final check

- `tools/validate.py` on the five cards: the `placeholder` warning is gone for asan-report-decode,
  coredumpctl-find-and-extract-a-core, faulting-instruction-to-fault-address and
  journald-corrupt-journal-files-verify-and-read; gdb-core-threads-and-frames keeps its `<N>` warning
  (logged above as needs a fact).
- Errors from this lane: 2, both "differs from its source card; run tools/build.py" on the generated skill copies of
  journald-corrupt-journal-files-verify-and-read (`skills/support-archive-reading`, `skills/systemd-investigation`).
  `tools/build.py` writes outside this lane's allowed files, so it is left to the orchestrator's check chain.
  The other 3 errors in the same run belong to cards other lanes are editing right now
  (log-audit-record-fields, log-journalctl-previous-boot-and-saved-journal) and are not mine.
- Diffs are placeholder definition moves or adds only: 0-character moves for asan-report-decode and
  faulting-instruction-to-fault-address, one reworded parenthetical for journald-corrupt-journal-files-verify-and-read,
  two reworded Details lines for coredumpctl-find-and-extract-a-core, no edit for gdb-core-threads-and-frames.
- `git diff --stat`, my slice: asan-report-decode 2+/2-, faulting-instruction-to-fault-address 2+/2-,
  journald-corrupt-journal-files-verify-and-read 1+/1-, coredumpctl-find-and-extract-a-core 2+/2-, gdb none.
- Changed files: only those four cards. No card over 700 tokens (highest 700, coredumpctl-find-and-extract-a-core).
- Temp files: none created inside the repository; every python call used PYTHONDONTWRITEBYTECODE=1. A stray empty
  `WF.md` under /tmp/opencode/WF-L1 was created by a redirection slip and deleted straight away.

Result: 4 of 5 cards fixed; gdb-core-threads-and-frames logged as needs a fact.

lane-cost: in=48000 out=6000 (estimate)

## Lane L2

Slice (distinct card ids from `tools/validate.py` placeholder warnings, sorted by
id, entries 6-10): kernel-bug-at-line-and-report-fields, log-audit-record-fields,
log-boot-ids-and-merging-timelines, log-journalctl-previous-boot-and-saved-journal,
strace-last-syscalls-before-a-crash. Lanes WF-L1 (1-5) and WF-L3 (11-end) take the
rest.
Fact sources: the cards themselves; dev/decisions.md entry 16 (a placeholder is
defined before the table). Every edit is a definition move; no command, tag,
risk, table row or other line was changed. All cards already sit above 650 tokens.

## kernel-bug-at-line-and-report-fields
Placeholder fixed: `<LOG>` (used in the Commands table before its definition line,
which sat after the table).
Old position: `` `<LOG>`: a saved kernel log file. `` after the table.
New position: the same line moved to a plain line of `## Commands` before the
table.
Tokens: 688 -> 688.
Tool: `tools/validate.py` shows no error and no placeholder warning for this card
(only the pre-existing over-600-token warning). This card has no skill reference.
diff: `kernel-bug-at-line-and-report-fields.md | 4 ++--` (2 insertions, 2 deletions).

## log-audit-record-fields
Placeholder fixed: `<ID>` (first used in Details inside `-a <ID>` before its
definition bullet, which sat later).
Old position: the definition bullet `` - `<ID>` is the event id; ... `` sat after
the "that head" bullet.
New position: the same bullet moved to the first line of `## Details`, before the
first use; the "ausearch(8) ... / that head ..." pair stays adjacent.
Tokens: 691 -> 691.
Tool: `tools/validate.py` no longer shows the `<ID>` placeholder warning for this
card; no new warning (only the pre-existing over-600-token warning). The global
run shows one generated-reference error for this card (see Lane note).
diff: `log-audit-record-fields.md | 2 +-` (1 insertion, 1 deletion).

## log-journalctl-previous-boot-and-saved-journal
Placeholder fixed: `<BOOT_ID>` (first used in the `## Summary` sentence, before its
definition bullet in `## Details`).
Old line (in Details): `` - `<BOOT_ID>` is the 32-character id from `--list-boots`; `-b 1` is the first boot. ``
New lines: the definition clause moved up as the first `## Summary` line
(`` `<BOOT_ID>` is the 32-character id from `--list-boots`. ``); the Details bullet
keeps only `` - `-b 1` is the first boot. ``.
Tokens: 657 -> 657.
Tool: `tools/validate.py` no longer shows the `<BOOT_ID>` placeholder warning for
this card; no new warning (only the pre-existing over-600-token warning). The
global run shows two generated-reference errors for this card (see Lane note).
diff: `log-journalctl-previous-boot-and-saved-journal.md | 3 ++-` (2 insertions, 1 deletion).

## log-boot-ids-and-merging-timelines
Needs a fact: `<BOOT_ID>` and `<GLOB>` are both flagged, but the card has no
definition line for either (no `- <BOOT_ID> is ...` / `- <GLOB> is ...`; it only
uses them inline in `-b <BOOT_ID>` and `--file=<GLOB>`). No definition text exists
to move, and there is no token headroom to add one (~686 tokens, 52 characters
below the 700 hard limit). Per the task rule nothing was invented; the card is
left unchanged. Follow-up: a human supplies the definitions (boot id from
`--list-boots`; the glob of journal files to read).
Tokens: 686 -> 686 (unchanged).
Tool: `tools/validate.py` still shows the two placeholder warnings; this is the
logged `needs a fact` case.
diff: none (card unchanged).

## strace-last-syscalls-before-a-crash
Needs a fact: `<PID>` and `<SUMMARY_FILE>` are both flagged, but the card has no
definition line for either (only `<PID>` inside `<PREFIX>.<PID>` and `-p <PID>`,
and `<SUMMARY_FILE>` only in the `strace -c -o <SUMMARY_FILE>` row). No definition
text exists to move, and there is no token headroom to add one (~693 tokens, 27
characters below the 700 hard limit). Per the task rule nothing was invented; the
card is left unchanged. Follow-up: a human supplies the definitions (process id
of one `-ff` output file; the `-c` summary output file).
Tokens: 693 -> 693 (unchanged).
Tool: `tools/validate.py` still shows the two placeholder warnings; this is the
logged `needs a fact` case.
diff: none (card unchanged).

## Lane note on generated skill references and the global error count
Three of the fixed cards are mirrored byte-for-byte into generated skill
references (`skills/<skill>/references/<id>.md`); `tools/validate.py`
(`check_skill_copies`) compares each copy to its card. After a card edit the copy
differs and validate reports `differs from its source card; run tools/build.py`.
Those generated files are not part of a card task: `dev/backlog/templates/commit.md`
stops when `skills/*/references/` is among a task's paths, and `dev/lane-brief.md`
routes them through their own entry. So I did NOT edit them; the copies are
regenerated by that separate build entry. Consequently the global run is not at 0
errors while the references are stale:
- my slice contributes 3 such errors: access-control-forensics (log-audit),
  support-archive-reading and systemd-investigation (log-journalctl);
- 2 further errors are lane WF-L1's card `journald-corrupt-journal-files-verify-and-read`
  (its references not yet refreshed); not my slice, not touched.
Every card-level check of my slice passes: for the 3 fixed cards the placeholder
warning is gone and no new warning was added; cards 8 and 10 are logged as
`needs a fact`. No card is over 700 tokens.
If the orchestrator wants `tools/build.py` to run before the final validate, my
card edits are ready for it (and I made no reference edits that would conflict).

Result: 3 cards fixed (6, 7, 9), 2 logged needs a fact (8, 10); no card edited
outside deck/cards/ or the log.

lane-cost: in=54000 out=9000 (estimate)

## Lane L3

Task WF-L. Lane WF-L3. Scope: the cards at positions 11 to 15 of the
alphabetically sorted list of cards with a `placeholder-defined` warning
(WF-L1 took 1-5, WF-L2 took 6-10). Sorted id list and my slice:

1 asan-report-decode, 2 coredumpctl-find-and-extract-a-core,
3 faulting-instruction-to-fault-address, 4 gdb-core-threads-and-frames,
5 journald-corrupt-journal-files-verify-and-read,
6 kernel-bug-at-line-and-report-fields, 7 log-audit-record-fields,
8 log-boot-ids-and-merging-timelines,
9 log-journalctl-previous-boot-and-saved-journal,
10 strace-last-syscalls-before-a-crash,
11 valgrind-memcheck-report-decode, 12 x86-64-registers-and-calling-convention,
13 x86-64-syscall-registers-at-a-crash,
14 x86-general-protection-fault-line-fields,
15 x86-user-trap-lines-ip-sp-error.

My slice (11-15): the five cards below. Decision 16: define before the
table. Every fix is a move of a definition already present in the card; no
fact added, no command/tag/risk/table row/claim changed. Token counts are the
validator measure and are unchanged by a move. All five cards were already
over 650 tokens (the >600 budget warning) before this edit; the move does not
change that, and each stays at 700 or fewer.

## valgrind-memcheck-report-decode
Placeholders fixed: `<BIN>`.
Cause: the `CONFIRM WITH HUMAN` line used `<BIN>` before the definition line.
Fix: moved the existing definition line above the confirm line.
Old:
```
CONFIRM WITH HUMAN: this runs `<BIN>` with its own inputs and side effects; never a customer binary on a production host.

`<BIN>` is the executable built with debug info.
```
New:
```
`<BIN>` is the executable built with debug info.

CONFIRM WITH HUMAN: this runs `<BIN>` with its own inputs and side effects; never a customer binary on a production host.
```
Tokens: before ~698, after ~698.
Diff stat: 1 file changed, 2 insertions(+), 2 deletions(-).

## x86-64-registers-and-calling-convention
Placeholders fixed: `<ASM>`, `<SRC>`, `<BIN>`, `<CORE>`.
Cause: definition paragraph sat after the table.
Fix: moved it to a plain line of `## Commands` before the table.
Old (after the table): `` `<SRC>` is your own test source, `<ASM>` the output file, `<BIN>` an executable, `<CORE>` its core. Never run a customer's crashed program. ``
New (before the table): same line, unchanged wording.
Tokens: before ~690, after ~690.
Diff stat: 1 file changed, 2 insertions(+), 2 deletions(-).

## x86-64-syscall-registers-at-a-crash
Placeholders fixed: `<BIN>`, `<CORE>`, `<NUMBER>`, `<NAME>`.
Cause: definition paragraph sat after the table.
Fix: moved it to a plain line of `## Commands` before the table.
Old (after the table): `` `<BIN>` is the executable, `<CORE>` its core, `<NUMBER>` a call number, `<NAME>` a name; header path per family: not checked. ``
New (before the table): same line, unchanged wording.
Tokens: before ~698, after ~698.
Diff stat: 1 file changed, 2 insertions(+), 2 deletions(-).

## x86-general-protection-fault-line-fields
Placeholders fixed: `<LOG>`.
Cause: definition line sat after the table.
Fix: moved it to a plain line of `## Commands` before the table.
Old (after the table): `` `<LOG>`: a saved kernel log file. ``
New (before the table): same line, unchanged wording.
Tokens: before ~692, after ~692.
Diff stat: 1 file changed, 2 insertions(+), 2 deletions(-).

## x86-user-trap-lines-ip-sp-error
Placeholders fixed: `<LOG>`.
Cause: definition line sat after the table.
Fix: moved it to a plain line of `## Commands` before the table.
Old (after the table): `` `<LOG>`: a saved kernel log file. ``
New (before the table): same line, unchanged wording.
Tokens: before ~695, after ~695.
Diff stat: 1 file changed, 2 insertions(+), 2 deletions(-).

Result: all five cards of the slice have no `placeholder` warning left; no
placeholder needed a missing fact, so no `needs a fact` note. `tools/validate.py`
reports 0 errors; the only remaining warnings on these cards are the
pre-existing over-600-token warning, unchanged by the edits.

lane-cost: in=15000 out=3500 (estimate)

## Lane F

Fact sources used: the three cards, local man pages (journalctl, strace) and local `gdb -batch -ex 'help ...'` output (gdb has no matching man page text, so its claim has no quote).

## Part A

### log-boot-ids-and-merging-timelines
Definitions added where first used (Details): `<BOOT_ID>` in the `-b` bullet, `<GLOB>` in the `-m` bullet. Cut: ", for example from the kernel's startup lines" (not a sourced fact). Tokens 686 -> 693 (2423 chars).

| Claim | Source | Provable locally? | Quote | Command and result | Tag |
| - | - | - | - | - | - |
| C1. `<BOOT_ID>` is an id taken from the list that `--list-boots` prints | journalctl(1) --list-boots | yes | man: journalctl :: "their IDs, and the timestamps of the first and last message" | man journalctl, this host only | unverified |
| C2. `<GLOB>` is a file glob that `--file=<GLOB>` takes | journalctl(1) --file | yes | man: journalctl :: "Takes a file glob as an argument." | man journalctl, this host only | unverified |

### strace-last-syscalls-before-a-crash
Definitions added in the first Details line: `<PID>`, `<SUMMARY_FILE>`. Cut (not sourced facts): ", so the human agrees first" in Summary (the `CONFIRM WITH HUMAN` line before the table stays), "; read the lines around it". Tokens 693 -> 696 (2434 chars). `<SUMMARY_FILE>` is defined only as the file `-o` writes to; that the `-c` summary goes there is not checked.

| Claim | Source | Provable locally? | Quote | Command and result | Tag |
| - | - | - | - | - | - |
| C3. `<PID>` is a process ID, as `-p` takes it | strace(1) -p | yes | man: strace :: "Attaches to the process with the process ID pid" | man strace, this host only | unverified |
| C4. `<PID>` is also the process ID in the per-process file name suffix of `-ff` | strace(1) --output-separately | yes | man: strace :: "where pid is the process ID" | man strace, this host only | unverified |
| C5. `<SUMMARY_FILE>` is the file that `-o` writes the trace output to | strace(1) -o | yes | man: strace :: "Writes the trace output to the file filename rather than to stderr" | man strace, this host only | unverified |

### gdb-core-threads-and-frames
Definition added as a Details bullet before the first use; it replaces the old bullet "`thread <N>` selects a thread and `frame <N>` a frame inside it, `0` being the innermost". Cut: "Load the libraries first." (advice, not a sourced fact). Tokens 696 -> 698 (2441 chars). The `Thread <N> (...)` header is not defined by the new bullet (not checked).

| Claim | Source | Provable locally? | Quote | Command and result | Tag |
| - | - | - | - | - | - |
| C6. `<N>` is a thread ID in `thread <N>` | gdb help thread | yes | none | `gdb -batch -ex 'help thread'` printed: The new thread ID must be currently known. | unverified |
| C7. `<N>` is a frame level in `frame <N>` | gdb help frame | yes | none | `gdb -batch -ex 'help frame'` printed: A single numerical argument specifies the frame to select. and `frame level` Select and print a stack frame by level. | unverified |

(Both gdb runs also printed a line from the host's ~/.gdbinit; unrelated.)

## Part B
log-pam-sudo-and-faillock-lines: one bullet changed (see audit); card now ~697 tokens (validator), under 700.

## Part C
Written to dev/topic-recheck.md (proposal only; nothing moved or relabelled). 51 `artifacts` proposals (40 high, 11 low), 8 topic proposals (1 high, 7 low).

Result: Part A: all three placeholder warnings gone, cards at 693 to 698 tokens; Part B done; Part C written. validate 0 errors; skeleton and build --check clean; all tools/test_*.py pass.

lane-cost: in=140000 out=14000 (estimate)

STATUS: DONE
cost: in=257000 out=32500 (sum of the lane estimates)

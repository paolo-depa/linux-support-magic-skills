# RB-1: R5 open-item bag triage (entry 5)

Read-only triage of one old open-item bag from `dev/decisions.md`. No network, no git write. The only edit outside this log is the Status line of entry 5.

## Skips

Entry 5 is the lowest-numbered candidate (entry 4 closed in R-2, entry 8 closed earlier), so no candidate was skipped. Its Status read `open`. No finished task log claims it: a grep of `dev/logs/` for "entry 5" finds only L0-F (the Open now list, which only copies the title); a grep of `dev/logs/` and `dev/adr/` for the ldd, valgrind and ASan risk class finds no task or ADR that answers it. Entries 13, 24 to 32 and 35 were not examined.

## Triage (entry 5)

Entry 5: "Risk level of `ldd`, `valgrind` and ASan reproducer runs: intrusive or disruptive." Context: they run or trace a program, so they change state, and the risk class is a risk call. Recommendation: keep intrusive with a `CONFIRM WITH HUMAN` line. Status was `open`.

I compared the three subjects with the cards in the tree.

1. `ldd`: **needs decision.**
   - Card `binary-analysis/shared-library-needs-without-running-the-binary` is `risk: intrusive`, and the Commands section opens with `CONFIRM WITH HUMAN: ldd may execute the program it is given; use it only on binaries you trust.` The card also steers away from ldd (readelf -d and objdump -p need no execution) and says never run ldd on a customer or untrusted binary.
   - The tree already matches the entry's recommendation. Nothing is pending on the card.
2. `valgrind`: **needs decision.**
   - Card `process-core/valgrind-memcheck-report-decode` is `risk: intrusive` with `CONFIRM WITH HUMAN: this runs <BIN> with its own inputs and side effects; never a customer binary on a production host.` The row is tagged `lab`.
   - Same finding: it matches the recommendation.
3. ASan reproducer runs: **needs decision.**
   - Card `process-core/asan-report-decode` is `risk: intrusive` with `CONFIRM WITH HUMAN: this builds and runs <SRC> with its own side effects; never a customer binary on a production host.`
   - Same finding: it matches the recommendation.

Why none is `resolvable now`: the intrusive/disruptive call is a risk judgement that the entry names as a human decision, and `AGENTS.md` Safety makes the class a card declaration. The inspection can show only that the tree is consistent with the recommendation. It cannot answer the question for the human.

Evidence that supports the recommendation (for the human, not a finding that closes the item):
- `process-core/strace-last-syscalls-before-a-crash` (starts the program again, writes files, slows it) is `intrusive` with a CONFIRM line, the same class as the three subjects.
- The five `risk: disruptive` cards change system or persistent state or load: `sysrq-letters-that-crash-sync-remount-or-reboot`, `stress-ng-load-generation-and-safety-limits`, `rpm-database-check-on-a-copy-before-rebuild`, `crypto-policy-show-check-and-openssl-handshake-probe`, `ipmi-sel-read-triage-clock-and-clear`.
- 46 cards are `intrusive`, 5 are `disruptive`.
- Side note: neither `dev/card-spec.md` nor `dev/GLOSSARY.md` defines the two classes beyond the enum, so the line between them rests on precedent only. This is a gap in the record, not a defect in a card. I made no edit for it.

Precise question for the human: should running the user's own program or reproducer under `ldd`, `valgrind` or an ASan build stay `intrusive` with the CONFIRM line?
- Option A (recommended): keep `intrusive` for all three. No card changes. Close the entry as answered, and optionally add a one-line definition of the two classes (`intrusive` acts on the target process or files only; `disruptive` changes system-wide state, load or persistent data) to `dev/card-spec.md`. That addition is a spec edit and is the human's.
- Option B: raise `ldd` to `disruptive`, because it may execute an untrusted binary. This means a card edit, a new risk value in the index, and a review gate pass.
- Option C: raise all three to `disruptive`. The five existing `disruptive` cards would then no longer be a distinct class.

Classification count: done 0, resolvable now 0, needs decision 3, stale 0.

### Fixes for the apply lane

None. If the human answers A, a later lane replaces the Status line of entry 5 with `Status: answered <date>: keep intrusive with a CONFIRM WITH HUMAN line for ldd, valgrind and ASan reproducer runs (the cards already follow it)` and deletes the `- entry 5: ...` bullet from the Open now list.

## Changes

One line changed in `dev/decisions.md` (entry 5 Status), as the triage record.

Before:
`   - Status: open.`

After:
`   - Status: open; triaged in RB-1 (2026-12-21): the tree already follows the recommendation (the `ldd`, `valgrind` and ASan cards are `risk: intrusive`, each with a `CONFIRM WITH HUMAN` line, `strace` the same), so no card edit is pending; the risk class itself is the human's call, see dev/logs/RB-1.md.`

The entry stays `open`: the answer is the human's.

## Checks

- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `git status --short`: ` M dev/decisions.md`, `?? dev/logs/RB-1.md`, plus the concurrent lane's `?? dev/logs/C2-D.md`. `git diff --stat`: 1 file, 1 insertion, 1 deletion.

STATUS: DONE
cost: in=70000 out=4500 (estimate)
- Push done 2026-12-21 at the human's request: c0b1128..0e7a490  main -> main.

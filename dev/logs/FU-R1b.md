# FU-R1b - fresh-session review of FU-LIC2, FU-S2 and FU-D2

Lane FU-R1b, role reviewer, tier H. Evidence: git diff and git status of the working tree, the logs FU-LIC, FU-LIC2, FU-S2, FU-D2, FU-C0 (read only), `ls skills`, `dev/skill-set.md`, `dev/backlog/templates/skill-reviewer.md`. Not cards: no claims tables, no claimcheck.

## FU-LIC2: approved

- `cat -A LICENSE`: 12 lines; line 12 reads `matter where it has any; see dev/SOURCES.md and dev/adr/0001-licensing-and-original-wording.md.`
- Every other line equals the FU-LIC wording (lines 3, 5, 11 and the `dev/adr/0001` path; license names, `LICENSES/` paths and the Attribution line unchanged). `dev/SOURCES.md` exists (`ls`, exit 0).
- No edit by me. Unchecked: whether the human-approved wording is the one in FU-LIC (taken from the FU-LIC log).

## FU-S2: fixed

Judged all 20 cuts in `git diff dev/skill-map.md`. The 19 section 1 headings are intact (`grep -c '^### '` = 19) with ids, cards and numbers unchanged; the removed entries 3, 4, 5, 23 existed only for the four skills; section 1 still serves the skill-reviewer template (trigger, hand and verdict per existing skill). Cuts kept: section 0 points 2, 3, 8; entries 3, 4, 5, 23; section 4 rows 1 and 6; section 5 rows 3 to 5, decisions 2, 3, 8; the `T092` clause; verdict-count parenthetical.

Fixes (four):

1. Entry 17 verdict: the cut took the whole sentence about `kernel-taint-flags-decode`, which also says that the card was dropped from `vendor-escalation-package`. Restored as `G5: kernel-taint-flags-decode was dropped as a weak fit.` (only the clause naming `kernel-oops-triage` stays out).
2. Entry 12 verdict: after the cut, "5 existing cards are shared with kernel-hang-analysis and nfs-analysis" was false for the two strace cards (only `skills/stuck-process-debugging/references.txt` holds them; the other three are also in `kernel-hang-analysis`, checked by grep). Now `3 of the 5 existing cards are shared with ...`, which agrees with section 4 row 2 (3 shared cards).
3. Section 4 row 4: with `log-triage` gone "Keep all three ... three different questions" was wrong; now "Keep both ... two different questions".
4. Section 4 row 7 (the unclear leftover): about `kernel-crash-analysis` against `kernel-oops-triage` only; the overlap pair no longer exists, so the whole row is removed.

Final grep `grep -n 'kernel-oops-triage\|user-core-analysis\|debug-artifact-building\|log-triage' dev/skill-map.md` -> no output, exit 1.

Left for the human (not fixed, outside a clear cut):
- Section 0 point 7 and section 5 decision 6 (weak fits): `x86-user-trap-lines-ip-sp-error` kept "both skills", which were removed skills; `grep` of `skills/*/references.txt` finds it in no skill, and `kernel-taint-flags-decode` in none either. `log-auth-lines-are-data` is in `access-control-forensics` only. The G5 sentence is history and stays as written.
- Line "Verdict count: can start now 6, partly 10, blocked 7 (total 23)": pre-existing mismatch with the 19 entries, numbers kept as the task required.
- Section 1 numbering has gaps (3, 4, 5, 23) and section 4 gaps (1, 6, 7); no renumbering.

Audit (changed claims):

| Old claim | New claim | Source |
| - | - | - |
| 5 existing cards are shared with kernel-hang-analysis and nfs-analysis | 3 of the 5 existing cards are shared with kernel-hang-analysis and nfs-analysis | skills/*/references.txt, map section 4 row 2 |
| (cut) G5: kernel-taint-flags-decode dropped as a weak fit | G5: kernel-taint-flags-decode was dropped as a weak fit | git diff dev/skill-map.md, HEAD entry 17 |
| Keep all three ... three different questions | Keep both ... two different questions | map section 4 row 4 |
| row 7 kernel-crash-analysis against kernel-oops-triage | removed | skill-set.md Planned, not built |

## FU-D2: fixed

`git diff dev/decisions.md`: hunks are the header line, entry 3, entry 19 (the three repoints), the entry 34 sentence (`Its items (a) to (h) are taken up in entry 35.`) and entry 35 only. No other change.

Statement check:
- push (23 commits, hashes 7ffa153 and 33d286a): not verifiable from the allowed sources; `git status -sb` shows `## main...origin/main` with no ahead or behind. Left as is, hashes not checked.
- (a) true (LICENSE line 12). (b) true: `dev/skill-set.md` says 19 skills and has `Planned, not built`; the map title and the four entries are changed. (c) three survey files deleted in git status; E5-S0.md and E10-S0.md exist; their content not checked. (d) six ADR files each with a dated note, 0009 also names e10. (e) `ls scripts` fails: folder gone (git cannot show an empty folder). (f) true: `tools/_lib.py:110-111` still has `topic`, file unmodified, and the text says planned. (g) kept as is. (i) true: `git diff dev/taskcommit.md` replaces the hard-coded-four-tests line. (j) matches FU-C0 1f and 1b.
- (h) against FU-C0 sections 1 to 3 and 6: C1 contents (helpers, `Card.topic` removal point 2, `tools/test_lib.py`, no-bytecode flag point 1e/3, `\d` to `[0-9]` in mkmanifest and taskcommit point 1d), C2 one topic test (point 3), C3 net gain near 35 lines for 14 files (point 4), C1 and C2 stated as plans. The C3 "dropped" decision is not in FU-C0 (the design page proposes C3); it comes from the task and the FU-D2 log.

Fixes: (1) (b): the one unclear mention is no longer left; wording now says section 4 row 7 was removed in this review. (2) (h) "a refuse and keep test ... in each committing tool" -> "in snapshot, taskcommit and mkmanifest" (FU-C0 point 5; `snapshot` does not commit). (3) (h) "accepted by the human" -> "accepted in the design page" (FU-C0 1d says "accepted and logged"; no human act is shown). (4) bullet (i) ended with a period among semicolons; now `;`.

Audit:

| Old claim | New claim | Source |
| - | - | - |
| one unclear mention is left in section 4 | section 4 row 7 was removed in review FU-R1b | this log, skill-map diff |
| refuse and keep test in each committing tool | in snapshot, taskcommit and mkmanifest | FU-C0 point 5 |
| digit rule change accepted by the human | accepted in the design page | FU-C0 point 1d |

## Commands

- `python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings`, exit 0 (after my edits).
- `grep -n 'kernel-oops-triage\|user-core-analysis\|debug-artifact-building\|log-triage' dev/skill-map.md` -> no match, exit 1.
- `grep -c '^### ' dev/skill-map.md` -> 19, exit 0.
- `ls dev/SOURCES.md` -> exists, exit 0; `ls -d scripts` -> exit 2 (absent).
- Files changed by me: `dev/skill-map.md`, `dev/decisions.md`, this log. No commit. Scratch file `/tmp/opencode/v.txt` removed.

Result: LICENSE approved; skill-map and decisions fixed as listed above; validator 0 errors.

STATUS: DONE
cost: in=60000 out=6000 (estimate)

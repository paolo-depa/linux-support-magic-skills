# FU-S2 - remove the four folderless skills from `dev/skill-map.md`

Lane FU-S2, role editor, tier M. Read: `dev/worker-brief.md`, `dev/backlog/templates/editor.md`, `dev/skill-map.md`, `dev/skill-set.md`, `ls skills` (19 folders), `dev/backlog/templates/skill-reviewer.md` (read only).
Four skills removed (no folder under `skills/`, listed as "planned, not built" in `dev/skill-set.md`): `kernel-oops-triage`, `user-core-analysis`, `debug-artifact-building`, `log-triage`.

## Files changed

- `dev/skill-map.md` - the cuts below.
- `dev/logs/FU-S2.md` - this log.

`dev/skill-map.md` already carried one edit from another lane before this task (line 19 heading now reads `## 1. Per skill (skills of dev/skill-set.md)`); that edit is not mine and the heading was not touched by me. Other modified paths in `git status` belong to other lanes.

## Cuts (place; old text first 80 chars; action)

- Section 0, point 2; "2. T091 `user-core-analysis` splits in two; the split and the names are the map's prop"; deleted whole item (exists only for `user-core-analysis`).
- Section 0, point 3; "3. T168 `log-triage` deals the 17 generic cards plus routing to other skills (section"; deleted whole item (exists only for `log-triage`).
- Section 0, point 8; "8. T093 `kernel-oops-triage` is held until the separate read-only T156 check repor"; deleted whole item (exists only for `kernel-oops-triage`).
- Section 1, entry heading `### 3.`; "### 3. `kernel-oops-triage` (T093) - Trigger: An oops, BUG, general protection fault, page faul"; deleted heading and its 4 body lines.
- Section 1, entry heading `### 4.`; "### 4. `user-core-analysis` (T091) - Trigger: A user-space process crashed and a core file, a"; deleted heading and its 4 body lines.
- Section 1, entry heading `### 5.`; "### 5. `debug-artifact-building` (T092) - Trigger: Symbols, debuginfo or a build environment m"; deleted heading and its 4 body lines.
- Section 1, entry heading `### 23.`; "### 23. `log-triage` (T168) - Trigger: The user pastes log lines or a log file: normalise, rout"; deleted heading and its 4 body lines.
- Section 1, entry 12 verdict (stuck-process); "- Verdict: **partly**. T111 waits for T106. 5 existing cards are shared with `kernel-hang"; cut the name `user-core-analysis`: list now reads "shared with `kernel-hang-analysis` and `nfs-analysis`."
- Section 1, entry 17 verdict (vendor-escalation); "- Verdict: **partly**. T129 waits for T124; T124 itself has its Needs done (T010 T025)"; cut the trailing sentence "G5: `kernel-taint-flags-decode` was dropped as a weak fit and stays only in `kernel-oops-triage`."
- Verdict count line; "Verdict count: can start now 6 (one, `kernel-oops-triage`, held at G5 on the T156 chec"; cut the parenthetical "(one, `kernel-oops-triage`, held at G5 on the T156 check)"; numbers left, see Left, unclear.
- Section 4, row 1; "| 1 | `user-core-analysis` hand is too large: 29 cards, 18488 tokens, against a ceiling"; deleted whole row (exists only for `user-core-analysis`).
- Section 4, row 4; "| 4 | `support-archive-reading` shares 4 cards with `systemd-investigation` (journald c"; cut " and 5 with `log-triage`"; rest kept.
- Section 4, row 6; "| 6 | `log-triage`: ADR 0007 says it deals cards from `kernel-log`, `system-log` and th"; deleted whole row (exists only for `log-triage`).
- Section 5, table row 3; "| 3 | T091 | `user-core-analysis` | M | 29 cards today; splits into 20 + 13 cards | Appro"; deleted whole row (exists only for `user-core-analysis`).
- Section 5, table row 4; "| 4 | T168 | `log-triage` | M | Routes to the other skills, so it comes after th"; deleted whole row (exists only for `log-triage`).
- Section 5, table row 5; "| 5 | T093 | `kernel-oops-triage` | M | 10 cards, Needs done | Held: wait for the"; deleted whole row (exists only for `kernel-oops-triage`).
- Section 5, "Not ready" line; "Not ready: T092 (T040-T044), T096 (T142, kept at G5 point 5), T107-T111, T125-T129"; cut "T092 (T040-T044), " (`debug-artifact-building`); rest kept.
- Section 5, decision 2; "2. Resolved: `user-core-analysis` splits per finding 1 option 2, names `user-core-anal"; deleted whole item (exists only for `user-core-analysis`).
- Section 5, decision 3; "3. Resolved: `log-triage` deals 17 generic cards plus routing (finding 6)."; deleted whole item (exists only for `log-triage`).
- Section 5, decision 8; "8. Resolved: T093 is held until the T156 check reports."; deleted whole item (exists only for `kernel-oops-triage`).

No heading was renumbered; section 1 now has 19 entries numbered 1, 2, 6-22 (numbers kept as they were, per the task). Section 0 and section 5 list numbers likewise keep their gaps.

## Left, unclear

- Section 4, row 7 (`kernel-crash-analysis`, `kernel-oops-triage` overlap): the row names `kernel-oops-triage`, but cutting only that name breaks the row ("Union 25 cards" and "Keep separate" become meaningless). Row left whole; it is the single remaining name hit.
- Section 0, point 7 and section 5 decision 6 (weak fits / orphan cards): neither names a removed skill, so no mechanical cut; but `x86-user-trap-lines-ip-sp-error` was kept "in both skills" that are `kernel-oops-triage` and `user-core-analysis`, so it is now in no skill and the sentence is stale. Left for a human/reviewer decision.
- Verdict count line numbers "can start now 6, partly 10, blocked 7 (total 23)": not recalculated. Before this task the line already disagreed with the 23 entries (recount of section 1 verdicts gives 10 can start now, 5 partly, 6 blocked, 2 built and reviewed); changing numbers would assert new facts, and 6+10+7 does not fit 19. Only the `kernel-oops-triage` parenthetical was cut.

## Grep check for the four names after the edits

`grep -n 'kernel-oops-triage\|user-core-analysis\|debug-artifact-building\|log-triage' dev/skill-map.md` returns one line:

- Line 145, section 4 row 7 - remaining hits of `kernel-oops-triage` (twice on the same line); reason: row left whole, listed under Left, unclear above.

No hits for `user-core-analysis`, `debug-artifact-building` or `log-triage`.

## Checks

- Section 1 headings: `grep -c '^### '` = 19; ids unchanged; numbers with gaps at 3, 4, 5, 23.
- Heading of section 1 untouched (`## 1. Per skill (skills of dev/skill-set.md)`).
- `python3 tools/validate.py` -> `196 cards, 19 skills: 0 errors, 171 warnings`, exit 0.

Result: the four folderless skills are gone from `dev/skill-map.md`; 19 existing skill entries intact; one name leftover documented.
STATUS: DONE
cost: in=24000 out=3800 (estimate)

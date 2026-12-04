# L0-N: inventory of the development pages (proposals only)

Task L0-N, lane L0-N, role editor, tier H. Read-only: this log is the only file written. No page is edited, moved or deleted; the human decides page by page. Local reads only. Sizes were measured at the time of the run (dev/digest.md, dev/decisions.md and other pages that other lanes were editing may have changed since).

## Scope and counting rules

- In scope: dev/*.md (29 files found, not 27 as the spec says: dev/decisions-archive.md and dev/digest.md are new and untracked) and dev/backlog/*.md (5 files). The 11 pages under dev/backlog/templates/ are listed after the table with size and citations only (policy, no proposal).
- Out of scope and excluded from every count: dev/logs, dev/adr as a searched target (ADR citations are counted as their own group), dev/cache, dev/research, dev/fetch, dev/kmsg-check, .git, __pycache__, dist.
- Citation count = number of other files (never the page itself) holding the file name, matched with a regex that needs a non-name character before it, so writer.md does not count skill-writer.md. A file name match is wider than a path match: INDEX.md, PROTOCOL.md and similar names may be hit by a different file of that name; the numbers can only be too high, never too low.
- Groups: tools/ (with non-test count: test_*.py excluded), dev pages (every dev/ file except adr/, AUDIT.md, drafts/), adr (dev/adr/), AUDIT (dev/AUDIT.md), skills/, README.md and docs/, AGENTS.md; other = a root file such as LICENSE, SECURITY.md, CONTRIBUTING.md.
- Tool reads were decided by reading the tool code at the lines the grep gave, not by the citation count: a docstring mention is not a read.
- A section size is the bytes from its H2 line up to the next H2 outside a code fence.

## Main table (sorted by size, largest first)

| Page | Bytes | Citations by group | Tool reads | Stale statements | Proposal | Risk and evidence |
| - | - | - | - | - | - | - |
| dev/AUDIT.md | 221996 | tools 7 (3 non-test), dev pages 13, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 1, other 1 | tools/taskcommit and tools/mkmanifest hold the path (AUDIT_OUTPUT, AUDIT_PATH) and merge into it; tools/hedgelint --calibrate reads it when given the path | none found | KEEP | AGENTS.md Truth requires the log; SECURITY.md cites it; the H2 blocks T074, T074b, T074c, T076 are the hedgelint calibration ground truth (workflow-v4 section 7); other pages cite single rows (skill-map section 1, workflow-v4 section 8 edit 3). No trim; 222 KB is the record itself. |
| dev/e12b-fact-survey.md | 133449 | tools 0 (0 non-test), dev pages 1, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob dev/*-fact-survey.md | none found | RETIRE (history stays in git); stage 2 | Cited by ADR 0012 (needs a dated note, as entry 35 d did for tools/convert) and by decisions-archive; dev/logs/E12-S2.md records that tools/lane-brief ran for its 7 lanes. Without the file, tools/lane-brief cannot rebuild a brief for E12B-NFSA to E12B-HAE; a re-run needs git checkout. 7 lane blocks hold 113222 of 133449 bytes. |
| dev/e12-fact-survey.md | 98836 | tools 0 (0 non-test), dev pages 2, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE (history stays in git); stage 1 | Cited by e12b (calls it unchanged first survey), workflow-v4. No ADR cites it. Its postponed cards moved to e12b; decisions entries 26 to 28 are headed E12 completion (per-lane card status not re-read). Same lane-brief risk as e12b. |
| dev/e11-fact-survey.md | 89339 | tools 0 (0 non-test), dev pages 2, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE (history stays in git); stage 1 | Cited by decisions-archive and in dev/taskcommit.md line 22 only as an example manifest path (that example stays valid text). No ADR cites it. E11 skills reviewed (T076-e11 in AUDIT). Same lane-brief risk. |
| dev/e13d-fact-survey.md | 78399 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE with e13c; stage 3 | Cited only by e13e (a predecessor mention would dangle while e13e stays). Its draft fetch manifest at line 372 cites workflow-v4 section 4, which stays. No ADR cites it. |
| dev/workflow-v4.md | 74063 | tools 5 (2 non-test), dev pages 3, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | docstring pointers only (tools/hedgelint section 7, tools/mkprompt section 5); no tool reads the file | sections 10 to 12 already removed (entry 34); no stale tools/convert or runbooks/ mention found | KEEP | Section 8 (9101 bytes, applied one-time edit list; the edits are present: grep counts mkprompt 5 in dispatch.md, hedgelint 2 in writer.md, lanecheck 2 in check.md) is a TRIM candidate in principle, but entry 34 kept it because AUDIT cites it (an AUDIT row refers to edit 3). Not proposed. |
| dev/e13b-fact-survey.md | 59203 | tools 0 (0 non-test), dev pages 2, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE (history stays in git); stage 2 | Cited by ADR 0013 (needs a dated note), e13d and decisions-archive. Same lane-brief risk. |
| dev/e13e-fact-survey.md | 58004 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | KEEP for now (RETIRE later) | Newest pass (2026-12-04); decisions entry 32 cites it and its items (a) to (c) stay open; the NVMe and BMC companion cards were just reviewed. Revisit when entry 32 closes: then 58004 bytes (8875 outside the blocks). |
| dev/e13a-fact-survey.md | 48913 | tools 0 (0 non-test), dev pages 4, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE (history stays in git); stage 2 | Cited by ADR 0013, e13b, e13c, e13d and decisions-archive; retiring leaves four dangling predecessor mentions in sibling surveys. Same lane-brief risk. |
| dev/e13c-fact-survey.md | 38661 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/lane-brief reads it by glob | none found | RETIRE with e13d; stage 3 | Cited only by e13d (retire the two together). No ADR cites it. Same lane-brief risk; per-lane card status not checked. |
| dev/lane-brief.md | 36395 | tools 2 (1 non-test), dev pages 1, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | docstring pointer in tools/mkmanifest (section 4b); tools/test_lane_brief.py cites section 1; no tool reads it | a string e10.txt in a fenced example at line 443 (retired survey e10 name, inside a quoted manifest, not a claim); no other stale mention | KEEP | Design of lane-brief, claimcheck, eval baseline, mkmanifest; entry 34 already removed sections 6 and 7 and kept section 5 because AUDIT cites it. Section 4 (12137 bytes) holds the largest block and is cited by tools and AUDIT rows (4a). No further trim. |
| dev/log-eval-report.md | 30275 | tools 0 (0 non-test), dev pages 3, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | KEEP | Evidence for decisions entry 8 (fix list B1 and B2, section 4) lives only here: dev/logs/T167.md is 1699 bytes and holds no tables. Cited by INDEX T167, decisions.md header, decisions-archive. Level C (section 3, 4137 bytes) says not run; could be trimmed later if the human drops Level C. |
| dev/backlog/INDEX.md | 25418 | tools 2 (1 non-test), dev pages 6, adr 2, AUDIT 0, skills 0, README/docs 0, AGENTS 1 | tools/task reads it by path (dev/backlog/INDEX.md) | T018 and T082 rows name tools/convert and runbooks/ (task text, history of an approved removal); no 23 skills, no retired survey names | KEEP | AGENTS.md Integrity names it as the source of work; PROTOCOL, EXECUTION, ADR 0002 and 0005 cite it; tools/task parses the task rows. The two stale words are task descriptions of work that was done and approved; changing a done row needs the human. |
| dev/pilot-report.md | 24760 | tools 0 (0 non-test), dev pages 2, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | TRIM sections 2 and 5 | Section 3 item 6 is cited by ADR 0008 and must stay; section 4 and the G3 recommendation are decision record cited by decisions.md header. Section 2 (cost, 2340 bytes) is now computed by tools/ledger; section 5 (2620 bytes) talks about scratch reports under /tmp/opencode/rev that the page itself says may disappear. Risk: cost numbers of the pilot lose their only written copy (check dev/logs/T079.md, 742 bytes, first). |
| dev/decisions.md | 23060 | tools 0 (0 non-test), dev pages 7, adr 2, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | mentions of tools/convert (3), runbooks/ (2), 23 skills, e3, e5, e10 are inside entries 34 and 35 as answered records; no live stale claim; its own text says line 172 deck holds 194 cards (history, now 196) | KEEP (in flux) | Another lane is moving answered entries to decisions-archive.md (untracked) and the file is modified in the working tree; wait for that lane. Cited by PROTOCOL, INDEX, EXECUTION, ADR 0010 and ADR 0011. Open-items list at the top is a pointer that must stay accurate. |
| dev/skill-map.md | 16768 | tools 0 (0 non-test), dev pages 4, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | none | says 105 cards and 7 topic folders (index.jsonl now has 196 lines, deck/cards has 13 topics); verdict count line 135 says total 23 (19 skill folders); entry 35 k left both as dated history | TRIM sections 4 and 5 | Sections 4 (2373) and 5 (1331) are G5-era proposals and task order; section 1 (11037) is named by the skill-reviewer template (overlap check of triggers) and cited by 4 AUDIT rows (lines 983, 1264, 1447, 1866), so it stays. Risk: sections 4 and 5 are not cited by name, but the AUDIT row at line 1447 cites triggers (not checked whether it means section 4). |
| dev/research-audit.md | 16178 | tools 0 (0 non-test), dev pages 6, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | none (tools/task reads dev/research by id, not this page) | page says 67 topic files and 2 README; find counts 75 md files under dev/research (73 non-README), so the counts are out of date | KEEP | AUDIT cites its verified findings V1 and others (a row about bits 0 to 19); e11, e12, e12b, e13a, e13b cite it; INDEX T017 names it. Per-file verdicts (10575 bytes) are the PORT, REWORK, DROP list. If the five citing surveys are retired, decide again whether it still has readers. |
| dev/topic-recheck.md | 13960 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | none | scope line says 153 cards; deck/cards has 196 (stale count) | KEEP | Status proposal; decisions entry 31 (f) says it is still open; AUDIT has a block named for it. Needs the human decision, then RETIRE; do not trim before. Counts in section 3 (566 bytes) would need a refresh if kept. |
| dev/backlog/EXECUTION.md | 12108 | tools 0 (0 non-test), dev pages 8, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | Status and Critical path say the next step is the workflow v2 runs W-v2a and W-v2b and the trial T193, but dev/workflow-v4.md exists and the Runs table already lists WF4, E13 and WF5; decisions entries 14 and 22 are answered | TRIM sections Status and Critical path (upper bound; a two-line Status stays) | Status (869) and Critical path (572) are stale pointers; the Runs table (6287) is current to WF5 and stays, as do Lane rules, Rescue, Start prompt and Handoff line (digest cites the lane rules; rule 12 cites handoff.md). File is modified in the working tree by another lane: apply after it. Risk: orchestrator-checklist and digest say read EXECUTION for status; the first two lines of Status point to tools/state and must stay. |
| dev/card-spec.md | 10996 | tools 5 (3 non-test), dev pages 16, adr 9, AUDIT 1, skills 0, README/docs 0, AGENTS 1, other 1 | tools/task reads the sections Location and identity, Front matter, Body, Rules by heading (read_spec); tools/eval.py and validate.py cite it in docstrings | none found | KEEP | AGENTS.md reads it first; nine ADRs cite it; AUDIT and 16 dev pages cite it. Heading names read by tools/task must not be renamed. |
| dev/taskcommit.md | 10667 | tools 1 (1 non-test), dev pages 5, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | docstring pointer only (tools/taskcommit); no read | entry 35 i fixed the old four-tests line; nothing else found | TRIM section 5 | Section 5 Acceptance for T192 (1532 bytes) is a built-and-tested list; sections 1 and 3 are cited by workflow-v4 and AUDIT, section 6 is decisions entry 13 and stays. Risk: which tests in tools/test_taskcommit.py replace each acceptance line was not checked. |
| dev/decisions-archive.md | 10571 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | KEEP (in flux) | Untracked new page (another lane); target of moved answered entries; cited only by decisions.md. Cannot be judged until that lane commits. |
| dev/log-inspection.md | 8972 | tools 0 (0 non-test), dev pages 3, adr 1, AUDIT 0, skills 0, README/docs 1, AGENTS 0 | none (the check-kmsg spec is in tools/check-kmsg docstring only) | none found | KEEP | ADR 0007 cites it as the approved design and targets; README cites it; INDEX T150 and T164 name it as deliverable. Section Backlog changes (368 bytes) is done work; too small to matter. |
| dev/digest.md | 8743 | tools 0 (0 non-test), dev pages 0, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | KEEP (in flux) | Untracked new page of another lane, zero citations so far (nothing links to it). Every line cites its source, so it can drift from AGENTS.md and EXECUTION.md; the human should decide whether the orchestrator checklist reads it first. Size changed during this task (8707 to 8743 bytes). |
| dev/backlog/PROTOCOL.md | 8231 | tools 0 (0 non-test), dev pages 10, adr 1, AUDIT 1, skills 0, README/docs 0, AGENTS 1 | none | Deletions note names runbooks/ and tools/convert as removed (history line, correct) | KEEP | AGENTS.md says to read it before any change; cited also by ADR 0004, INDEX, EXECUTION and 9 more dev pages including digest and the checklist. |
| dev/skeleton.md | 7831 | tools 3 (2 non-test), dev pages 3, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | docstring pointers in tools/skeleton and tools/validate.py; no read | section 6 item 2 says kernel-hang-analysis has no manifest and deals runbook copies: skills/kernel-hang-analysis has references.txt and grep -ril runbook skills finds nothing | TRIM section 6 | Section 6 (686 bytes) has three open questions, one provably answered; sections 2, 3, 5 are cited by AUDIT rows and the skill-writer template. Risk: items 1 and 3 may still be open (not checked); the human should answer them before the cut. |
| dev/GLOSSARY.md | 4861 | tools 0 (0 non-test), dev pages 4, adr 1, AUDIT 0, skills 0, README/docs 1, AGENTS 1, other 1 | none (validate.py does not read it) | none found | KEEP | AGENTS.md says read it and use terms exactly; ADR 0005, README, CONTRIBUTING cite it. |
| dev/worker-brief.md | 4120 | tools 3 (2 non-test), dev pages 26, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt reads it by path and prints it; tools/lanecheck docstring cites it | none found | KEEP | Cited by 26 dev pages (templates included); it is the common rule page. Nothing to trim. |
| dev/skill-set.md | 3936 | tools 0 (0 non-test), dev pages 4, adr 1, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | says 19 skills after the entry 35 b fix; no stale count | KEEP | ADR 0007 and skill-map cite it; EXECUTION lists approval of it as a human step; AGENTS.md says the skill set needs an ADR. |
| dev/man-check.md | 3683 | tools 2 (2 non-test), dev pages 4, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/check-man and tools/validate.py name it in docstrings; no read | none found | KEEP | INDEX T015 and GLOSSARY cite it; the meaning of the man tag; short already. |
| dev/backlog/review-core.md | 2094 | tools 0 (0 non-test), dev pages 2, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none by tools; templates/reviewer2.md step 1 tells the reviewer to read it | none found | KEEP | Shared rules of pass-2 reviewer lanes; small. |
| dev/orchestrator-checklist.md | 1868 | tools 0 (0 non-test), dev pages 3, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | KEEP (in flux) | Modified in the working tree by another lane; cited by workflow-v4, decisions, digest. Small. |
| dev/SOURCES.md | 1169 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0, other 1 | none | none found | KEEP | LICENSE line 12 names it (license text is human only); AGENTS.md copyright rules rely on it. |
| dev/backlog/handoff.md | 1031 | tools 0 (0 non-test), dev pages 2, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | none | none found | KEEP | EXECUTION lane rule 12 and digest cite it; it is a template for dev/logs/<EPIC>-handoff-<n>.md. |

## Templates (size and citations only, policy, no proposal)

| Template | Bytes | Citations by group | Tool reads |
| - | - | - | - |
| dev/backlog/templates/dispatch.md | 4887 | tools 2 (1 non-test), dev pages 3, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt reads the folder and dispatch.md by path |
| dev/backlog/templates/writer.md | 4214 | tools 0 (0 non-test), dev pages 5, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/survey.md | 3964 | tools 0 (0 non-test), dev pages 4, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/reviewer.md | 2890 | tools 0 (0 non-test), dev pages 3, adr 0, AUDIT 1, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/reviewer2.md | 2803 | tools 0 (0 non-test), dev pages 4, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/runner.md | 2459 | tools 0 (0 non-test), dev pages 3, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/check.md | 2004 | tools 0 (0 non-test), dev pages 2, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/skill-writer.md | 1698 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/skill-reviewer.md | 1641 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/commit.md | 1358 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |
| dev/backlog/templates/editor.md | 1195 | tools 0 (0 non-test), dev pages 1, adr 0, AUDIT 0, skills 0, README/docs 0, AGENTS 0 | tools/mkprompt lists the folder and reads the role template |

## Status or date line near the top of each page

Only pages that have one are listed; the others have none.

- dev/backlog/EXECUTION.md: Status (2026-12-04); points to tools/state and git log.
- dev/skill-map.md: Date 2026-12-02, Status interim, approved as working map 2026-12-02 (G5).
- dev/topic-recheck.md: Status proposal; nothing is moved.
- dev/log-eval-report.md: Date 2026-12-01, tier H.
- dev/pilot-report.md: Author strongest tier, 2026-12-01 (gate G3).
- dev/e11-fact-survey.md 2026-12-02; dev/e12-fact-survey.md and dev/e12b-fact-survey.md 2026-12-03; dev/e13a to e13e-fact-survey.md 2026-12-04 (author line: strongest tier H).
- dev/decisions.md: entries carry Status lines; the top list is a pointer.
- dev/card-spec.md, lane-brief.md, workflow-v4.md, taskcommit.md, skeleton.md, man-check.md, log-inspection.md, skill-set.md carry a task id in the H1 (T010, T197, WF4-D, T191, T172, T015, T150/T164, T006), not a status.

## Stale statements proved with grep (details in the table)

- tools/convert: dev/backlog/INDEX.md line 54 (task T018), dev/backlog/PROTOCOL.md line 88 and dev/decisions.md entries 34 and 35. All are task text or answered records of the approved removal (2026-12-04), not live claims.
- runbooks/: INDEX.md line 172 (task T082), PROTOCOL.md line 88, decisions.md; same reading. The word runbook (case-insensitive) is in 10 of the in-scope pages, mostly history.
- 23 skills: dev/decisions.md entries 34 and 35 only; dev/skill-set.md now says 19 (skills/ holds 19 folders). dev/skill-map.md line 135 says total 23 and its head says 105 cards and 7 topics (deck/index.jsonl has 196 lines, deck/cards has 13 topic folders); entry 35 k left both as dated history.
- e3, e5, e10 surveys: dev/decisions.md entries 34 and 35 (retired 2026-12-04); dev/lane-brief.md line 443 holds the string e10.txt inside a fenced manifest example.
- New findings: dev/topic-recheck.md says 153 cards (196 now); dev/backlog/EXECUTION.md Status and Critical path still name the workflow v2 runs as the next step; dev/skeleton.md section 6 item 2 (kernel-hang-analysis has no manifest, deals runbook copies) is contradicted by skills/kernel-hang-analysis/references.txt and by grep -ril runbook skills returning nothing; dev/research-audit.md says 67 topic files and 2 README (find: 75 md files).

## Totals

- All 45 pages: 1217671 bytes (34 in-scope pages 1188558; 11 templates 29113).
- Saved if every proposal below is approved: 559123 bytes (45.9 percent of all pages).
  - RETIRE seven surveys: 546800 bytes = e12b 133449, e12 98836, e11 89339, e13d 78399, e13b 59203, e13a 48913, e13c 38661. e13e (58004) stays for now.
  - TRIM: 12323 bytes = pilot-report sections 2 and 5 (4960), skill-map sections 4 and 5 (3704), taskcommit section 5 (1532), EXECUTION sections Status and Critical path (1441, upper bound), skeleton section 6 (686).
- Staging proposed for the surveys, safest first: stage 1 e11 and e12 (no ADR cites them); stage 2 e12b, e13a, e13b (ADR 0012 and 0013 need a dated note like entry 35 d); stage 3 e13c and e13d together; e13e after decisions entry 32 closes.
- Common risk of every survey retirement: tools/lane-brief globs dev/*-fact-survey.md and needs the file to rebuild a brief for its lanes; a re-run of such a lane then needs git checkout of the file. tools/test_lane_brief.py builds its own temporary surveys, so no test reads the real ones; no skill, card or README cites a survey. The surveys hold 135134 bytes outside the lane blocks (human sections, never sent to a writer) and 469686 bytes inside lane blocks including the shared blocks.
- Alternative, smaller step for the surveys: keep them and cut only the human sections outside the blocks (135134 bytes), which saves less but keeps lane-brief working; not recommended because the blocks hold most of the bytes.
- Pages in flux owned by other lanes (modified or untracked in git status): EXECUTION.md, decisions.md, orchestrator-checklist.md, templates/writer.md, decisions-archive.md, digest.md. Their sizes may change; apply any proposal to them after those lanes commit.
- Every proposal needs the human's approval; nothing is changed here.

## Grep and shell commands used

```
cd /home/depa/git/linux4AI
wc -c dev/*.md dev/backlog/*.md dev/backlog/templates/*.md | sort -n
EXC="--exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=logs --exclude-dir=cache --exclude-dir=research --exclude-dir=fetch --exclude-dir=kmsg-check --exclude-dir=dist"
# per page, B = file name with dots escaped; the page itself is removed from the hit list
grep -rlE $EXC "(^|[^A-Za-z0-9_-])$B" . | sed 's|^\./||' | grep -vxF "$PAGE"
# split the hit list by group with grep '^tools/', '^dev/adr/', '^dev/AUDIT.md', '^skills/', '^(README\.md|docs/)', '^AGENTS\.md' and the rest as other
grep -nE "dev/[A-Za-z0-9_/.-]+\.md|(AUDIT|SOURCES|GLOSSARY|card-spec|worker-brief|man-check|skeleton|taskcommit|lane-brief|workflow-v4|INDEX|PROTOCOL|dispatch)\.md" tools/* -r --exclude-dir=__pycache__ | grep -v "^tools/test_"
grep -nE '"dev"|dev/' tools/lane-brief tools/room tools/ledger tools/state tools/snapshot tools/fetch-sources tools/build.py tools/export.py tools/_lib.py tools/lanecheck tools/mkprompt tools/claimcheck tools/kgrep tools/check-kmsg
grep -nE 'tools/convert|runbooks?/|23 skills|e3-fact-survey|e3-survey|\be5\b|e5-fact|\be10\b|e10-fact' dev/*.md dev/backlog/*.md dev/backlog/templates/*.md
grep -ciE 'runbook' dev/*.md dev/backlog/*.md dev/backlog/templates/*.md
grep -rl -- "<survey file name>" dev/logs          # logs that cite each survey (info only)
head -8 <page>                                      # status or date line
python3 -B secs2.py <page>                          # section bytes outside code fences (scratch script)
ls skills ; wc -l deck/index.jsonl ; find deck/cards -name '*.md' | wc -l ; ls skills/kernel-hang-analysis
grep -ril runbook skills ; find dev/research -type f -name '*.md' | wc -l
git status --short
PYTHONDONTWRITEBYTECODE=1 python3 -B tools/validate.py
```

The scratch scripts (cites.sh, secs.py, secs2.py, gen.py and their outputs) were under /tmp/opencode/L0-N and were removed at the end.

## Check

- git status --short: this log is the only new file of mine; the other changed paths (EXECUTION.md, templates/writer.md, decisions.md, orchestrator-checklist.md, tools/task, tools/test_lib.py, decisions-archive.md, digest.md, other dev/logs, tools/room, tools/state and their tests) belong to other lanes.
- tools/validate.py: 196 cards, 19 skills: 0 errors, 171 warnings (token-budget warnings on cards, not caused by this task).

Result: 45 pages inventoried (34 with proposals, 11 templates listed); 7 surveys proposed for RETIRE, 5 pages for TRIM, 22 for KEEP (four of those marked in flux); 559123 of 1217671 bytes would go if all are approved.
STATUS: DONE
cost: in=190000 out=22000 (estimate)

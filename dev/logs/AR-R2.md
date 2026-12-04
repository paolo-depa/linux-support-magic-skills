# AR-R2: review of the document tasks AR-A1 to AR-A5, AR-B3 and AR-D

Task AR-R2. Lane AR-R2. Role reviewer, tier H. Fresh session. Facts used: `git diff` and `git status` of the working tree, the seven task logs, `tools/_lib.py`, ADR 0004, `dev/AUDIT.md`. No claims tables apply (these are not cards).

## Commands run (command, exit code)

- `git status --short`, `git diff` of every listed file: exit 0.
- `grep -nE 'section (9|1[0-2])|Nothing here is built|workflow-v4\.md section|lane-brief\.md section|skill-map' ` over `dev tools .github README.md docs CONTRIBUTING.md`, past logs and AUDIT rows filtered out: exit 0 (hits only). Hits: `dev/backlog/INDEX.md:168`, `dev/backlog/templates/skill-reviewer.md` (point to `dev/skill-map.md` itself, which exists), `dev/e10-fact-survey.md` ("rule 9" and similar, not a section pointer), `dev/decisions.md:109,305,307` (history), `dev/cache/...dmar.c` (kernel text), `tools/mkmanifest:4` ("lane-brief.md section 4b", exists), `tools/hedgelint:33` ("workflow-v4.md section 7", exists). No pointer to a cut section.
- Same grep on `dev/workflow-v4.md dev/orchestrator-checklist.md` only: exit 1 (no match).
- `grep -nE 'section [0-9]|Section [0-9]' dev/skill-map.md`: one pointer to a deleted section (line 200, "(section 2)"); removed (see AR-A3). Other hits name sections 0, 4 that exist.
- `python3 -B tools/test_mkprompt.py`: 11 tests OK, exit 0.
- `python3 -B tools/test_taskcommit.py`: 19 tests OK, exit 0.
- `python3 -B tools/test_lane_brief.py`: 17 tests OK, exit 0.
- `python3 -B tools/validate.py` (after my edits): 196 cards, 19 skills, 0 errors, 171 warnings (card sizes, none from these files), exit 0.
- `yaml.safe_load` of `.github/ISSUE_TEMPLATE/card-request.yml` and `.github/workflows/validate.yml`: parse, exit 0. Dropdown `== list(_lib.TOPICS)`: True, 13 names.
- `test -e tools/<name>` for the 21 names of the README tools row: no MISSING line, exit 0.
- `git diff dev/AUDIT.md`: one line removed, one added (line 3).
- `grep -cE '^[0-9]+\. ' dev/decisions.md`: 34.

## AR-A1: fixed

- The listed hunks are all there: section 9 cut to a two-sentence pointer, sections 10 to 12 gone, line 3 and line 614 and the checklist line 7 re-pointed. No other change in the two files.
- The four extra edits (workflow-v4.md old lines 75, 575, 605, 620) judged: line 75 and line 605 only drop ", see section 9" and "see section 9" from a sentence that stays true; line 575 and line 620 re-point to `dev/decisions.md` entry 29. Entry 29 holds D1 to D4 and the `check-kmsg` default item, so the pointers land on text that exists. The line 620 pointer is slightly wider than the old "item 11" (entry 29 does not name `dev/man-check.md` line 47); left as is, it is a pointer, not a claim. All four are acceptable; approved.
- `dev/logs/AR-A1.md`: the sentence that said the orchestrator approved the four extra edits replaced by the plain fact that the worker made them and AR-R2 reviewed them (also the "Approved extra lines" label). That log edit is the fix.
- Not checked: whether the cut conflict list (old section 9, items 1 to 12) was wanted gone; the task asked for the cut.

## AR-A2: approved

- `git diff dev/lane-brief.md`: line 3 replaced and old sections 6 and 7 deleted; section 5 unchanged. No remaining reference to the deleted sections. Tests pass (above).

## AR-A3: fixed

- `dev/skill-map.md`: sections 2, 3, 6, 7 and the dated note of section 0 deleted; section 0 point 7 lost its "(section 2)" pointer; sections 1, 4, 5 otherwise unchanged. The title of section 1 still says 23 skills; it is recorded in `dev/decisions.md` entry 34 (b), not edited.
- Defect: section 5 decision 6 still said "(section 2)", a deleted section. Removed that pointer only: `would orphan (section 2).` to `would orphan.`.

## AR-A4: fixed

- Dropdown options equal `lib.TOPICS` (True, 13 and 13); both YAML files parse; `CONTRIBUTING.md` and the PR template lose the four test names for one line; the CI step at `validate.yml` line 33 loops over `tools/test_*.py`, so "CI runs each" is true; `.gitattributes` lost only the three lines for files that do not exist.
- Defect (unsupported statement): the new `validate.yml` comment said the `check-man` and `check-kmsg` reports "are not committed". The repo tracks `dev/logs/man-check-2026-11-30.*` and `dev/logs/kmsg-check-2026-11-30.*`, and `dev/decisions.md` entry 29 says `check-kmsg` still writes to `dev/logs/` by default. Removed that clause; the comment now says only that they run on a schedule or by hand. The log `dev/logs/AR-A4.md` still describes the old clause (not in my list; history).

## AR-A5: approved

- `dev/AUDIT.md` changed only on line 3 (`docs/adr/` to `dev/adr/`; `dev/adr/0002-runbooks-with-fixed-template.md` is tracked). INSTALL line 77 matches `tools/build.py --help` (copies cards named in `references.txt` from `deck/cards/` as real files, `--dist` writes the archives). `SOURCES.md` cites ADR 0004 decision 4: the ADR line 4 says `sources` is optional. `commit.md` and `taskcommit.md` edits are true (`tools/taskcommit` exists, both files tracked).
- Remaining stale line, out of scope: `dev/taskcommit.md` still says `validate.yml` hard-codes four tests (the CI now globs).

## AR-B3: approved

- README tools row: all 21 names exist (`test -e`), no `convert`. PROTOCOL: `tools/install.sh` exists; the new 2026-12-04 line matches `dev/decisions.md` entry 34 and the log; the Commits sentence no longer names T192. The only `convert` left in the two files is that removal record.

## AR-D: fixed

- Entries 1 to 33 unchanged except the one appended sentence in entry 13; commit `f88fab1` exists ("E5-P1a: CI runs every tools/test_*.py"); the headings run 1 to 34.
- Entry 34 checked against the repo: (a) `LICENSE` names `runbooks/`, `scripts/`, `docs/adr/0001` and "each runbook": yes. (b) `dev/skill-set.md` says 23, 19 folders exist, four listed skills have no folder (`kernel-oops-triage`, `user-core-analysis`, `debug-artifact-building`, `log-triage`): yes. (c) e3, e5, e10 surveys 263549 bytes, no lane markers; only a comment in `tools/kmsg-check/sources.txt` names e5; ADR 0009 line 8 names e10: yes. (d) ADRs 0005, 0007, 0009, 0011, 0012, 0013 contain `tools/convert`: yes. (e) `scripts/` exists, empty, nothing tracked: yes. (f) no reader of `Card.topic` in `tools/`: yes. (g) D2 to D4 of entry 29: yes. The done list matches the AR-A1, A2, A3, B1, B3 logs.
- Defect (unsupported statement): bullet (h) named candidates (one parametrised topic test, one test harness, one statement of each worker rule, the `EXECUTION.md` Status cut) that no log or repo file in my fact sources shows. Rewrote (h) to the part the repo shows (`fence_step`, `printable`, `is_inside` and the cost-line grammar are defined in several tools; `DEBUG_GLOBS` is in `tools/taskcommit`) and said the other candidates of the review notes are not verified by the entry.
- Not checked: the Context sentence about the architecture review (it rests on notes outside my fact sources).

## Audit rows

| Old claim | New claim | Source |
| - | - | - |
| `validate.yml` comment: check-man and check-kmsg reports are not committed | clause removed | `git ls-files dev/logs` tracks `man-check-2026-11-30.*` and `kmsg-check-2026-11-30.*`; `dev/decisions.md` entry 29 |
| `dev/decisions.md` entry 34 (h): parametrised topic test, test harness, worker-rule statement, `EXECUTION.md` Status cut named as candidates | only the duplicated helpers named; the rest stated as unverified | `grep` for `def fence_step`, `def printable`, `def is_inside`, `DEBUG_GLOBS =` in `tools/` |
| `dev/skill-map.md` section 5 decision 6: "(section 2)" | pointer removed | section 2 no longer exists (AR-A3) |
| `dev/logs/AR-A1.md`: orchestrator approved four extra edits | the worker made them and AR-R2 reviewed them | task text of AR-R2 |

## Files I changed

`dev/skill-map.md`, `.github/workflows/validate.yml`, `dev/decisions.md`, `dev/logs/AR-A1.md`, `dev/logs/AR-R2.md`. Temporary files: none created; tests run with `-B`.

Result: AR-A1 fixed, AR-A2 approved, AR-A3 fixed, AR-A4 fixed, AR-A5 approved, AR-B3 approved, AR-D fixed; validator 0 errors, three test files pass.

STATUS: DONE
cost: in=95000 out=6500 (estimate)

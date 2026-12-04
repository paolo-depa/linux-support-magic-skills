# FU-R1: fresh-session review of the follow-up document tasks

Method: `git status --short`, `git diff` of the working tree, the FU logs, `ls skills`, `git log`. No card steps (no claims tables, no claimcheck). Edits by me: `dev/decisions.md` (entry 35 and the entry 34 pointer), `dev/skill-set.md` (one phrase). No commit.

## FU-T1: approved
- The only change by this task is line 109 of `dev/taskcommit.md` (the validate.yml bullet); the other `dev/taskcommit.md` hunk is FU-E1's example.
- Truth: `.github/workflows/validate.yml` has a loop `for f in tools/test_*.py` (grep line 33); `tools/taskcommit` globs `test_*.py` (grep line 840). The new sentence is true.

## FU-LIC: approved
- `git diff LICENSE`: four wordings only (line 3, line 5, line 11, line 12 with the path `dev/adr/`), plus the approved `where it has any`. Licenses CC-BY-4.0 and Apache-2.0, the `LICENSES/` paths and the Attribution line unchanged.
- Paths exist (`ls`): docs, dev, deck/cards, tools, dev/adr/0001-licensing-and-original-wording.md. `SOURCES.md` is not at the root (only `dev/SOURCES.md`): known open item, not fixed.

## FU-S1: fixed
- `ls skills` = 19 folders; each is a row of a table exactly once (22 table rows = 19 + the 3 old deleted skills of the Existing skills table); five names also appear in prose (a Why cell, Overlap rule), accepted.
- The four unbuilt skills (`kernel-oops-triage`, `user-core-analysis`, `debug-artifact-building`, `log-triage`) occur only under `## Planned, not built`. `Final set: 19 skills`. No `23 skills` left in skill-set.md. Runbooks and T002 deletion list sections are gone.
- skill-map diff: one line, the section 1 title. Other `23` mentions in skill-map (entry 23, verdict count line 162) are untouched on purpose.
- Defect found: the paragraph `### Correction after the log-inspection analysis` said `The deletion list above`, but that list was removed. Fixed to `The T002 deletion list (since removed from this page)`.

| Old claim | New claim | Source |
| - | - | - |
| `The deletion list above called` (list no longer on the page) | `The T002 deletion list (since removed from this page) called` | git diff of dev/skill-set.md, FU-S1 log |

## FU-A1: approved
- `git diff` of the six ADRs (0005, 0007, 0009, 0011, 0012, 0013): 4 added lines each, 0 removed, at the file end, after a blank line; front matter and body unchanged.
- Note text: `tools/convert` is gone (`ls tools/convert` fails); `TOPICS` is in `tools/_lib.py` line 14; `time-dns-tls` occurs in `dev/card-spec.md` and `README.md`; `dev/logs/E10-S0.md` exists. The ADR 0009 sentence about its line 8 survey is true (survey deleted).

## FU-E1: approved
- Deleted: `dev/e3-fact-survey.md`, `dev/e5-fact-survey.md`, `dev/e10-fact-survey.md` (git status ` D`).
- `grep -rn -E "e3-fact-survey|e5-fact-survey|e10-fact-survey"` over dev, tools, .github, README.md, docs, skills (not dev/logs): hits only ADR 0009 lines 8 and 32 (history/note) and `dev/decisions.md` line 308 (entry 34 bullet (c), history, accepted). Exit 0 with those hits.
- taskcommit example: keys `batch`, `commit`, `subject` (starts with id and colon), `path`, `log` are all defined in the same file; `dev/e11-fact-survey.md` and `dev/logs/E11-0.md` exist. Valid.
- `tools/kmsg-check/sources.txt`: one comment line changed (line 241).

## FU-D: fixed
- Diff holds the three repoints, the entry 34 sentence and entry 35. Facts checked: `git rev-list --count 7ffa153..33d286a` = 23; `git reflog show origin/main` = `33d286a ... update by push` after `7ffa153 ... update by push`; the 19 skills; `scripts/` absent; `dev/logs/E5-S0.md` and `E10-S0.md` exist; `dev/SOURCES.md` exists and LICENSE line 12 still says `SOURCES.md`.
- Defects (plan stated as done) and fixes:
  - (f) said `Card.topic is removed`; `tools/_lib.py` still has it. Now `planned for removal ... (not done yet)`.
  - (h) said `the design is in dev/logs/FU-C0.md and the result is in ...`; `dev/logs/FU-C0.md` does not exist. Now a plan, design to be written, file not present yet, result will be in the commit messages.
  - Entry 34 pointer said `answered in entry 35`, but D2 and the LICENSE root path stay open. Now `taken up in entry 35`.
  - Entry 35 bullets were indented 3 spaces (broken nesting under `35. `); now 4 spaces like the other entries.
- Not checkable from my fact sources: (g) D3 `writer target stays at 560 tokens` and D4 `approved in principle` are human decisions; the brief says 560 for the writer limit, consistent. Entry 29 itself says 520 as a proposal.
- Entry 34 bullet (c) still names the three file names: accepted as history.

| Old claim | New claim | Source |
| - | - | - |
| (f) Card.topic is removed in the tool round below | (f) planned for removal, not done yet | tools/_lib.py still defines Card.topic; FU-D log |
| (h) design is in dev/logs/FU-C0.md, result is in the commit messages | plan, not yet done; the design file is to be written and does not exist; result will be in commit messages | `ls dev/logs` has no FU-C0.md |
| entry 34: items (a) to (h) are answered in entry 35 | items (a) to (h) are taken up in entry 35 | entry 35 Status keeps D2 and LICENSE line 12 open |

## FU-R: approved
- `ls scripts` fails (folder gone); `git status` shows no scripts entry (empty untracked folder, nothing tracked).

## Commands (exit codes)
- `python3 tools/validate.py`: exit 0, `196 cards, 19 skills: 0 errors, 171 warnings` (before and after my edits).
- `python3 tools/test_taskcommit.py`: exit 0, 19 tests OK.
- `python3 tools/test_kmsg.py`: exit 0, 8 tests OK.
- grep survey names (above): exit 0 with the three accepted hits; `ls tools/convert`, `ls scripts`, `ls SOURCES.md`: exit 2 (absent).
- `git status --short` shows only the allowed files plus FU logs; no file outside the list changed by me.

Result: FU-T1, FU-LIC, FU-A1, FU-E1, FU-R approved; FU-S1 and FU-D fixed. Open for the human: LICENSE line 12 root `SOURCES.md`; skill-map still has 23-skill entries and a count line (section 1 title only was in scope).

STATUS: DONE
cost: in=60000 out=5000 (estimate)

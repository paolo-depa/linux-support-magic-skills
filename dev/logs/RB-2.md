# RB-2: entry 13 triage (taskcommit.md section-6 conflicts)

Read-only triage of the next unclaimed entry of the "Open now" list in `dev/decisions.md` (entry 3 is a fetch list that needs the human; entry 5 was triaged in RB-1; entry 6 and 7 are older human-owned questions; entry 13 is the entry the standing instruction names). Date 2026-12-22. No network, no git write. The tree was clean at the start (`git status --short` empty; HEAD `5528754`). This log is the only file written; nothing was fixed.

Entry 13 as recorded: four conflicts from `dev/taskcommit.md` section 6; Status "one fixed here, three open". Re-verified all four against the current tree. The Status is out of date: three of the four are fixed or are not conflicts any more, and the fourth is a documented convention that a tool depends on.

## Items

### (i) EXECUTION naming (`tools/validate`, `tools/export` without `.py`): FIXED

- `grep -rnE "tools/(validate|export|build)( |\`|$)" dev/backlog/*.md` finds no hit; `dev/backlog/EXECUTION.md` rule 2 now reads "builds the manifest with `tools/mkmanifest`, runs `tools/taskcommit` as a dry run and then with `--apply`" and names no extensionless validate/export. The extensionless names exist only for tools that really have none (`tools/taskcommit`, `tools/mkmanifest`, `tools/lanecheck`).
- Matches the recorded fix of 2026-12-02. Nothing to do.
- Residual: `dev/taskcommit.md` section 6 still lists this as a conflict (see "Stale text in taskcommit.md" below).

### (ii) CI hard-codes four tests: FIXED

- `.github/workflows/validate.yml`, step "Tool tests": `for f in tools/test_*.py; do echo "== $f"; python3 "$f"; done` under `set -e`. Introduced by commit `f88fab1` (E5-P1a). 25 `tools/test_*.py` files exist today, all covered by the glob.
- `tools/taskcommit` globs the same way (section 2, step 3). The section-6 line already reads "runs every `tools/test_*.py`; this tool globs the same way", i.e. it is no longer a conflict.
- Nothing to do.

### (iii) `dev/logs/T016.md` two STATUS lines; `T167.md` ends `NEEDS_INPUT`; "taskcommit needs `allow-status`": STALE AS A TOOL GAP, residual is a documented exception

Evidence of the present state:

1. `allow-status` already exists. It was part of the first build (commit `40efaa7`, T192): manifest key at `tools/taskcommit:42` and `:47` (flag), parsed at `:215`, used at `:523` (merge-logs lane rule) and `:737`/`:739` (the per-log STATUS rule); design text in `dev/taskcommit.md` sections 1, 4 and 5 item 8; test at `tools/test_taskcommit.py:796` (a `NEEDS_INPUT` log merges with `allow-status`, is refused without). So "taskcommit needs `allow-status`" is not open.
2. `dev/logs/T016.md` still has two STATUS lines: line 219 `STATUS: DONE`, line 222 `STATUS: DONE (fix applied after review)`. Unchanged since its commit. `allow-status` does not help here: the gate refuses more than one STATUS line unconditionally (`tools/taskcommit:521-522` for a merge-logs lane, `:734-735` for the entry log: "exactly one is allowed"). `tools/lanecheck` also FAILs two lines (`log-status`, `:172`).
3. `dev/logs/T167.md` is NOT reworked. The premise in the task text does not hold for this file: it last changed in commit `3c1cc93` and still ends (line 22) `STATUS: NEEDS_INPUT: level C needs a named local model; levels A and B reported in dev/log-eval-report.md`, then the cost line. What changed is the world around it: the model was named (decision 1, answered 2026-12-02, Qwen3.8-27B-FP8 on vLLM) and the Level C runner and grader were built and reviewed in other task logs (`dev/logs/L-3.md` verdict `fixed`, `FU-C1.md`, results `dev/logs/levelc-2026-12-21*`, `levelc-2026-12-22*`). So the NEEDS_INPUT end is historically true for T167 as of its date and stale as a statement about the project.
4. Reach of both logs: they only matter if a manifest names them as `log` (or `merge-logs` lane). Both tasks are long committed; no manifest and no `verdict-log` refers to either (there is no `dev/backlog/manifests/` entry for them; grep of `dev/logs` and `tools/` finds only mentions in E5-P1b and the decisions text). E5-P1b (`dev/logs/E5-P1b.md` lines 118-125) already verified in a copy: the gate refuses T016 with `2 STATUS lines` and T167 with `only STATUS: DONE is accepted`, and only when named. Nothing re-submits them.
5. Does a second STATUS line mask the verdict? Weighed: the verdict gate does not read STATUS lines. It matches literal `<id>: approved|fixed` lines in the `verdict-log` (section 4). The STATUS gate refuses two lines instead of picking one, so there is no first-wins or last-wins ambiguity to exploit. The gate's purpose (a literal, unambiguous, single completion line) is met in the tool; the two old logs are outside its reach, not defeating it.

Minimal fixes considered:
- A. Documented exception (recommended): close the sub-item as "allow-status exists since T192; T016 and T167 are closed history, never re-submitted; the gate refuses them if they ever are". Cost: one decisions.md line and one taskcommit.md section-6 edit. No tools/ change, no log edit.
- B. Edit the two closed logs (T016: rename the second line to a non-STATUS form such as `Status after the review fix: DONE`; T167: replace the NEEDS_INPUT line with `STATUS: DONE` plus a note that level C ran later). Small, but it rewrites closed task history; for T167 it would turn an honest "stopped for input" record into a DONE it did not have at the time. Not recommended.
- C. Extend `allow-status` (for example to permit a second line). Not recommended: it weakens the one-line rule for logs that nobody submits, changes `tools/` (protected, `allow-protected` plus the strongest-tier gate) and widens the gate that exists to stop ambiguity.

Classification: no tool gap; resolvable by a later lane under the standing approvals (the edit is in `dev/decisions.md` and `dev/taskcommit.md`, inside the existing structure). It needs no human decision: `allow-status` already exists and was part of the T192 design the human accepted; AGENTS.md "Authority" lists the card schema and command tags, not the taskcommit manifest keys. See "Human questions" for the one optional point.

### (iv) `dev/AUDIT.md` card sub-headings at H2 inside a lane section: STILL OPEN as a fact, but it is a convention, not a defect

Evidence:
- `dev/AUDIT.md` (2200 lines) holds 54 `### Lane` headings. Counting kebab-case card headings and `.jsonl` question-draft headings written as `## ` after a lane heading: 162 of 166, spread over 25 review blocks (T061, T063, T072-a/b, T073, T074/b/c, T075/b/c, T076-*, T202, WF-RV, N1-P, N2-P, N3-P2, RT-1, SR, and others). It is therefore the standing shape, not a single defect (the original note names only "T061 Lane R4").
- Why: `dev/taskcommit.md` section 3, `merge-audit`: "Everything else stays, including the lane's own `##` card headings" and merge-logs "none is demoted". The tool keeps lane bytes verbatim.
- Does `tools/validate.py` check heading levels in `dev/` or AUDIT? No. `validate.py` has no `AUDIT` or `dev/logs` check; its `## ` handling is for card and skill bodies only. E5-P1b says the same ("not inspected at all").
- A consumer depends on the H2 level: `tools/hedgelint` `--calibrate` (`load_audit`, `:317-354`) splits blocks on `## ` headings that match `BLOCK_HEADING_RE` and takes any other `## ` heading as the current card (`current_card = None if BLOCK_HEADING_RE.match(title) else title`). Demoting the card headings to H4 would make it lose the card attribution of every row, silently, and would need `tools/hedgelint` and `tools/test_hedgelint.py` changes (protected `tools/`).

Minimal fix options:
- A. Close as a documented convention (recommended): the H3-lane/H2-card shape is how `merge-audit` writes the audit and what `hedgelint --calibrate` reads; no validator rule is wanted. Record the convention in `dev/taskcommit.md` section 3 or 6 ("card headings stay H2 inside a lane; hedgelint --calibrate reads them").
- B. Normalise to H4 across about 160 headings, with `merge-audit` demoting and `hedgelint` changed. Large, touches protected `tools/`, rewrites a long audit file and the "old bytes are an unchanged prefix" guarantee, gains only a cosmetic outline. Not recommended.

Classification: resolvable by a later lane (dev/ text only). No human decision: it changes no authority-list item.

### Stale text in taskcommit.md (for the closing lane, not fixed here)

`dev/taskcommit.md` section 6 "Conflicts (nothing edited)" still lists all four as conflicts, and each of its four lines (EXECUTION, CI, T016/T167, AUDIT) is now answered above. Section 1 and 4 already document `allow-status`. Suggested replacement for the section-6 conflicts block (a later lane writes it; wording in the original, no copied prose):

- Conflicts: none open. EXECUTION rule 2 now names `tools/mkmanifest` and `tools/taskcommit`; `.github/workflows/validate.yml` loops over every `tools/test_*.py`, as this tool does; `allow-status` exists (sections 1, 4, 5) and `dev/logs/T016.md` (two STATUS lines) and `dev/logs/T167.md` (`NEEDS_INPUT` end) are closed history that no manifest names; card headings at H2 inside an H3 lane in `dev/AUDIT.md` are the convention `merge-audit` keeps and `tools/hedgelint --calibrate` reads. Recorded in `dev/decisions.md` entry 13.

Remaining item in section 6, unchanged: the first conflict (`PROTOCOL.md` says verdict and merge are one commit) is not in entry 13 and was not examined.

## Human questions (if any)

None required. All four sub-items are either fixed or resolvable by a later lane inside the existing structure, and none touches the AGENTS.md authority list (supported releases, license, card schema and tags, top-level folders, personas, skill set, card IDs). The truth rules the question warned about (tags, `lab`, review gate) are not changed by `allow-status`: it only lets a non-DONE single STATUS line pass a commit for one named entry, it exists already and it is covered by a test.

Optional, for the human only if they want T016 or T167 rewritten (otherwise recommendation stands):
1. Should the closed logs `dev/logs/T016.md` and `dev/logs/T167.md` be edited to carry one DONE STATUS line? Options: A (recommended) leave them as history and record the exception; B edit the two logs; C widen `allow-status` in `tools/taskcommit`. Recommendation A: B rewrites the record of why T167 stopped, C weakens the one-STATUS-line gate for logs nobody submits.

## Closing wording

For a later lane to close entry 13 in one edit. In `dev/decisions.md`, replace the entry 13 options list and Status with:

```
    - Options and status:
      - EXECUTION naming: fixed 2026-12-02; verified 2026-12-22 (RB-2): `dev/backlog/EXECUTION.md` rule 2 names `tools/mkmanifest` and `tools/taskcommit`, no extensionless validate/export remain.
      - CI hard-codes four tests: fixed (commit f88fab1); `.github/workflows/validate.yml` loops over every `tools/test_*.py`.
      - `dev/logs/T016.md` two STATUS lines, `T167.md` `NEEDS_INPUT` end: `allow-status` exists in `tools/taskcommit` since T192 (tested); both logs are closed history that no manifest names, and the gate refuses them if one ever does; closed as a documented exception, no log or tool edit.
      - `dev/AUDIT.md` card sub-headings at H2 inside a lane section: the convention `merge-audit` keeps (about 160 headings, 25 blocks) and `tools/hedgelint --calibrate` reads; `validate.py` does not check it; closed as convention, no change.
    - Recommendation: none beyond the fixes named.
    - Status: answered 2026-12-22 (RB-2): all four closed (two fixed, two documented exceptions); no tool or card change; see dev/logs/RB-2.md.
```

And in the same lane:
- delete the `- entry 13: Conflicts listed in ...` bullet from the "Open now" list;
- replace the `dev/taskcommit.md` section-6 "Conflicts (nothing edited)" block with the replacement text under "Stale text in taskcommit.md" above, keeping the `PROTOCOL.md` verdict-and-merge bullet as is;
- commit with the task id first, for example `RB-2: close decisions entry 13 (taskcommit section-6 conflicts)`.

Gate points for that lane: no `tools/` edit, so no `allow-protected`; `python3 -B tools/validate.py` must still report 0 errors (it does not read these files).

## Checks

- `git status --short` at start: empty; at end: only `?? dev/logs/RB-2.md`.
- `python3 -B tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` or scratch file created.

STATUS: DONE
cost: in=95000 out=6500 (estimate)

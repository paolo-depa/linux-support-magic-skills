# TC-1: taskcommit merge-audit refuses a lane without a carrier H1 (entry 24 (k))

Entry 24 (k) of `dev/decisions.md`, fix approved by the human on 2026-12-22 ("fix in the next tooling plan"). Spec taken verbatim from `dev/logs/RB-4.md` item (k). The rejected alternative (drop the line only when it starts with `# `, keep it otherwise) was not implemented: the check fails closed. Only `tools/taskcommit`, `tools/test_taskcommit.py`, `dev/taskcommit.md` and this log were written; no git write command, no network. The tree also holds `tools/man-check/packages.txt` from a concurrent lane; it was not touched.

## Changes

1. `tools/taskcommit`, `audit_body` (now lines 545 to 559), after the empty-file check:

   before:
   ```
       if first is None:
           raise Refusal(f"{lane.raw}: an empty lane file")
       body = lines[first + 1:]
   ```
   after:
   ```
       if first is None:
           raise Refusal(f"{lane.raw}: an empty lane file")
       if not lines[first].startswith("# "):
           raise Refusal(f"{lane.raw}: the first non-blank line must be an H1")
       body = lines[first + 1:]
   ```

   Same text and behaviour as `log_body` (lines 516 to 517). `Refusal` already exits 1 with `taskcommit: refused: <text>` on standard error (`main`, lines 1004 to 1006 after the edit), so the refusal names the lane file and the rule. The docstring ("drop the carrier H1") stays true; no other line of `audit_body` changed.

2. `tools/test_taskcommit.py`, new test `test_merge_audit_refuses_a_lane_without_a_carrier_h1`, placed right after `test_merge_audit_appends_keeps_headings_and_checks_tables` (the table-check cluster, before the `-- acceptance 7 --` marker). The lane is `"## card\n\n| a | b |\n| - | - |\n| 1 | 2 |\n"`; the test asserts `--apply` exits 1, standard error holds the lane path and `must be an H1`, and `dev/AUDIT.md` bytes and `HEAD` are unchanged. The refusal it asserts is `f"{lane.raw}: the first non-blank line must be an H1"`. Every audit lane of the existing tests already carries an H1 (`# T6 carrier`, `# C`), which is the untested gap RB-4 named.

3. `dev/taskcommit.md`:

   before (line 73): "`merge-audit` appends `## <audit-heading>`, `<audit-sentence>`, then per lane `### Lane <id>` and the file body without its first non-blank line (the carrier H1) and without edge blank lines. Everything else stays, including the lane's own `##` card headings."
   after: "`merge-audit` appends `## <audit-heading>`, `<audit-sentence>`, then per lane `### Lane <id>` and the file body without its first non-blank line (the carrier H1) and without edge blank lines; a lane whose first non-blank line is not an H1 is refused. Everything else stays, including the lane's own `##` card headings."

   before (acceptance 6, line 95): "carrier H1 dropped, card headings kept."
   after: "carrier H1 dropped, card headings kept; a lane whose first non-blank line is not an H1 is refused."

## Checks

- Full suite `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1309 tests in 58.960s` / `OK` (1309 tests; the count includes tests added by concurrent lanes).
- New test alone: `Ran 1 test in 0.119s` / `OK`.
- Mutation check: a copy of `tools/taskcommit`, `tools/test_taskcommit.py` and `tools/_lib.py` in `/tmp/opencode/tc1-mut` with the `audit_body` refusal block deleted; the new test then fails: `Ran 1 test in 0.271s` / `FAILED (failures=1)` (the run exits 0 and appends the block, so the exit-code assertion fails). The copy was deleted afterwards.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` or `.pyc` anywhere in the tree; no scratch file left. Only files written: the three above and this log.

STATUS: DONE
cost: in=52000 out=3600 (estimate)

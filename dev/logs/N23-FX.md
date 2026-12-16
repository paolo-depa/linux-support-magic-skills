# N23-FX: N23 test-gap fixes (2 review defects: the lab:5478 reader test, the 5 code keywords)

Files changed: tools/test_lab.py, tools/test_validate.py, dev/logs/N23-FX.md (this log)

## Fixes

1. `tools/test_lab.py` (defect 1, reader at `tools/lab` 5478): new
   `RunScenarioTest.test_claim_on_a_tool_card_records_the_subject_verified`
   plus the module constant `TOOL_CARD`. The card declares `tool: readelf`,
   `tools: [readelf, cat]` and `verified: man`, with a `readelf -h <FILE>`
   row tagged `man` (subject row) and a `cat /proc/<PID>/maps` row tagged
   `unverified` (helper row). The test first pins the two readings with
   `lib.subject_verified`: `man` for `tool: readelf` (per-subject lowest) and
   `unverified` for `None` (all-rows lowest). It then runs one `claim` step on
   that card (the same `self.write` + `lab.run_scenario` path as
   `test_claims_confirmed_and_contradicted`) and asserts the written claim
   result has `goal == "claim"`, passes `lab.check_result`, and
   `previous_tag == "man"` - the per-subject `verified` the reader reads, not
   the all-rows value `unverified`.

2. `tools/test_validate.py` (defect 2, ADR 0015 open detail 5): new
   `LeadingBinaryTest.test_each_code_keyword_has_no_binary`. A dict maps each
   keyword to a line that starts with it and whose first token otherwise
   matches `^[a-z][a-z0-9_.+-]*$`: `from drgn...`, `import os`, `for f in ...`,
   `while true; do x; done`, `if x:`, `print x`, `do work`, `done`, `then`.
   The test asserts the dict keys equal `lib.CODE_KEYWORDS` (so a new keyword
   forces an update) and that `leading_binary` returns `None` for each line.
   This pins the five words the review found missing (`import`, `if`, `do`,
   `done`, `then`) alongside the four already covered. The existing
   `test_code_lines_have_no_binary` is unchanged.

No implementation file (`tools/_lib.py`, `tools/validate.py`, `tools/check-man`,
`tools/lab`), card, doc or ADR was touched, and no existing test was weakened.

## Verification

a. `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`:
   `Ran 1145 tests in 57.208s`, `OK` (1143 before, +2 new tests).
b. `python3 -B tools/validate.py`: `212 cards, 20 skills: 0 errors, 2 warnings`, exit 0.
c. `git status --short`: modified `tools/test_lab.py` and `tools/test_validate.py`
   (this lane), the N23-M tool edits (`tools/_lib.py`, `tools/check-man`,
   `tools/lab`, `tools/test_check_man_out.py`, `tools/validate.py`), the N23-D
   docs (`dev/GLOSSARY.md`, `dev/card-spec.md`, `dev/digest.md`, `dev/lab.md`,
   `dev/man-check.md`, `dev/worker-brief.md`) and the N23-ADPT edits
   (`dev/adr/0004-rag-corpus-of-cards.md`, `dev/adr/0015-verified-per-subject-tool.md`,
   `dev/decisions.md`); untracked `dev/logs/N23-0.md`, `N23-ADPT.md`, `N23-D.md`,
   `N23-H.md`, `N23-M.md` and this log. Nothing else.
d. No scratch file and no `__pycache__`/`*.pyc` left (checked with `find`).

STATUS: DONE
cost: in=42000 out=6500 (estimate)

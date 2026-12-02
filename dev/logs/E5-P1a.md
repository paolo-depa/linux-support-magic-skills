# E5-P1a - CI runs every tool test

## Change

`.github/workflows/validate.yml`: the four hard-coded test steps
("Validator tests", "Message checker tests", "Man checker tests",
"Skeleton tests") are replaced by one step, "Tool tests", which runs every
`tools/test_*.py` in filename order:

```yaml
      - name: Tool tests
        run: |
          set -e
          for f in tools/test_*.py; do
            echo "== $f"
            python3 "$f"
          done
```

Effect: a new `tools/test_*.py` is picked up without editing the workflow, and
`set -e` (bash `-e` is the Actions default on top of this) makes the step fail
with a non-zero exit as soon as one test file fails. `tools/test_taskcommit.py`
and `tools/test_fixtures.py`, previously not run in CI, now run.

Nothing else changed: step order, the `pip install ... skills-ref` step, the
trailing comment block, actions and dependencies are untouched.

## What I ran

1. Same loop locally, with `bash -e -c 'for f in tools/test_*.py; do ... done'`
   (no network flags). All six files ran and all passed, exit 0:
   `test_fixtures` (5), `test_kmsg` (8), `test_man` (8), `test_skeleton` (10),
   `test_taskcommit` (10), `test_validate` (10).
2. YAML parse with `python3 -c "import yaml, ..."`: module is present, file
   parses, and the parsed step list is `[checkout, setup-python, Validate cards
   and skills, Index is up to date, Skill references are up to date, Tool
   tests, Retrieval eval, Installer syntax, Agent Skills reference validator]`.
3. `git diff -- .github/workflows/validate.yml`: only the test steps in the
   hunk at lines 27-43 changed.

Not run: `tools/export.py`, `tools/build.py` (out of scope for this task).

STATUS: DONE
cost: in=6500 out=900 (estimate)

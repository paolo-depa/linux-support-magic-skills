# E5-P1b - dry run of tools/taskcommit (no commit)

## Scope

Read `dev/taskcommit.md`, `tools/taskcommit`, `tools/test_taskcommit.py`.
Ran the tool in its dry-run mode against a throwaway manifest, once in
`/home/depa/git/linux4AI` and once in a byte copy of the tree under
`/tmp/opencode/E5-P1b/repo`. No `--apply` was ever passed. Nothing was
pushed, fetched, cloned over the network or installed.

Dry-run mode: **`--apply` is the only mode switch**; omitting it is the dry
run (docstring lines 11-13, `argparse` in `main`). There is no `--check`
flag. So there is no flag that must be remembered in order to stay safe.

Manifest used (real tree), scratch file outside the repository:

```
batch: E5-P1b-TRIAL
commit: E5-P1b-TRIAL
subject: E5-P1b-TRIAL: throwaway dry run of tools/taskcommit
path: dev/decisions.md
path: dev/logs/E5-D.md
log: dev/logs/T002.md
```

A `log` must be repository-relative and must exist: `split_relative` refuses
an absolute path, so the trial log could not sit in `/tmp/opencode`. I used
an existing tracked log with one DONE line and one cost line instead.

## Real-tree run

`git log --oneline -n 1` before: `2ba46ca T196: retrieval questions for every
card without one (112 added)`. Status before: `M .github/workflows/validate.yml`,
`M dev/decisions.md`, `?? dev/logs/E5-D.md`, `?? dev/logs/E5-P1a.md`.

`python3 -B tools/taskcommit /tmp/opencode/E5-P1b/manifest.txt` -> exit 1:

```
batch E5-P1b-TRIAL: dry run
check: python3 tools/export.py
check: python3 tools/build.py
check (dry run): python3 tools/validate.py (skipped)
check: python3 tools/export.py --check
check: python3 tools/build.py --check
check (dry run): python3 tools/eval.py --fail-under 0.8 (skipped)
check (dry run): python3 tools/test_fixtures.py (skipped)
... one line per tools/test_*.py, all skipped ...
checks passed

taskcommit: refused: unexpected change: .github/workflows/validate.yml, dev/logs/E5-P1a.md
```

After: HEAD, `git status --short`, `git diff --cached --name-only`, the index
(`git ls-files -s` hash), `sha256sum deck/index.jsonl` and the hashes of every
`skills/*/references/*.md` are identical to the values taken before. Nothing
staged, nothing committed, no `__pycache__`.

Reading of the refusal: the two paths named are exactly the changes that do
not fall under the entry's paths. `dev/decisions.md` and `dev/logs/E5-D.md`
were accepted because the manifest claims them, **not** because the tool
knows which task owns them.

## Copy-tree run (clean tree)

Same tool, same repo copied to `/tmp/opencode/E5-P1b/repo`, other workers'
changes reverted and the trial log `dev/logs/E5-P1b-TRIAL.md` created. Exit 0,
tail of output:

```
checks passed
would stage: dev/logs/E5-P1b-TRIAL.md
would commit E5-P1b-TRIAL: throwaway dry run
report:
log dev/logs/E5-P1b-TRIAL.md: STATUS: DONE
log dev/logs/E5-P1b-TRIAL.md: cost: in=0 out=0
git status --short:
?? dev/logs/E5-P1b-TRIAL.md
dry run: nothing was written
```

HEAD, index and file hashes unchanged; the file was not created. This is the
behaviour the design asks for, except for the points below.

## Findings that matter for real use

1. **A dry run does write one tracked file.** `run_checks` deliberately does
   not skip `tools/export.py` and `tools/build.py`; it runs them. `export.py`
   always rewrites `deck/index.jsonl`. In both runs the bytes were identical
   (index was up to date) so git stayed clean, but the mtime of
   `deck/index.jsonl` jumped to the moment of the run. On a stale index a dry
   run would modify a tracked file and still print "nothing was written".
   `build.py` only writes when a reference copy differs, so it is quiet while
   the tree is consistent.
2. **A folder path claim swallows other tasks' files.** In the copy I added
   an untracked `dev/logs/OTHER-TASK.md` and used `path: dev/logs/`; the tool
   planned `would stage: dev/logs/E5-P1b-TRIAL.md dev/logs/OTHER-TASK.md`
   without a word. Entries must therefore name files, never `dev/logs/`,
   otherwise a parallel worker's file rides along.
3. **A dry run does not run validate, eval or the tool tests** - they are
   printed as `(skipped)`. Only `export.py`, `build.py` and the two `--check`
   forms execute, so "checks passed" in a dry run says nothing about
   validation or the test suite; those fail only during `--apply`.
4. `dev/backlog/protected.txt` does not exist in this tree, so the
   protected set is only `tools/`, `dev/adr/` and `AGENTS.md`. Any modified
   pilot card would not be caught.
5. Cosmetic: a refusal exits before the summary, so the "dry run: nothing was
   written" line is missing on the refusal path.
6. The tool's own tests pass: `python3 -B tools/test_taskcommit.py` = 10 tests,
   OK, and it leaves the tree unchanged.

## Verdict

Safe in the sense that the dry run never staged, committed, amended, reset or
cleaned, and it named the unrelated changes instead of touching them. Safe for
real `--apply` on E5 **only** if every entry lists individual files and the
index is regenerated in a `generated` entry (it is very likely up to date; a
dry run still rewrites it).

The three open issues named in `dev/taskcommit.md` do not block an E5 commit:
`dev/logs/T016.md` (two STATUS lines) and `dev/logs/T167.md` end-file state
only refuse when that log is named in the manifest - verified in the copy,
exit 1 with `refused: dev/logs/T016.md: 2 STATUS lines` and
`refused: dev/logs/T167.md: ... only STATUS: DONE is accepted`. The AUDIT.md
H2-in-H3 sub-heading level is not inspected at all, so it stays as it is.

STATUS: DONE
cost: in=110000 out=6000 (estimate)

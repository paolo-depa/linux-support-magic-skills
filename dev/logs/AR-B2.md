# AR-B2: Delete runbooks/ tree

Task AR-B2. Lane: AR-B2. Goal: delete the 13 tracked files of runbooks/ and the now-empty folders.

## Changes

- Deleted 13 files via `rm`: runbooks/collection/{support-data-collect,support-data-read}.md, runbooks/kernel/{cpu-lockup-analysis,hung-task-analysis,kdump-enable-verify,kdump-trigger-test,kdump-vmcore-locate,kernel-debuginfo-install,kernel-vmcore-open,rcu-stall-analysis,sysrq-capture-state}.md, runbooks/memory/{oom-kill-analysis,slab-kernel-memory-growth}.md
- Removed empty directories via `rmdir`: runbooks/collection, runbooks/kernel, runbooks/memory, runbooks/
- Pre-check `find runbooks -type f` matched exactly the 13 tracked files; no untracked files present.

## Checks

- `ls runbooks` → No such file or directory
- `git status --short | grep runbooks` → exactly 13 ` D runbooks/...` paths, nothing else of mine
- `tools/validate.py` → 196 cards, 19 skills: 0 errors, 171 warnings
- `tools/build.py --check` → "19 skills, references up to date"

Result: runbooks/ fully removed; all acceptance criteria met.

STATUS: DONE
cost: in=1800 out=600 (estimate)

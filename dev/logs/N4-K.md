# N4-K: survey row KD-4 corrected (lockdep headers)

Lane: N4-K. Role: editor, tier M.

Files changed: dev/e4a-fact-survey.md, dev/logs/N4-K.md.

Sources: AUDIT block `kernel-lockdep-and-kmemleak-report-strings-and-table-limits` (row 1: header is `WARNING: inconsistent lock state`, followed by the line `inconsistent {%s} -> {%s} usage.`), dev/logs/N3-P2.md fix 1, grep of /usr/src/linux-7.3.6-2/kernel/locking/lockdep.c.

## Edit
The row `| KD-4.` at lines 128 (E4-KDBG), 168 (E4-KDET) and 206 (E4-KDRP) was replaced by one new row, identical in the three places. Claim now lists the three headers `WARNING: possible circular locking dependency detected`, `WARNING: possible recursive locking detected`, `WARNING: inconsistent lock state`, and says `inconsistent {%s} -> {%s} usage.` is the line that follows the last header, not a header. Source, provable `yes` and tag `unverified` kept. Quote is now `"WARNING: inconsistent lock state"` from the file.

## Grep evidence (now, 7.3.6-2 tree)
`grep -n -e "possible circular" -e "possible recursive" -e "inconsistent lock state" -e "inconsistent {" lockdep.c`:
- 2006: `pr_warn("WARNING: possible circular locking dependency detected\n");`
- 3066: `pr_warn("WARNING: possible recursive locking detected\n");`
- 4061: `pr_warn("WARNING: inconsistent lock state\n");`
- 4065: `pr_warn("inconsistent {%s} -> {%s} usage.\n",`
The old row cited 4065 as a header; 4061 was missing.

## Checks
- `grep -c -x -F` new row: 3; old row: 0.
- `git diff --numstat dev/e4a-fact-survey.md`: 3 3.
- `tools/lane-brief E4-KDRP`: exit 0; `tools/lane-brief E4-KDET`: exit 0.
- `tools/validate.py`: 211 cards, 20 skills: 0 errors, 185 warnings.
- `git status --short`: only dev/e4a-fact-survey.md is mine; `dev/logs/N4-V.md` (untracked) belongs to another lane.

Result: KD-4 corrected in three copies, validator 0 errors.
STATUS: DONE
cost: in=25000 out=3000 (estimate)

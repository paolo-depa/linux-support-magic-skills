# N24-FX: N24 AUDIT entry (strace down-move, ADR 0015 decision 9)

Files changed: dev/AUDIT.md, this log

## What was added

The review gate (dev/logs/N24-H.md, VERDICT: approved) found the strace down-move (verified man -> unverified, an over-claim correction) was applied to the card but not logged to AUDIT, as ADR 0015 decision 9 requires. The paste-ready block from dev/logs/N24-D.md "## AUDIT rows (down-moves)" was copied exactly and inserted as a new section at the end of dev/AUDIT.md.

Section heading and row as inserted:

## N24 first tool: batch (down-moves) (2026-12-16)

A card that declares `tool: T` shows `verified` per ADR 0015: the lowest tag over the subject rows, and `unverified` when no row is led by `T`. A fall corrects an over-claim.

| Old claim | Finding | Source |
| - | - | - |
| strace-output-line-formats had `verified: man`, although the card teaches strace output and its three Commands rows are `grep` over a saved trace file; no row runs strace and no strace text was checked for any family | `verified: unverified` with `tool: strace`: no command row is led by `strace`, so ADR 0015 decision 5 sets `unverified`. The row tags stay `man` (each `grep` flag was checked against grep's man page); only the card-level value changes | dev/adr/0015-verified-per-subject-tool.md decisions 5 and 9 and the Context (the T061 case of dev/decisions.md entry 6); the card's Commands rows: grep -n "^--- ", grep -n "^+++ ", grep -n "= -1 " (all led by grep, all `man`) |

Where: appended at the very end of dev/AUDIT.md, immediately after the last existing section `## N21 fixture regex fixes (level C C2) (2026-12-15)`. dev/AUDIT.md is ordered chronologically (newest last); N24 follows N21, so the new section is the final one. A single blank line separates it from the previous section, matching the file's section spacing.

## Format notes

None. The N24-D block already used dev/AUDIT.md's exact convention for a batch section: a `## <title> (date)` heading, an intro sentence, then a 3-column table `| Old claim | Finding | Source |` with the `| - | - | - |` separator row. No reformatting or content change was required.

## Verification

- `git status --short`: ` M dev/AUDIT.md` plus the existing untracked lane logs `dev/logs/N24-0.md`, `N24-D.md`, `N24-H.md`, `N24-W.md` and this new `N24-FX.md`. (The other tracked modifications — three cards, deck/index.jsonl, and two skill references — are from the writer lane N24-W, not this lane; they were already present and were not touched here.)
- `git diff dev/AUDIT.md`: only the new section (heading, intro sentence, table) added at the end; no existing AUDIT entry was reordered, reformatted or changed.
- `python3 -B tools/validate.py`: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing, unrelated to AUDIT.md). AUDIT.md is not a card, so the result is unaffected.

STATUS: DONE
cost: in=45000 out=6000 (estimate)

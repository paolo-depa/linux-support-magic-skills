# DH-1b: entry 8 Status tail closed (both K-1 items fixed, per DH-2)

## Changes
- dev/decisions.md entry 8, Status line only. The open-items tail was replaced with the closing wording quoted in DH-2.md "Fixes applied", last bullet, verbatim (including the commit-id grouping "K-1b/K-2b, 1dde78f" as the reviewer recorded it); the rest of the line is untouched.
  - Before: `   - Status: the env -u parse was fixed in N5 (2026-12-14, N5-P, tested); B1 and B2 were already implemented in N9 (commit 263d54f, reviewed N9-R, pipe test fixed N9-FX) and verified against real cards in K-1 (2026-12-21); two new open items recorded in dev/logs/K-1.md: the pr_fmt prefix (false absent on lines whose prefix comes from pr_fmt) and placeholder substitution in signature() (false absent/changed when a claim carries a placeholder).`
  - After: `   - Status: the env -u parse was fixed in N5 (2026-12-14, N5-P, tested); B1 and B2 were already implemented in N9 (commit 263d54f, reviewed N9-R, pipe test fixed N9-FX) and verified against real cards in K-1 (2026-12-21); the two open items recorded in dev/logs/K-1.md were fixed after K-1: the pr_fmt prefix (C-1/C-2, commit 89bce88; P-2b, 742772f; K-1b/K-2b, 1dde78f) and placeholder substitution in signature() (C-1/C-2, commit 89bce88); entry 8 is closed.`
- Preconditions verified: `dev/decisions.md` "Open now" (lines 5 to 11) has no entry 8 bullet, and the inside-line reads `26, 28, 29, 31, 32, 36, 37, 38, 39` (no `8, `), as DH-2 recorded.
- Entry 38 note: SKIPPED. DH-2.md line 26 gives it only as a loose suggestion (`Optional: entry 38 Status could note (f) closed in N5 and (h) closed in N4 (entry 39)`), not as exact wording, and it is internally inconsistent with DH-2's own check line ((h) closed by entry 39). Entry 38 also has no single `Status:` line: its items sit in the `Options and status:` bullet list, so no drop-in replacement text exists. Left for whoever closes entry 38's lettered bullets.

## Checks
- Hunk check (`git diff -U1 dev/decisions.md`): my delta is the third hunk only, `@@ -60,3 +55,3 @@`, the entry 8 Status line. The other two hunks are not mine: `@@ -7,10 +7,5 @@` (Open now block, DH-1 plus the R lane) and `@@ -96,16 +91,16 @@` (entry 24 body, R lane). No hunk touches entry 38.
- `git status --short`: only the known lanes' paths (CK1/CK2, RM, FX expect.json files, DH-1/L-1, R lane entry 24) plus my untracked dev/logs/DH-1b.md.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` created (find for directories newer than one hour: none).
STATUS: DONE
cost: in=22000 out=1800 (estimate)

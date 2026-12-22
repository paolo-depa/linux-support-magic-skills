# RB-7: entry 26 closure applied (RB-6 triage)

Applies the RB-6 triage (`dev/logs/RB-6.md`) to entry 26 of `dev/decisions.md` ("E12 completion and open items", Status "recorded 2026-12-03; the open items are left open"). The convention is a dated note appended, original text kept. The three human questions of RB-6 stay in the run report and are not written into `dev/decisions.md`. Read-only otherwise: no network, no git write command, no other file touched. The concurrent DH lane's change in entry 44 (b) was already in the working tree before this lane started and is left byte-identical.

## Changes

All in `dev/decisions.md`, the entry 26 block only.

### 1. Re-check paragraph (new bullet, after the (a) to (e) list, before the Recommendation line)

Before:

```
      - (e) the survey decisions D2 to D8 are still open: topic mapping, the thin rp_filter card, the six storage cards, the wdctl card, the index counts.
    - Recommendation: none in the inputs.
```

After:

```
      - (e) the survey decisions D2 to D8 are still open: topic mapping, the thin rp_filter card, the six storage cards, the wdctl card, the index counts.
    - Re-checked 2026-12-22 (RB-6): (a) closed - all eight cards exist (22a4a73, 18810d6; the T133 count here is stale, INDEX says 7); (b) closed - both skills built (368bbec, 48e639c; E13 closed 2026-12-04); (c) stale - the approved groups (G5 1-4, G6 1-6 per E12-S0 line 78) fetched 2026-12-03 (dev/cache/e12-sources/FETCHED.txt); the corosync excerpt never arrived, G1-G4 and G5 item 5 unapproved; (e) stale - D2/D3/D4/D8 and INDEX counts implemented, topic-recheck.md deleted (ce700a8); (d) stays open (the D6 list was never proposed; 73 tool-missing rows) with a human decision to make. See dev/logs/RB-6.md.
    - Recommendation: none in the inputs.
```

### 2. Status line (original text kept, note appended)

Before:

```
    - Status: recorded 2026-12-03; the open items are left open.
```

After:

```
    - Status: recorded 2026-12-03; the open items are left open. re-checked 2026-12-22 (RB-6): (a), (b), (c) and (e) closed or stale in the tree; (d) open pending the human's decision on the D6 man-check list.
```

### 3. Not changed

- The "entries holding open items inside:" line (line 11) still lists `24, 26, 28, 29, 31, 32, 36, 37, 38, 39`: entry 26 stays there because (d) is still open.
- No other entry was touched, in particular not entry 44 (b) of the concurrent DH lane (its working-tree change, hunk at old line 336, is untouched and now reads as line 337).
- The RB-6 result-line findings ("T133 0" is stale, entry 28 holds the true second-wave counts) are recorded in the re-check paragraph, not as a rewrite of the 2026-12-03 result.

## Checks

- `git diff --stat dev/decisions.md`: `1 file changed, 3 insertions(+), 2 deletions(-)`. Hunks: `@@ -119,0 +120 @@` (new re-check bullet) and `@@ -121 +122 @@` (Status line) - entry 26 only; the third hunk `@@ -336 +337 @@` is the pre-existing DH change in entry 44 (b), present before this lane started (before-edit stat was `1 insertion(+), 1 deletion(-)`, one hunk).
- `python3 -B tools/validate.py 2>&1 | tail -1`: `216 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` and no scratch file created; `python3` ran with `-B`. Only `dev/decisions.md` edited and this log written.

STATUS: DONE
cost: in=48000 out=4500 (estimate)
- Push done 2026-12-22 at the human's request: 51582f7..7c0931e  main -> main.

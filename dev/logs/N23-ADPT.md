# N23-ADPT: ADR 0015 adoption record (status accepted, 0004 amended_by, decisions entry 6)

The human adopted ADR 0015 on 2026-12-16 as recommended (optional `tool:` key, key name `tool`, declared-subject-with-no-row -> `unverified`, scalar). This lane only records that adoption in the two ADRs and the decisions ledger. No card, tool, spec, test or other-doc edit; no commit.

Files changed: dev/adr/0015-verified-per-subject-tool.md, dev/adr/0004-rag-corpus-of-cards.md, dev/decisions.md, dev/logs/N23-ADPT.md

## Edits

### dev/adr/0015-verified-per-subject-tool.md
Front matter (before -> after):
```
status: proposed
amends: 0004
```
->
```
status: accepted
approved: 2026-12-16 (human adoption; dev/decisions.md entry 6)
amends: 0004
```
Body, line 12, the now-stale proposal sentence (before -> after):
- before: "This record is the draft. It is a **proposal**: nothing in it is in force until the human adopts it and sets `status: accepted` and `approved`."
- after: "This record was drafted as a proposal; the human adopted it on 2026-12-16 (front matter `status: accepted`), so it is in force."
No other body text changed.

### dev/adr/0004-rag-corpus-of-cards.md
Front matter (before -> after):
- before: `amended_by: 0005`
- after: `amended_by: 0005, 0015`
Comma-separated, matching the `amends: 0001, 0003` style already in the same front matter. No other ADR 0004 text changed.

### dev/decisions.md (entry 6, Status line)
(before -> after):
- before: `   - Status: open.`
- after: `   - Status: answered 2026-12-16 by ADR 0015 (dev/adr/0015-verified-per-subject-tool.md, adopted): the per-tool reading via an optional `tool:` key; 0 cards change at adoption.`
The entry's Context/Options/Recommendation lines and the "Open now" pointer list (which still references entry 6) are untouched; per the file's convention the Status line of each entry is the record.

### dev/logs/N23-ADPT.md
- created (this log).

## Verification

a. YAML front matter parses cleanly for both ADRs (keys intact):
- 0015 -> {status: accepted, approved: '2026-12-16 (human adoption; dev/decisions.md entry 6)', amends: 4}
- 0004 -> {status: accepted, supersedes: 2, amends: '0001, 0003', amended_by: '0005, 0015'}
(`amends`/`supersedes` show as ints because the numeric ids carry leading zeros; this is pre-existing and unchanged by these edits.)

b. `python3 -B tools/validate.py` -> "212 cards, 20 skills: 0 errors, 2 warnings". Expected 0/2; the 2 warnings are the pre-existing heuristic CONFIRM-WITH-HUMAN warnings, unrelated to the ADR edits. Nothing broke.

c. `git status --short`:
```
M dev/adr/0004-rag-corpus-of-cards.md
 M dev/adr/0015-verified-per-subject-tool.md
 M dev/decisions.md
?? dev/logs/N23-0.md
```
Exactly the 3 expected modified files. Note: `dev/logs/N23-0.md` shows as untracked (`??`), not modified; the task expected it to be already tracked but it is in fact untracked (pre-existing, left by the N23-0 lane, not created or modified by this lane). This is the only deviation from the stated expectation; it is not one of my changes.

STATUS: DONE
cost: in=45000 out=2000 (estimate)

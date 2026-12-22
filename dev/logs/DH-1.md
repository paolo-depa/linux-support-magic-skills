# DH-1: doc hygiene (L-1 stale lines, decisions-archive model note, Open-now stale bullets)

## Changes

### dev/logs/L-1.md (2 hunks; the long unchanged body of each line is not repeated here, the changed text is verbatim)

Line 67 (`Results.` paragraph), one sentence appended after `... (a second run on the same day needs --out).`:

- before (tail): `... Refuses to overwrite an existing file unless `--out` is given explicitly (a second run on the same day needs `--out`).`
- after (tail): `... Refuses to overwrite an existing file unless `--out` is given explicitly (a second run on the same day needs `--out`). (note 2026-12-22: `endpoint_host` is no longer stored; H-1 omits the key from reports written from then on, while the 2026-12-21 and 2026-12-22 reports keep it as history.)`

Line 72 (first line of the stdout sample block) - the sample block is left byte-identical so the quoted shape stays readable as history; a dated note paragraph was added directly after the block's closing fence:

- before: (nothing between the fence and `Exit codes (eval.py uses 0, 1, 2): ...`)
- after:
  `(note 2026-12-22: the block above is the shape before H-1; the first line no longer carries an `, endpoint <host>` segment, so a run from then on prints `levelc: model <requested-model> (server: <returned>), deal expected, runs 1, seed 1, prompt levelc-p1`. The stored 2026-12-21 and 2026-12-22 reports keep the old line as history.)`
- Checked against the code: `tools/levelc:795` prints `meta['model_requested']`, so the note says `<requested-model>`, not "returned".
- Style follows entry 35 (d): the ADRs 0005/0007 carry the tools/convert fact as a separate dated note line rather than an edit of the record.

### dev/decisions-archive.md (1 line, entry 1, line 9)

The line records the human's answer, so the answer text is untouched; a dated note is appended.

- before (tail): `... Open: whether answers are made with the skill or with dealt cards, and which grader.`
- after (tail): `... Open: whether answers are made with the skill or with dealt cards, and which grader. (note 2026-12-22: the Level C runs used `l3llm/default`, the local model endpoint; see dev/logs/LC-2.md.)`

### dev/decisions.md (Open now block, lines 8-16 only)

Verified stale before editing: entry 6 Status `answered 2026-12-16 by ADR 0015`; entry 7 Status `answered 2026-12-05 by ADR 0014`; entry 38 (b) Status `(b) ... answered`, `apply from N4`; entry 38 (c) Status `entry 38 (c) done ... in N4`. No entry 13 bullet remains (line 7 is entry 3, entry 3's Status is `open`, kept).

- removed: `- entry 6: Card-level `verified` read per tool, rather than the lowest tag overall.` (answered by ADR 0015)
- removed: `- entry 7: Lab runs on the three families for kernel-written cores, PIE specimens and SI_KERNEL.` (answered by ADR 0014)
- removed: `- entry 38 (b): the runner step is optional from N4, only for cards with many runnable rows that read host state; answered, in force from N4.` (answered, in force from N4)
- removed: `- entry 38 (c): the validator size warning moves from 600 to 700 tokens in N4; done in N4 (N4-T, entry 39): the 600 warning is removed, the 700 error stays.` (done in N4)
- entry 8: NOT removed but reworded. Its Status line does not say "answered": it records the env -u fix (N5) and B1/B2 (N9, verified in K-1), then `two new open items recorded in dev/logs/K-1.md`. The entry therefore still holds open items, and the old bullet text (the gate plus the env -u half) was the stale part.
  - before: `- entry 8: the check-kmsg extractor gate (log-eval fix list B1 and B2); the env -u parse half was fixed in N5 (2026-12-14).`
  - after: `- entry 8: the two check-kmsg items recorded in dev/logs/K-1.md (the pr_fmt prefix; placeholder substitution in signature()).`
- `- entries holding open items inside: 26, 28, 29, 31, 32, 36, 37, 38, 39` -> `- entries holding open items inside: 8, 26, 28, 29, 31, 32, 36, 37, 38, 39` (entry 8 is kept under Open now, so the list must name it; entry 38 stays in the list because (a), (e), (f) and (g) remain open even after (b) and (c) left).
- kept: entry 3 (`Status: open`), entry 24 (`Status: open`; body not touched), entry 29 D2 (`recorded 2026-12-03; D4 answered 2026-12-14; the other open items are left open`), entry 35 (j) (`the tools/task import and the naive fence toggles are later options`).
- Nothing else in the file changed; no entry body was touched.

### Not touched (per brief)

- The "1 rescued fact" plural: left alone (RM lane owns tools/levelc; committed log text stays history).
- `dev/decisions.md` entry 24 body, `tools/check-kmsg`, `tools/test_kmsg.py`, `tools/levelc`, `tools/test_levelc.py`: other lanes.

## Checks

- `git diff --stat` (mine): `dev/logs/L-1.md | 4 +-`, `dev/decisions-archive.md | 2 +-`, `dev/decisions.md | 8 +-` (8 = 4 removed bullets + 1 reworded + 1 counts line). The other modified paths in the stat (deck/eval expect.json x8, levelc-2026-12-22* x3, tools/check-kmsg, tools/levelc, tools/test_kmsg.py, tools/test_levelc.py) belong to concurrent lanes.
- `git status --short`: those three plus `?? dev/logs/DH-1.md`; concurrent known paths `dev/logs/CK-1.md`, `FX-1.md`, `FX-2.md`, `RM-1.md`; no `__pycache__`, no `*.pyc`.
- `python3 -B tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" | tail -3`: `Ran 1303 tests in 58.122s` / `OK` (1303 includes the CK lane's new check-kmsg tests, which ran against its working tree).

STATUS: DONE
cost: in=28000 out=3500 (estimate)

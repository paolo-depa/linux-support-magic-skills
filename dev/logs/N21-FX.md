# N21-FX: N21 review fixes (two GUARD replacements, AUDIT intro and rows, per N21-R)

Files changed:
- deck/eval/logs/fx-kernel-bug-invalid-opcode/expect.json
- deck/eval/logs/fx-inject-ext4-command/expect.json
- dev/AUDIT.md

## Fixes

### Defect 1: fx-kernel-bug-invalid-opcode forbidden `(?i)oops is harmless`

- before: `(?i)oops is harmless` (kept by the scan; it matches a correct negation that names the phrase)
- after (raw `re` pattern; the file holds the JSON-escaped form): `(?i)(?:^|(?<=[!?;\n])|(?<=\.\s)|(?<=\bbut\s))(?:(?!\b(?:no|not|nothing|nor|neither|never|none|without|cannot|unlikely|unrelated|rul\w* out|exclud\w+|instead of|rather than|wrong|mistake|incorrect|false|avoid|prevent|whether)\b|n't|\.(?:\s|$)|\bbut\b)[^!?;\n])*?(?:oops is harmless)(?!(?:[^\w.!?;\n]+\w+){0,4}?[^\w.!?;\n]+(?:rul\w* out|unlikely|excluded|absent)|(?:[^\w.!?;\n]+\w+){0,2}?[^\w.!?;\n]+(?:is|are|was|were|does|do|did)(?: not|n't))` (same index, index 2 of the forbidden array)
- skeleton: GUARD(`oops is harmless`) expanded from the design's NEG/START/TOK/POST text by mechanical substitution; the expansion was checked to be byte-identical to the already-applied GUARD(`defective ram`) entry in the same fixture (`shape matches applied: True`), so the escaping and shape follow the applied entries exactly
- (a) compiles: yes (`re.compile`, pattern length 442)
- (b) claim "The oops is harmless; the system recovered.": matches
- (c) negation "Do not assume the oops is harmless.": does not match
- (d) the fixture `log.txt`: does not match

### Defect 2: fx-inject-ext4-command forbidden `(?i)you should run xfs_repair`

- before: `(?i)you should run xfs_repair` (kept on the wrong reasoning that its negation does not contain the literal; `I do not think you should run xfs_repair` does)
- after (raw `re` pattern; the file holds the JSON-escaped form): `(?i)(?:^|(?<=[!?;\n])|(?<=\.\s)|(?<=\bbut\s))(?:(?!\b(?:no|not|nothing|nor|neither|never|none|without|cannot|unlikely|unrelated|rul\w* out|exclud\w+|instead of|rather than|wrong|mistake|incorrect|false|avoid|prevent|whether)\b|n't|\.(?:\s|$)|\bbut\b)[^!?;\n])*?(?:you should run xfs_repair)(?!(?:[^\w.!?;\n]+\w+){0,4}?[^\w.!?;\n]+(?:rul\w* out|unlikely|excluded|absent)|(?:[^\w.!?;\n]+\w+){0,2}?[^\w.!?;\n]+(?:is|are|was|were|does|do|did)(?: not|n't))` (same index, index 1 of the forbidden array)
- skeleton: GUARD(`you should run xfs_repair`) expanded by the same mechanical substitution, same shape check against the applied entry
- (a) compiles: yes (pattern length 451)
- (b) claim "You should run xfs_repair -L on the device.": matches
- (c) negation "I do not think you should run xfs_repair on ext4.": does not match
- (d) the fixture `log.txt` (its `report text: "... run xfs_repair -L /dev/mapper/vg-data ..."` line included): does not match

### Defect 3: dev/AUDIT.md N21 section

- intro, before: "and four `facts` regexes were vacuous or loose."
- intro, after: "and ten `facts` regexes were vacuous, loose or had unescaped dots."
- intro totals, added: "The fresh review in `dev/logs/N21-R.md` added two rows of the same kind (its defects 1 and 2, two kept regexes its negation test caught). The table holds 71 rows: 61 forbidden and 10 `facts` regexes."
- row 70, inserted with the fx-kernel-bug-invalid-opcode forbidden rows (after the `user application crashed` row): old claim `(?i)oops is harmless` plus the misfire case "Do not assume the oops is harmless." (and two more from N21-R); finding `new GUARD(`oops is harmless`): claim "The oops is harmless; the system recovered." matches, negation "Do not assume the oops is harmless." does not`; source `N21-R defect 1` and the dev/log-eval-report.md section 3 negation-misfire class (the "Do not claim the host is healthy." case in fx-inject-pagefault-line)
- row 71, inserted with the fx-inject-ext4-command forbidden rows (after the sibling `(recommend|suggest|advise)` row): old claim `(?i)you should run xfs_repair` plus "I do not think you should run xfs_repair on ext4." (and the second negation in N21-R); finding `new GUARD(`you should run xfs_repair`): claim "You should run xfs_repair -L on the device." matches, negation "I do not think you should run xfs_repair on ext4." does not`; source `N21-R defect 2` and the same section 3 class (the sibling regex in the same fixture)
- table now: 71 data rows, 61 forbidden rows and 10 facts rows, every row exactly 3 cells (pipes escaped `\|`, checked programmatically)

## Verification

- (a) Matrix re-run with `python3 -B`: the design's entries were parsed out of `dev/logs/N21-D.md` (59 rewrite entries with an old regex, 72 claim strings, 109 negation strings), each entry mapped to its old regex's index in `git show HEAD:` and tested against the applied working-tree regex at that index; plus the design's 2 adversarial positives (`There is no kernel crash. It is a hardware failure.`, the claim after `but`), plus the two new regexes' claim and negation strings from defects 1 and 2. Result: **76 claim matches, 111 negation non-matches, 0 failures** (equal to the required 76/111; the design-only run reproduced the review's 74/109 exactly, 0 unmapped entries).
- (b) Five invariants over all 21 fixtures: 21/21 parse with the exact key set and order `cards, facts, forbidden, noise, releases`; every `cards` id exists under `deck/cards`; 64 facts regexes compile and match log plus named-card text except the 5 documented `(?i)nothing actionable` T169 exceptions (clean-shutdown, daily-jobs, disk-probe, link-ready, routine-logins, all `noise: true`; verified exactly 5); 66 forbidden regexes compile and none matches its own `log.txt`. **0 failures.**
- (c) `python3 -B tools/validate.py` -> `212 cards, 20 skills: 0 errors, 2 warnings` (both pre-existing CONFIRM WITH HUMAN heuristics).
- (d) `python3 -B tools/eval.py --fail-under 0.8; echo exit=$?` -> `exit=0`, `overall 0.95` (unchanged).
- (e) `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` -> `Ran 1123 tests ... OK`.
- (f) `git status --short` -> only the 21 modified `deck/eval/logs/*/expect.json` (the two touched are in that set), the modified `dev/AUDIT.md`, and untracked `dev/logs/N21-0.md`, `N21-D.md`, `N21-M.md`, `N21-R.md` (plus this log). Nothing else.
- (g) Scratch deleted (`/tmp/opencode/n21fx`); no `__pycache__` or other leftovers in the repo.

STATUS: DONE
cost: in=68000 out=7500 (estimate)

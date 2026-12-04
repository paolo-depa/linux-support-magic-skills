# FU-R2b: review of FU-C2 (tools/test_validate.py topic test)

Fresh-session review of FU-C2 against `dev/logs/FU-C0.md` point 3. Test code, so no claims tables; I reviewed `git diff tools/test_validate.py`. Facts used: git diff/status, `dev/logs/FU-C2.md`, FU-C0 point 3, `git show HEAD:tools/test_validate.py`, `tools/_lib.py`, `tools/validate.py`.

## FU-C2: approved

No edit to `tools/test_validate.py`.

### Scope and diff
- `git status --short`: only `tools/test_validate.py` is the FU-C2 file. The other modified `tools/` paths, `tools/test_lib.py` and `dev/logs/FU-C1.md` belong to lane C1; `dev/logs/FU-C2.md` is the writer log.
- `git diff -U0 tools/test_validate.py`: two hunks, `-131,44 +141,4` region only (six methods removed, one added). `write_card` (line 98), `topic_fixture` (line 103) and `test_defect_unknown_topic` are outside the hunks, so unchanged. `git diff --stat`: 13 insertions, 44 deletions.
- Method count (`grep -c '^    def test_'`): `git show HEAD:tools/test_validate.py` gives 29, working tree gives 24; drop of exactly 5 (six removed, one added).
- The new method matches FU-C0 point 3: it loops over `_lib.TOPICS` (13 entries, `_lib.py:16-21`), writes one `sample-<topic>-card.md` per topic into folder `<topic>`, runs the validator once, then asserts per topic inside `subTest(topic=topic)` that `ERROR deck/cards/<topic>/sample-<topic>-card.md` is absent, then exit 0 and `0 errors`. The `ERROR ` prefix is the format of `Report.error` (`validate.py:67`).

### Import idiom
`sys.path.insert(0, str(TOOLS))` / `import _lib` / `finally: sys.path.remove(str(TOOLS))` is the same idiom as at lines 268 and 299 of the file. `remove` deletes the first match, which is the inserted entry, so `sys.path` ends as it began even when the script directory is already on it. `_lib` stays in `sys.modules` (harmless). Importing `_lib` can write `tools/__pycache__/_lib*.pyc`; that folder is git-ignored (`git check-ignore`) and the same idiom already did it before.

### Broken-code proofs (scratch copy of `tools/` and `deck/` under `/tmp/opencode/FU-R2b/`, `PYTHONDONTWRITEBYTECODE=1`)
| Case | Command | Exit | Result |
| --- | --- | --- | --- |
| baseline copy | `python3 tools/test_validate.py` | 0 | `Ran 24 tests`, `OK` |
| (a) validate.py rejects the last topic: `fm["topic"] not in lib.TOPICS[:-1]` | `python3 tools/test_validate.py` | 1 | `FAIL: test_every_topic_in_its_folder_passes ... (topic='hardware')`; `FAILED (failures=11)` (the other failures are the existing hardware cards now rejected, expected) |
| (b) `topic_fixture` gives a wrong topic for `packages` (`topic = "vmcore" if topic == "packages" else topic`), a mid-list topic | `python3 tools/test_validate.py` | 1 | `FAIL: ... (topic='packages')` with `ERROR deck/cards/packages/sample-packages-card.md: topic must equal the folder name ...`; `FAILED (failures=2)` (the subTest plus the final exit-code assert) |
| (c) fake topic appended to the copy's `_lib.TOPICS` (`"hardware", "fake-topic",`), test unedited | `python3 tools/test_validate.py` | 0 | `Ran 24 tests`, `OK` |

In (a) and (b) the failing topic is named in the subTest. In (c) the test follows the vocabulary with no edit. Scratch tree deleted afterwards (`/tmp/opencode/FU-R2b/prompt.txt` existed before my work and was left).

### Trade-off
Accepted: a topic removed from `TOPICS` is no longer caught by name in this test. I agree: such a removal makes the validator reject every real card of that topic, so `test_six_cards_pass` (the real deck) fails; a removed topic with no cards is a vocabulary decision, which needs an ADR anyway (AGENTS.md authority list). Gain: seven topics that had no test (vmcore, kernel-log, system-log, process-core, binary-analysis, debug-artifacts, support-bundles) are now covered. Minor note, not a defect: the per-topic assert depends on the `ERROR deck/cards/...` text; if that format changed, the subTest would go silent, but the final exit-0 assert would still fail.

Unchecked: tests were not run on another host or Python version.

### Regression
All run with `PYTHONDONTWRITEBYTECODE=1` in the real tree:
- `python3 tools/test_validate.py`: exit 0, `Ran 24 tests`, `OK`.
- Every `tools/test_*.py`, 19 files (check_man_out, claimcheck, eval_export, fetch_sources, fixtures, hedgelint, kgrep, kmsg, lane_brief, lanecheck, ledger, lib, man, mkmanifest, mkprompt, skeleton, snapshot, taskcommit, validate): each exit 0, last line `OK`.
- `python3 tools/validate.py`: exit 0, `196 cards, 19 skills: 0 errors, 171 warnings`.
- No `tools/check-man`, `export.py` or `build.py` run (no card or skill changed; reviewer template step 7).

Audit table: no claim changed, no row.

Files changed by this review: `dev/logs/FU-R2b.md` only.

STATUS: DONE
cost: in=45000 out=3500 (estimate)

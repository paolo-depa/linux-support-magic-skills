# FU-C2: one topic test over lib.TOPICS

Lane C2 of the approved design `dev/logs/FU-C0.md` (human approval 2026-12-04, question 4), its point 3 and the C2 row of point 6. Files changed: `tools/test_validate.py` and this log. `tools/_lib.py` and the other tools were read only; their modification is lane C1 (see `git status --short`: `tools/_lib.py`, `claimcheck`, `lane-brief`, `lanecheck`, `ledger`, `mkmanifest`, `snapshot`, `taskcommit`, `test_mkmanifest.py`, `test_snapshot.py`, `test_taskcommit.py`, plus new `tools/test_lib.py` and `dev/logs/FU-C1.md` are not mine).

## Edit made

`tools/test_validate.py`: deleted the six methods `test_topic_performance_in_its_folder_passes`, `test_topic_live_system_in_its_folder_passes`, `test_topic_packages_in_its_folder_passes`, `test_topic_time_dns_tls_in_its_folder_passes`, `test_topic_ha_cluster_in_its_folder_passes`, `test_topic_hardware_in_its_folder_passes` (former lines 131-177) and put in their place `test_every_topic_in_its_folder_passes`, copied from FU-C0 point 3 as written: it imports `_lib` through the `TOOLS` path idiom already used at `test_validate.py:299-303`, writes one `sample-<topic>-card.md` per entry of `_lib.TOPICS` with the existing `topic_fixture`, runs the validator once, then asserts per topic inside a `subTest(topic=topic)` that no `ERROR deck/cards/<topic>/sample-<topic>-card.md` appears, and finally asserts exit 0 and `0 errors`.

`write_card` (line 98), `topic_fixture` (line 103) and `test_defect_unknown_topic` are unchanged. The page and the code agreed on every item; nothing was skipped for a disagreement.

Checks:
- `grep -c '^    def test_' tools/test_validate.py`: 29 before, 24 after (six removed, one added, drop of 5).
- `grep -rn 'test_topic_' tools/`: no hits, no stale use of the old names.
- `git diff --stat tools/test_validate.py`: 1 file changed, 13 insertions, 44 deletions.

## Acceptance proof (a): real tree

`PYTHONDONTWRITEBYTECODE=1 python3 tools/test_validate.py` -> `Ran 24 tests`, `OK`, exit 0. Before the edit the same command gave `Ran 29 tests`, `OK`. Difference 5, as FU-C0 point 3 requires.

## Acceptance proof (b): validate.py rejects the last topic

Scratch copy of `tools/` and `deck/` under `/tmp/opencode/FU-C2/` (tar copy, `__pycache__` excluded). In the copy, line 300 of `tools/validate.py` was changed from `fm["topic"] not in lib.TOPICS` to `fm["topic"] not in lib.TOPICS[:-1]`, then the copy's test was run:

```
$ PYTHONDONTWRITEBYTECODE=1 python3 tools/test_validate.py   # in /tmp/opencode/FU-C2
exit=1
FAIL: test_every_topic_in_its_folder_passes (__main__.ValidatorTest.test_every_topic_in_its_folder_passes) (topic='hardware')
...
  self.assertNotIn(f"ERROR deck/cards/{topic}/sample-{topic}-card.md", result.stdout)
AssertionError: 'ERROR deck/cards/hardware/sample-hardware-card.md' unexpectedly found in "ERROR deck/cards/hardware/dcgm-health-checks-dcgmi-health-and-diag-levels.md: ...
FAILED (failures=11)
```

The new test fails and the last topic (`hardware`) is named in the `subTest` name, as point 3 predicts. The run reports 11 failures in total because the other tests also assert exit 0 and the reversed slice makes every existing `hardware` card an error; that is the expected side effect of the injected defect, not a separate finding.

## Acceptance proof (c): a fake topic passes with no test edit

In the same copy, `tools/validate.py` was restored to the original line and a fake topic was appended to the copy's `_lib.TOPICS` (`"hardware", "fake-topic",`). The copy's test was not edited and was run:

```
$ PYTHONDONTWRITEBYTECODE=1 python3 tools/test_validate.py   # in /tmp/opencode/FU-C2
exit=0
Ran 24 tests in 2.667s
OK
```

The test followed the extended `TOPICS` and wrote and accepted `fake-topic/sample-fake-topic-card.md` with no test change. The scratch tree `/tmp/opencode/FU-C2/` was deleted afterwards.

## Regression and validator

- Every `tools/test_*.py` (19 files, including the new `tools/test_lib.py` of lane C1) run with `PYTHONDONTWRITEBYTECODE=1`: all exit 0 and end `OK`.
- `PYTHONDONTWRITEBYTECODE=1 python3 tools/validate.py`: `196 cards, 19 skills: 0 errors, 171 warnings`.
- `git status --short` shows only `tools/test_validate.py` from this lane plus this log and the lane C1 paths listed above. No commit made, as the orchestrator handles the commit.

Result: six topic tests replaced by one loop over `lib.TOPICS`; all 19 test files pass, validator 0 errors, proofs a, b and c recorded.

STATUS: DONE
cost: in=62000 out=2600 (estimate)

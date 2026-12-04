# L0-O hedgelint calibration re-run on the E13 cards

## Method

The earlier figures came from `tools/hedgelint --calibrate dev/AUDIT.md <card ids>` (dev/logs/WF4-RV.md line 141), reading F, the "in an audit row" count and N/K from its report. The tool marks a flagged sentence "in an audit row" when an Old or New claim cell of a card row shares a five-word run (its `_grams` default is `size=5`; dev/logs/WF4-6.md: "five-word overlap"); the task spec says "six consecutive words", one more than the tool and the recorded earlier method, so the figures below are the five-word figures that compare with the earlier run.

## Step 2: plain report on the 18 cards

| What | Value |
| - | - |
| Sentences read | 217 |
| Flagged sentences | 55 (16 hedged, 39 unhedged) |

## Step 3: audit coverage for the 18 card ids

Blocks read: `T075`, `T075b`, `T075c` (the three E13 card waves).

| What | Value |
| - | - |
| Flagged sentences (F) | 55 |
| Flagged sentences covered by an audit row | 16 |
| Flagged sentences in no audit row (U) | 39 (70.9% of F) |
| Audit rows whose old claim contains a flagged word (K) | 8 |
| Total audit rows (N) | 75 |

## Comparison

Earlier E12 run: 68 of 89 flagged sentences in no audit row (76.4%), K=16 of N=76 (21.1%). This E13 run: 39 of 55 in no audit row (70.9%), K=8 of N=75 (10.7%), so the flagged-but-unaudited share went down.

## Commands used

```
tools/hedgelint --help
tools/hedgelint deck/cards/hardware/*.md deck/cards/kernel-log/nvidia-xid-lines-paraphrased-per-code.md --out /tmp/opencode/L0-O/plain.txt
tools/hedgelint --calibrate dev/AUDIT.md --blocks T075,T075b,T075c deck/cards/hardware/*.md deck/cards/kernel-log/nvidia-xid-lines-paraphrased-per-code.md --out /tmp/opencode/L0-O/calib.txt
grep -n "68 of 89\|16 of 76" dev/logs/WF4-RV.md dev/decisions.md
```

The percentages are arithmetic on the counted values: 39/55 = 70.9, 8/75 = 10.7, 68/89 = 76.4, 16/76 = 21.1.

`git status --short` also lists paths changed by other lanes, not by this task: `dev/backlog/EXECUTION.md`, `dev/backlog/templates/writer.md`, `dev/decisions.md`, `dev/orchestrator-checklist.md`, `tools/test_lib.py`, `dev/decisions-archive.md`, `dev/digest.md`, the other `dev/logs/L0-*.md`, `tools/room`, `tools/state`, `tools/test_room.py` and `tools/test_state.py`. The only file this task wrote is `dev/logs/L0-O.md`.

STATUS: DONE
cost: in=24000 out=2600 (estimate)

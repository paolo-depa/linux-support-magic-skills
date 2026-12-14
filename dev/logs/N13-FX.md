# N13-FX: fix list of the N13-R review on the N13 B6 change

Files changed: `tools/kmsg-check/sources.txt`, `tools/test_kmsg.py`,
`dev/logs/N13-FX.md`; regenerated `dev/logs/kmsg-check-n13-2026-12-14.json` and
`dev/logs/kmsg-check-n13-2026-12-14.md`. No card was changed and no network was
used. The fixes follow `dev/logs/N13-R.md` items 1-3 exactly.

## 1. Re-verification of `PCI_STATUS read failed`

The reviewer's fix item 1 requires an own grep before adding the row. Ran, at all
seven tags, `grep -cF 'PCI_STATUS read failed'` on
`dev/cache/kmsg-check/<tag>/drivers/nvme/host/pci.c`:

| Tag | Count |
| - | - |
| v4.18 | 1 |
| v5.14 | 1 |
| v5.15 | 1 |
| v6.1 | 1 |
| v6.4 | 1 |
| v6.8 | 1 |
| v6.12 | 1 |

Present at every tag, so the row was added (no BLOCKED). This confirms the
reviewer: the string lives in the NVMe host file, not in `drivers/pci/pci.c`
(which is not cached at any tag).

## 2. Row added

Added to the N13 section of `tools/kmsg-check/sources.txt` (line 280), in the
confirmed-in-cache style:

`PCI_STATUS read failed | drivers/nvme/host/pci.c | PCI STATUS read failure on the NVMe controller; confirmed in cache at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12`

## 3. Header correction

The N13 header comment named the wrong file. Replaced the clause
`"PCI_STATUS read failed" (drivers/pci/pci.c), "TCP: out of memory" and the martian line are not added`
with a statement that `PCI_STATUS read failed` is the NVMe controller-down line
and maps to `drivers/nvme/host/pci.c` (not `drivers/pci/pci.c`), keeping only
`TCP: out of memory` and the martian line as deferred. No mapping row was touched
by the header edit.

## 4. Test changes in `tools/test_kmsg.py`

- `N13_ROWS`: added `("PCI_STATUS read failed", "drivers/nvme/host/pci.c")`, so
  both `test_n13_rows_parse_with_a_cache_note` and
  `test_n13_rows_are_found_in_a_matching_source` cover it.
- `test_deferred_strings_have_no_row_and_are_not_checkable`: dropped
  `PCI_STATUS read failed` from the loop (no longer deferred); `TCP: out of
  memory` stays.
- Real-cache cases: added the row to the `cases` dict of
  `test_n13_rows_point_at_the_named_cached_file` and to the message tuple of
  `test_n13_real_lines_are_found_at_every_tag`, so it is grep-guarded like the
  other 11 rows.
- Folded into existing methods: no new test method, count stays 46.

## 5. Report delta

Saved the pre-fix report to `/tmp/opencode/n13fx/before.json`, then re-ran
`python3 -B tools/check-kmsg --offline --fixtures --out dev/logs/kmsg-check-n13-2026-12-14`.

- Messages before: 142 records, 994 checks - not-checkable 285, found 382,
  found-words 164, changed 62, absent 82, unchecked 19.
- Messages after: 143 records, 1001 checks - not-checkable 285, found 389,
  found-words 164, changed 62, absent 82, unchecked 19.
- Class delta: `found` +7, all other classes flat (+1 record, +7 checks).
- The one added record is the card span `PCI_STATUS read failed` (card
  `nvme-timeout-and-reset-lines`), now a candidate through the new row and
  `found` at all 7 tags.
- 0 existing message records changed source or check result/detail (compared by
  the key `id`/`where`/`text`). The only change is that span, which was not a
  record before (unmapped, so not-checkable in effect) and is now a checked
  record; message not-checkable is flat at 285 because unmapped spans are not
  records at all.
- Fixtures: 80 lines, 362 checks, identical before and after (0 added, 0
  removed, 0 changed).

No other difference. Nothing to STOP for.

## 6. Checks

- `python3 -B -m unittest tools.test_kmsg` -> Ran 46 tests, OK (46, folded into
  the existing methods; no new method).
- `python3 -B tools/validate.py` -> 212 cards, 20 skills: 0 errors, 2 warnings
  (both pre-existing, the same two as in N13-K).
- `git status --short`: only the files listed above are mine; `dev/logs/N13-0.md`,
  `dev/logs/N13-K.md` and `dev/logs/N13-R.md` are other lanes' untracked files
  and were left alone.

Result: `PCI_STATUS read failed` re-grepped at all 7 tags, row added, header
file corrected, tests updated (46 green), report shows a single new found
record and nothing else changed.

STATUS: DONE
cost: in=52000 out=4000 (estimate)

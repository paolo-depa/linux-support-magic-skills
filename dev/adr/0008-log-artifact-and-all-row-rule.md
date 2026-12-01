---
status: accepted
approved: 2026-12-01 (post-pilot decision list, items 6a and 7a)
amends: 0004
---
# Artifact value `log`, and a narrower validator warning for `all` rows

The card schema is fixed by ADR 0004 and `dev/card-spec.md`; changing the allowed values of a key needs a human decision recorded here. Two small schema and validator changes came out of the pilot and the log-card lane (`dev/pilot-report.md` section 3 item 6, `dev/logs/T169.md`, open flag 2 of `dev/logs/T060.md`). The human approved both on 2026-12-01.

## Decisions

1. **New `artifacts` value `log`.** It means journals, rsyslog output and other plain-text log files that the card reads. It is distinct from `kernel-log`, which stays for the kernel ring buffer text: dmesg output and oops text. All existing values stay valid. Files to change: `tools/_lib.py` (add `"log"` to `ARTIFACTS`), `dev/card-spec.md` (the `artifacts` row of the front-matter table), and `tools/test_validate.py` (a card with `artifacts: [log]` validates; an unknown value still fails). Re-labelling the cards that used a stand-in (`sosreport`, `supportconfig` or `kernel-log`) is a separate task, not part of this one.
2. **Narrower warning on mixed `all` rows.** The validator warning "`all` row mixed with family rows" no longer fires whenever both kinds of row share a Commands table. It fires only when a family row repeats the command of an `all` row. Comparison: take the command cell of each row, trim spaces and backticks at both ends, and compare the two strings exactly. A table may keep an `all` row for a command that is identical everywhere next to family rows for commands that differ. The spec rule is unchanged: cover `rhel`, `sles` and `debian`, or give one `all` row, or write `n/a: <reason>`. Files to change: `tools/validate.py` (the check near the existing warning), `tools/test_validate.py` (a mixed table with different commands gives no warning; a family row that repeats an `all` command gives the warning), and the validator-warning line of `dev/card-spec.md`, which now reads "a family row repeats the command of an `all` row".

## Considered options

- **Keep the nearest fit** (`sosreport`, `supportconfig`, `kernel-log` for log cards). Rejected: the label names the wrong data, and a retrieval filter on `artifacts` then returns bundle cards for a journal question, or the reverse.
- **Use `kernel-log` for every log.** Rejected: sshd, systemd and audit lines are not kernel ring buffer text; this repeats the mistake ADR 0007 avoided at topic level.
- **Split `log` into `journal` and `text-log`.** Rejected for now: no card needs the difference, and a finer value can be added later by the same route.
- **Keep the old warning.** Rejected: on three pilot cards (`symbols-must-match-the-dump`, `kdump-capture-chain`, `kdump-failure-modes`) the `all` row was a command that is identical everywhere and the family rows were different config paths, so the warning was a false alarm. Warnings that cry wolf get ignored.

## Consequences

- Retrieval metadata gains one value. `deck/index.jsonl` and `dist/` change only when cards are re-labelled; `tools/export.py` regenerates them and nobody edits them by hand.
- About 25 cards are likely to be re-labelled, mostly in `deck/cards/system-log/`. That is its own task, with the usual review gate.
- Both changes need tests (`tools/test_validate.py`), and `tools/validate.py` must still report 0 errors on the deck. The three false warnings should disappear; any remaining mixed-row warning marks a real duplicate to fix.
- No card ID, topic, tag or section changes, so nothing is deprecated.

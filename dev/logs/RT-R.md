# RT-R review of the RT-1 man re-tags (4 cards, 2026-12-02)

One reviewer checked the four re-tagged cards and the two decision items with local evidence only.

## Lane RT-R

## oops-address-to-source-line: approved
Checked: `git diff` against HEAD touches only the `updated` line (2026-12-01 to 2026-12-02) and the Verified cell of the `gdb -batch -ex "list *(...)" <VMLINUX>` row (man to unverified). That row carries `-ex` text, so unverified is right (brief section 4). The other two rows (faddr2line path row) are already unverified; no `man` row is left. Card-level `verified: unverified` equals the lowest tag. Size 2406 chars / 3.5 = about 687 tokens, inside 120 to 700. `tools/validate.py`: the `row tagged man names a path or a session` warning is gone (present on HEAD).
Unchecked: tool flags and facts in the card body (not part of this tag-only edit).

## kdump-capture-chain: approved
Checked: diff touches only `updated` and the Verified cell of `grep -v "^#" /etc/kdump.conf` (rhel), a path row, so unverified is right. No `man` row remains; card-level `verified: unverified` matches. 2407 chars / 3.5 = about 688 tokens (inside 700). Warning gone in validate.py.
Unchecked: body facts.

## kdump-failure-modes: approved
Checked: diff touches only `updated` and the Verified cell of `df -h /var/crash`, a row with a path argument (path row under brief section 4), so unverified is right. No `man` row remains; card-level `verified: unverified` matches. 2405 chars / 3.5 = about 687 tokens. Warning gone.
Unchecked: body facts. Note: one could call `df -h /var/crash` a plain tool-and-flags row with a path operand; I followed the brief ("every path row") and the lint, which flag it.

## makedumpfile-dump-levels: approved
Checked: diff touches only `updated` and the Verified cell of `grep -i makedumpfile /etc/default/kdump-tools` (debian), a path row, so unverified is right. No `man` row remains; card-level `verified: unverified` matches. 2251 chars / 3.5 = about 643 tokens. Warning gone.
Unchecked: body facts.

## decisions: fixed
Checked: only items 15 and 16 are added (diff has 0 removed lines; 12 added lines before my edit); bullet style (number, title, then Context, Options, Recommendation, Status at three-space indent) matches items 1 to 14. Item 15 is accurate: AGENTS.md says `man` means tool and flags checked against the man page or `--help`; brief section 4 says every path row, subcommand row, `-ex` text and session row is `unverified`; the lint flagged 4 cards on HEAD (confirmed by running validate.py on the stashed tree, working tree restored after). Item 16: the lint rule in `tools/validate.py` `check_placeholders` matches (definition on a Summary or Details line, or on a non-table line of Commands, with a bullet or a definition marker).
Defect fixed: item 16 said "about 20 cards define the placeholder after the table". The validator flags 15 cards (26 placeholders); only 7 of those first use the placeholder inside the table, the other 8 define it in a form the lint does not accept (for example in Details without a definition marker). I changed the Context to "the lint flags 15 cards (26 placeholders) today: 7 cards first use the placeholder in the table; the others define it in a form the lint does not accept." and the Status to "the 15 flagged cards are fixed". Nothing else in the file changed.
Unchecked: that the human actually answered 16 as written (Status says answered; I cannot see that); PI-3 log counts (31 flagged cards before tuning) not re-derived.

## Validator and build check
`python3 tools/validate.py`: 105 cards, 2 skills: 3 errors, 128 warnings (HEAD: 0 errors, 132 warnings; the 4 `names a path or a session` warnings are gone). The 3 errors are exactly `skills/kernel-crash-analysis/references/{kdump-capture-chain,kdump-failure-modes,makedumpfile-dump-levels}.md: differs from its source card; run tools/build.py`. `python3 tools/build.py --check` fails only for those 3 files (`references/<id>.md is out of date`, kernel-crash-analysis); its other output is a WARN. I did not run build.py or export.py.
The remaining `~688 tokens is over the 600 budget` warnings are pre-existing (the hard limit is 700).

STATUS: DONE
cost: in=60000 out=6000 (estimate)

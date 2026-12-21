# CM-3: card gate verdicts for CM-2 (2 tag upgrades)

## Verdict
`debuginfo-package-per-family: approved`
`kernel-debuginfo-package-contents-vmlinux-and-module-files: approved`

## Checks
- debuginfo-package-per-family
  - Diff scope: one hunk, row 3 (`zypper search -s kernel-default-debuginfo`, sles) `unverified` -> `man`. Nothing else changed. Card-level `verified:` stays `unverified` (other rows are still `unverified`), which matches the rule.
  - Help spot-check: `dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/zypper.search.help` exists (the `zypper search --help` output, collected per CM-1 only on exit 0) and documents `-s, --details`. The command uses `search` and `-s` only, so the source confirms it. This is the right source for the row: the sles proxy image, with the subcommand's own help.
  - cmp: `skills/debug-artifact-building/references/` and `skills/kernel-crash-analysis/references/` copies are byte-identical to the card.
  - room: 696 tokens (120-700, close to the limit, no change in size from the tag swap).
- kernel-debuginfo-package-contents-vmlinux-and-module-files
  - Diff scope: two hunks. Row 2 (`dnf repoquery -l kernel-debuginfo-<KVER>`, rhel) `unverified` -> `man`, and card-level `verified: unverified` -> `verified: man`. Nothing else changed. The other row (`crash <VMLINUX> <VMCORE>`, all) was already `man`, so the lowest tag over the rows is `man`.
  - Help spot-check: `dev/cache/man-check/almalinux_10/dnf.repoquery.help` documents `-l, --list` ("show list of files in the package"). The `rhel` family maps to `almalinux:10` in `tools/check-man`, so this is the image the row is checked against. The package-name argument is a positional value and not a flag. There is no `almalinux_9/dnf.repoquery.help`, which is not needed for a plain `rhel` row.
  - cmp: `skills/debug-artifact-building/references/` copy is byte-identical to the card.
  - room: 660 tokens (in range).
- `deck/index.jsonl`: 2 records changed (2 lines removed, 2 added), the two cards' tag text only; generated, not hand-edited.
- validate: `python3 -B tools/validate.py 2>&1 | tail -1` -> `213 cards, 24 skills: 0 errors, 0 warnings`.
- `verified:` rule: confirmed in `dev/card-spec.md` (field table: "lowest command tag over the card's subject rows ... `none` when no command rows") and the validation errors list. `tools/check-man` applies it at `--apply` through `lib.subject_verified(rows, card.fm.get("tool"))` and rewrites `verified:`. The rule is documented in `dev/man-check.md` as the ADR 0015 rule.
- No `__pycache__` created. Nothing touched except this file. The MR lane files were not touched.

STATUS: DONE
cost: in=~60k out=~3k (estimate)
- Push done 2026-12-21 at the human's request: 7130e5d..c616a6c  main -> main.

# CM-1: check-man packages.txt (ipmitool, nvme) + subcommand help collection

## Changes
- `tools/man-check/packages.txt` (family, package, source): no `ipmitool` or `nvme` rows were added. Family gaps, all three families for both tools:
  - ipmitool, rhel: gap. No repo document names the package; the cards say "distro packages not checked" and `dev/e13b-fact-survey.md` (BM-8, item 2) and `dev/e13e-fact-survey.md` mark the family packages not checked.
  - ipmitool, sles: gap, same sources.
  - ipmitool, debian: gap, same sources.
  - nvme, rhel: gap. `nvme-cli` is named only as a host version (`nvme-cli-3.2`, openSUSE Tumbleweed) in `dev/e13b-fact-survey.md`; no family package name.
  - nvme, sles: gap, same.
  - nvme, debian: gap, same.
  The only change in packages.txt is a comment block that records these gaps. Rows will keep reporting `tool-missing` until a family's package is settled from a recorded source. No network was used to look names up.
- Collector `tools/check-man`:
  - `collect_script(tools, packages, subs=())` adds a `sub_help <tool> <sub>` function. It runs `<tool> <sub> --help` (timeout 20, stdin from /dev/null) and writes `/out/<tool>.<sub>.help` only when the command exits 0. A non-zero exit writes nothing and leaves a line in `_install.log`, so an unusable subcommand help can never confirm a row.
  - New `subcommand_plan(image_name, pairs)`: returns the (tool, subcommand) pairs that still lack `<tool>.<sub>.help`. Tools marked `<tool>.missing` are skipped.
  - `collect_image(image, tools, offline, subs=())` collects subcommand help the same way as top-level help: same cache folder, same `--offline` (no container run), same retry and `_error.txt`. It installs the package for tools that only need subcommand help.
  - `build_report` collects, per image, every (tool, word) pair a row names.
  - The docstring documents the `<tool>.<subcommand>.help` cache file.
  - `check_unit` is unchanged. The per-word rule already in place (each named subcommand needs its own help file, else `not-checkable`) is kept.
- Files written by the real run (gitignored cache, `dev/cache/man-check/`): `registry.suse.com_bci_bci-base_15.6/zypper.install.help` and `zypper.search.help`, plus `zypper.kernel-default-debuginfo-.help` was attempted and not written (exit 2). Other images got attempts for subcommand help too (no files were needed for the hardware rows, all `tool-missing`).
- Tests: `tools/test_check_man_subhelp.py` (new, 12 tests):
  - `test_subcommand_row_with_its_help_cached_is_confirmed` (positive)
  - `test_subcommand_row_flag_missing_from_its_help_is_flag_missing` (negative)
  - `test_subcommand_row_without_its_help_is_not_checkable` (negative, reason and tag)
  - `test_empty_subcommand_help_is_not_a_silent_pass`
  - `test_tool_missing_row_with_subcommand_stays_tool_missing`
  - `test_plan_skips_cached_help_and_missing_tools`
  - `test_collect_script_writes_subcommand_help_only_on_success`
  - `test_collect_script_without_subcommands_adds_no_sub_help_call`
  - `test_real_packages_file_parses_with_known_scopes`
  - `test_entry_lines_parse_scope_and_package`
  - `test_bad_entry_is_a_clean_error`
  - `test_ipmitool_and_nvme_have_no_entry_and_report_the_gap`

## Checks
- Suite: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"` -> `Ran 1232 tests in 59.022s` / `OK`.
- Validate: `python3 -B tools/validate.py` -> `213 cards, 24 skills: 0 errors, 0 warnings`.
- No card was edited. Dry run only (`tools/check-man --topic hardware` and `--topic debug-artifacts`, `--out` under /tmp/opencode, removed after use).

Report before (U-1) vs after (this lane):

hardware topic
- `ipmi-sel-read-triage-clock-and-clear` rows 1-6 (`ipmitool sel info`, `sel elist`, `sel elist last <COUNT>`, `sel time get`, `sel clear`, `sel time set <TIME>`): before `tool-missing`; after `tool-missing`. Still not checkable: ipmitool has no package in packages.txt (gap above).
- `nvme-smart-log-critical-warning-bit-and-field-texts` rows 1-2 (`nvme log smart <DEVICE>`, `nvme smart-log <DEVICE>`): before `tool-missing`; after `tool-missing`. Still not checkable: nvme has no package (gap above).

debug-artifacts topic (`debuginfo-package-per-family`)
- Row 8 `zypper install kernel-default-debuginfo-<VERSION>` (sles15sp6): before `not-checkable`, reason "no cached help for zypper install; no cached help for zypper kernel-default-debuginfo-"; after `not-checkable`, reason "no cached help for zypper kernel-default-debuginfo-". The `zypper install` help is now cached and read. The row still cannot be checked: the parser reads the package-name argument (no flag before it) as a second subcommand, and `zypper kernel-default-debuginfo- --help` exits 2 (no help exists for a package name). Needs a parser decision, not done here.
- Row 3 `zypper search -s kernel-default-debuginfo` (sles, not in U-1's list): before `not-checkable` (no `zypper.search.help`); after `confirmed` via `zypper.search.help` (`-s` documented there), proposed tag `man` (dry run; not applied). Next lane decides the apply.
- Other rows of the card: unchanged by this lane.

Note: the tool's own sub-help attempts for trailing argument words (e.g. `kernel-default-debuginfo-`) are logged in `_install.log`, not as files; harmless, but it means a per-word collection runs a few extra `--help` calls.

Scope left for the next lane (not done here):
- `dev/man-check.md` Procedure step 4 still says the collector gathers only man and `--help`; it should mention `<tool>.<subcommand>.help`. Out of this lane's file list.
- Chain subcommands (`ipmitool sel time get`, `nvme log smart`) are checked per word, so `ipmitool time --help` and `nvme smart --help` would not exist; those rows stay not-checkable even after a package is settled. A chain-aware help command (e.g. `ipmitool sel help`) is a design decision for a later lane.

STATUS: DONE
cost: in=~250k out=~12k (estimate)

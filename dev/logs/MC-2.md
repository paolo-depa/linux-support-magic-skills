# MC-2: fresh review of MC-1 (sos, supportutils man-check run) + card verdicts

## Verdict
`sosreport-collect-low-impact-archive: fixed`
`supportconfig-collect-low-impact-archive: fixed`

## Checks
- packages.txt: `sos rhel:sos debian:sosreport` and `supportconfig sles:supportutils` match TM-1 entry A and its human approval (2026-12-22); same layout as the existing rows (tool line, then `#` evidence lines; no sles row for sos, no rhel/debian row for supportconfig, as TM-1 says).
- Help spot-checks (cache under `dev/cache/man-check/`, git-ignored):
  - `almalinux_10/sos.report.help` line 1 `usage: sos report`; `--batch` line 7, `--case-id` line 36, `--low-priority` line 64, `-t THREADS, --threads THREADS` line 15 (rows 4).
  - `debian_13/sos.report.help`: `--batch` 7, `--case-id` 36, `--low-priority` 63, `-t, --threads THREADS` 15 (row 5).
  - `almalinux_10/sos.clean.help` and `debian_13/sos.clean.help` line 1 `usage: sos clean|mask TARGET [options]` (rows 6, 7).
  - `registry.suse.com_bci_bci-base_15.6/supportconfig.help`: `-r <srnum>` 71, `-m` 66, `-i <keyword list>` 61, `-T <seconds>` 48, `-l` 65 (rows 3 to 6); `supportconfig.man` also documents `-F`, `-i`, `-r`.
  - All 8 flipped rows are tool + subcommand/flag only; no false `man`.
- Unchanged rows: rows 2/3 (sosreport `rpm -q sos`, `dpkg -s sosreport`) and row 2 (supportconfig `rpm -q supportutils`) were `man` before (git diff shows no change); both `df` rows stay `unverified` because they name paths.
- Card `verified:` stays `unverified` on both: front matter has `tools:` and no `tool:`, so `_lib.subject_verified` takes the lowest tag over all rows, which is the `df` row.
- cmp: both cards against both skill references (support-archive-reading, vendor-escalation-package): byte-identical (after my prose fix and rebuild too). `deck/index.jsonl` diff touches only the two MC cards plus the three S-epic cards.
- Suite: `Ran 1309 tests`, `OK`. `tools/validate.py`: 216 cards, 24 skills: 0 errors, 0 warnings.
- Scope: MC files (packages.txt, 2 cards, 4 refs, MC-1.md, MC-2.md); S epic and DH files and dev/decisions.md, skill-map.md, worker-brief.md belong to other lanes.

## Fixes applied
MC-1 recorded the prose as false; verified against the cache: sos/supportconfig man and help are cached and the `man` rows are checked. Prose-only edits; table rows, front matter and `df` statements untouched.

sosreport-collect-low-impact-archive (Details):
- before: "No sos tool, man page or cache entry is local; every flag, path and behaviour here is from the upstream pages in `sources`, not checked."
- after: "The `man` rows are checked for flag syntax in the `sos report` and `sos clean` help (sos 4.11.2 on AlmaLinux 10, 4.9.1 on Debian 13). Paths and behaviour are from `sources`, not checked."
- before: "Which family ships `sos`, its package names and per-release presence are not checked."
- after: "The package is `sos` on RHEL and `sosreport` on Debian; other releases are not checked."
- room: 672 -> 687 tokens (first wording gave 714, trimmed under 700).

supportconfig-collect-low-impact-archive:
- Summary before: "...No local copy exists, so every flag below, the package name `supportutils` and its presence on a release are from `sources` and not checked."
- Summary after: "...The flags in the `man` rows below are checked for syntax only; paths and behaviour are from `sources` and not checked."
- Details before: "No supportconfig, man page or cache entry is local; every flag, path and behaviour here is from `sources` and package presence is not checked."
- Details after: "The `-r`, `-m`, `-i`, `-T` and `-l` flags are documented in the man page and help of package `supportutils` 3.2.10 (SLE BCI 15.6); other releases are not checked."
- Pressure line: dropped "(upstream, not checked)" after `-l` (the help documents it, line 65).
- room: 675 -> 668 tokens.

Build/export: `24 skills, 245 references: 2 written, 0 removed` (final run); `wrote 216 records to deck/index.jsonl`; `tools/room` both inside 120 to 700 (`files 2 over 0`).

STATUS: DONE
cost: in=60000 out=6000 (estimate)
- Push done 2026-12-22 at the human's request: 23c14ea..c8e17b6  main -> main.

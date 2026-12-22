# MC-1: approved man-check run (sos, supportutils; 2 packages.txt rows)

Lane scope: TM-1 entry A, human-approved 2026-12-22 (two settled entries: rhel `sos` /
debian `sosreport`, sles `supportutils`). Network used only for the collector's package
install/read on the three already-local images. No pull happened. No git write command.

## Changes

Two rows added to `tools/man-check/packages.txt`, verbatim:

```
sos rhel:sos debian:sosreport
# rhel: the sosreport-collect-low-impact-archive row `rpm -q sos` names the package.
# debian: the same card's row `dpkg -s sosreport` names the package.
# sles: no row uses sos on sles. Human-approved 2026-12-22 (dev/logs/TM-1.md entry A).

supportconfig sles:supportutils
# sles: the supportconfig-collect-low-impact-archive row `rpm -q supportutils` and that card's text name the package.
# rhel/debian: no row uses supportconfig there. Human-approved 2026-12-22 (dev/logs/TM-1.md entry A).
```

Stale `.missing` markers deleted (TM-1 operational finding 1), exactly three, nothing else
removed from the cache:

- `dev/cache/man-check/almalinux_10/sos.missing` (2026-12-14 09:28)
- `dev/cache/man-check/debian_13/sos.missing` (2026-12-14 09:29)
- `dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/supportconfig.missing` (2026-12-14 09:30)

No other `sos.*` or `supportconfig.*` file existed in those dirs, so the removal leaves the
tools truly uncached and the collector runs. `podman image exists` returned 0 for all three
images before the run (almalinux:10, debian:13, registry.suse.com/bci/bci-base:15.6); the
two candidate SLES proxies were already `pulled` in `_candidates.json`, so the run probed
nothing new.

Collector command (network run, dry run; N5 command form, scoped to the topic so the
install set is only this topic's uncached tools, i.e. these two packages):

```
python3 -B tools/check-man --topic support-bundles --out /tmp/opencode/man-check/mc-1-2026-12-22
```

Exit 0. Report (scratch, outside the repo, removed at the end of the lane):
`/tmp/opencode/man-check/mc-1-2026-12-22.{json,md}`; the apply run wrote
`/tmp/opencode/man-check/mc-1-2026-12-22-apply.{json,md}`. Per-row evidence is transcribed
below so it survives the scratch removal.

Installs, from each image's `_install.log` (all clean, no failure):

- almalinux:10: `sos-4.11.2-7.el10_3.noarch` from `baseos` plus python dependencies.
- debian:13: `sos 4.9.1-1` and `sosreport 4.9.1-1` set up (apt pulled both; sosreport is the
  binary package).
- registry.suse.com/bci/bci-base:15.6: `supportutils-3.2.10-150600.3.6.5.noarch` from
  `SLE_BCI`, with gawk, iproute2, libbpf1, libmnl0, libxtables12, update-alternatives.

Cache files written: `sos.man`, `sos.help`, `sos.present`, `sos.report.help`,
`sos.clean.help` on almalinux_10 and debian_13; `supportconfig.man`, `supportconfig.help`,
`supportconfig.present` on the BCI image. Both `sos report --help` and `sos clean --help`
exited 0, so TM-1's one flagged risk did not materialise.

## Rows

Before = `man-check-n7-2026-12-14.json` (the `tool-missing` state TM-1 surveyed). After =
this run's report. Card row numbers count non-`n/a` Commands rows, as the checker does.

`sosreport-collect-low-impact-archive` (rows 1 to 7):

| Row | Family | Command | Before | After |
| - | - | - | - | - |
| 1 | all | `df -h /var/tmp /var/log` | confirmed, unverified | confirmed (almalinux help-only, BCI help-only, debian man), unverified: row names paths |
| 2 | rhel | `rpm -q sos` | confirmed, man | confirmed, man (unchanged) |
| 3 | debian | `dpkg -s sosreport` | confirmed, man | confirmed, man (unchanged) |
| 4 | rhel | `sos report --batch --case-id <CASE> --low-priority --threads=1` | tool-missing `sos`, unverified | confirmed help-only (`sos report --help` holds all four flags), proposed man |
| 5 | debian | same | tool-missing `sos`, unverified | confirmed help-only, proposed man |
| 6 | rhel | `sos clean <ARCHIVE>` | tool-missing `sos`, unverified | confirmed help-only (`sos clean --help` exit 0), proposed man |
| 7 | debian | `sos clean <ARCHIVE>` | tool-missing `sos`, unverified | confirmed help-only, proposed man |

Rows 4 to 7 were checked against the subcommand's own help only (`check_unit` rule); the
tool's man page holds `--batch` and `--threads` but not `--case-id` or `--low-priority`,
which is why `docs` is `help-only`.

`supportconfig-collect-low-impact-archive` (rows 1 to 6; the two `n/a` rows are not counted):

| Row | Family | Command | Before | After |
| - | - | - | - | - |
| 1 | all | `df -h /var/log /var/tmp` | confirmed, unverified | confirmed, unverified: row names paths |
| 2 | sles | `rpm -q supportutils` | confirmed, man | confirmed, man (unchanged) |
| 3 | sles | `supportconfig -r <CASE> -m` | tool-missing `supportconfig`, unverified | confirmed from `man supportconfig` (`-r`, `-m`), proposed man |
| 4 | sles | `supportconfig -i <KEY>` | tool-missing, unverified | confirmed (`-i`), proposed man |
| 5 | sles | `supportconfig -T <SECONDS>` | tool-missing, unverified | confirmed (`-T`), proposed man |
| 6 | sles | `supportconfig -l` | tool-missing, unverified | confirmed (`-l`), proposed man |

Not checkable, left as they were: none on these two cards. Every row of both cards moved
from tool-missing to confirmed; the only rows that stay `unverified` are the two `df` rows,
because they name paths and ADR 0015 / `names_path_or_script` keep a path-naming row
unverified even when every image confirms it.

Card-level `verified:` stayed `unverified` on both cards for the same reason: the front
matter declares `tools:` (not `tool:`), so `lib.subject_verified` takes the lowest row tag,
and that is the path-naming `df` row. Recorded, not changed by hand.

## Apply

Dry-run scope first, on a copy (`cp -a deck/cards /tmp/opencode/mc1-cards`), then
`--cards-dir` on that copy with `--offline --apply`: 8 changes, `diff -rq` reported exactly
two files differing, both cards of this lane, and the unified diff held only rows 4 to 7 of
one card and rows 3 to 6 of the other, each `unverified -> man`. No other support-bundles
card changed (their proposals already equal their tags).

Applied on the real tree with the documented flow:

```
python3 -B tools/check-man --topic support-bundles --offline --out /tmp/opencode/man-check/mc-1-2026-12-22-apply --apply
```

`applied 8 card change(s)`, same eight lines; `git diff` limited to the two cards and
`tools/man-check/packages.txt`. Applied tag changes: 4 rows in
`sosreport-collect-low-impact-archive` (4, 5, 6, 7) and 4 in
`supportconfig-collect-low-impact-archive` (3, 4, 5, 6), all `unverified -> man`.

The run's report also proposed `man` for rows of `evidence-archive-check-size-and-checksum-before-upload`
and `support-state-facts-to-record-before-escalation`; their tags already equalled those
proposals, so the apply wrote nothing there (confirmed by the copy run and by `git diff`).

## Findings for the H review

- Card text is now stale, and I did not touch it (card text edits are gated, not part of an
  apply): `sosreport-collect-low-impact-archive` Summary and Details line 1 say "No sos
  tool, man page or cache entry is local; every flag ... not checked", and
  `supportconfig-collect-low-impact-archive` says the same and that the package name and
  presence are not checked. Both statements are now false: the flags were checked against
  the image's man/help and the packages were installed there. `Details` line about "which
  family ships sos, its package names and per-release presence are not checked" also needs
  rewording. A follow-up card-text lane after the H review owns that.
- The Summary/Details claim about families is still true in a narrower sense: the check ran
  on AlmaLinux 10 (proxy for rhel), Debian 13 and SLE BCI 15.6 (proxy for sles); other
  releases were not checked.
- `sos report`/`sos clean` row evidence is syntax only, as ADR 0014 / `dev/man-check.md`
  say: it proves the flags are documented, not that collection is low-impact.

## Checks

- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`:
  `Ran 1309 tests in 60.079s` / `OK` (the TC1 lane's taskcommit tests are included in that
  count).
- `python3 -B tools/validate.py`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `python3 -B tools/build.py`: `24 skills, 245 references: 4 written, 0 removed`;
  `python3 -B tools/export.py`: `wrote 213 records to deck/index.jsonl`. Tool-written files:
  `deck/index.jsonl` and the four skill references
  (`skills/support-archive-reading/references/{sosreport,supportconfig}-collect-low-impact-archive.md`,
  `skills/vendor-escalation-package/references/{sosreport,supportconfig}-collect-low-impact-archive.md`).
- `python3 -B tools/room` on both cards: 672 and 675 tokens, both inside 120 to 700
  (`files 2 over 0`).

STATUS: DONE
cost: in=52000 out=5200 (estimate)

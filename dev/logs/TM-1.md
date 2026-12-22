# TM-1: E11 man-check list proposal (for human approval; no cache run)

Read-only lane. Nothing changed but this log: no `tools/man-check/packages.txt` edit, no
cache run, no network, no git write. `dev/decisions.md` was read, not touched (the RB lane
owns it); `tools/` and the fixtures were read, not touched (the RM and CK lanes own them).

## Rows surveyed

- Report used: `dev/logs/man-check-n7-2026-12-14.json` (the N7 whole-deck cache-only run,
  the latest; N6 and N5 report the identical result on every row, entry 40 and entry 42 in
  `dev/decisions.md`). Cross-checked against `dev/logs/man-check-2026-12-14.json`, the file
  RB-4 counted from.
- Ten cards, taken from the `tool-missing` rows of the E11 tasks T120 to T124 (card ids
  copied from the report records; topics in brackets):

| Card | Topic | tool-missing rows |
| - | - | - |
| crypto-policy-show-check-and-openssl-handshake-probe | time-dns-tls | 7 |
| apparmor-denied-and-allowed-lines-and-complain-mode | system-log | 5 |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | time-dns-tls | 4 |
| log-clock-jumps-and-time-source | system-log | 3 |
| selinux-avc-search-and-dontaudit-visibility | system-log | 6 |
| kauditd-backlog-full-stall-and-failure-mode | kernel-log | 3 |
| log-audit-record-fields | system-log | 3 |
| log-auth-lines-are-data | system-log | 1 |
| sosreport-collect-low-impact-archive | support-bundles | 4 |
| supportconfig-collect-low-impact-archive | support-bundles | 4 |
| total | | **40** |

- Real count: **40** rows, not 32. RB-4's "32" (its message and its question 2) cannot be
  reproduced from the JSON: its per-card numbers differ on five cards (it gives apparmor 4
  against 5, chrony 3 against 4, selinux 3 against 6, log-audit-record-fields 2 against 3,
  log-clock 1 against 3). 40 is the number of records with `"result": "tool-missing"` in
  those ten cards; this proposal surveys all 40.
- Every one of the 40 rows is `unverified` today (checked against the card tables), 32 of
  them on family `all`, 4 on `rhel`/`debian` (sos) and 4 on `sles` (supportconfig). None
  names a literal path or a gdb script, so the `names_path_or_script` demotion does not
  touch any of them.
- The other E11-era cards with `tool-missing` rows are outside the ten but share entries
  below: `log-sshd-connection-and-auth-lines` (2 journalctl rows), and 118 further
  `tool-missing` rows in the four topics these cards live in. Deck-wide, the 18 tools in
  this list hold 107 `tool-missing` rows (journalctl alone 69 rows in 44 cards).
- Cache state: `dev/cache/man-check/` holds four image dirs (`almalinux_10`,
  `almalinux_9`, `debian_13`, `registry.suse.com_bci_bci-base_15.6`). A tool has
  `<tool>.man`/`<tool>.help`/`<tool>.present` when the base image shipped it and
  `<tool>.missing` when it did not. All four images are in local podman storage today, so
  the run below needs no image pull.

## Proposal

Format follows the N5/D4 list (`dev/logs/N5-D4.md`): per tool, per family, the package,
the document check-man reads, and the state. `cache-hit` = the man/help text is already in
`dev/cache/man-check/` and no install is needed; `fetch-needed` = the package name is
settled and the run must install it; `unresolved` = no permitted source names the package.

### A. fetch-needed, settled from the cards' own rows (8 rows covered)

| Tool | Family | Package | Document check-man reads | State | Rows |
| - | - | - | - | - | - |
| sos | rhel | sos | `man sos` plus `sos report --help`, `sos clean --help` | fetch-needed: `almalinux_10/sos.missing` | 2 (rows 4, 6) |
| sos | debian | sosreport | same | fetch-needed: `debian_13/sos.missing` | 2 (rows 5, 7) |
| sos | sles | not needed | - | n/a: the card has no sles row | 0 |
| supportconfig | sles | supportutils | `man supportconfig` plus `supportconfig --help` | fetch-needed: `registry.suse.com_bci_bci-base_15.6/supportconfig.missing` | 4 (rows 3 to 6) |

Why these packages, per entry:

- sos on rhel: card row 2 is `rpm -q sos` (tag `man`), which names sos as the package.
- sos on debian: card row 3 is `dpkg -s sosreport` (tag `man`), which names sosreport.
- supportconfig on sles: card row 2 is `rpm -q supportutils` (tag `man`) and the card text
  says "the package name `supportutils`".

Expected effect if the run confirms the flags: 4 rows move `unverified` to `man` in
sosreport-collect-low-impact-archive (rhel rows 4, 6; debian rows 5, 7) and 4 in
supportconfig-collect-low-impact-archive (sles rows 3 to 6), plus the card-level `verified`
field follows the lowest row tag (ADR 0015). sos rows 4 and 5 name the subcommand `report`,
so the run must also cache `sos.report.help`; rows 6 and 7 need `sos.clean.help`. The
checker writes that only when `<tool> <sub> --help` exits 0, which an argparse-based `sos`
normally does, but that is not verifiable offline and is the one risk in this group.

### B. mixed: cache-hit on one family, unresolved on the others (11 rows, none covered yet)

Every row here is family `all`, and a row becomes `man` only when all three images confirm
(`dev/man-check.md`, step 6). The cache-hit half is done; the other half has no settled
package, so these rows cannot move in any run of this list.

| Tool | Family | State | Rows |
| - | - | - | - |
| update-crypto-policies | rhel | cache-hit: `almalinux_10` has `.present` and a 535-byte `.help` holding `--show`, `--is-applied`, `--check`, `--set`; the `.man` file is empty, so the source is help-only | 5 |
| update-crypto-policies | sles, debian | unresolved: `.missing` on both, no package named | |
| openssl | sles, debian | cache-hit: `openssl.present` with `.man` and `.help` on both | 2 |
| openssl | rhel | unresolved: `almalinux_10/openssl.missing`, no package named | |
| journalctl | rhel | cache-hit: `almalinux_10` `.present`, `.help` holds `-g`, `-o`, `--no-pager` | 2 here, 69 deck-wide in 44 cards |
| journalctl | sles, debian | unresolved: `.missing` on both, no package named | |
| timedatectl | rhel | cache-hit: `almalinux_10` `.present` (no flag in its row) | 1 |
| timedatectl | sles, debian | unresolved: `.missing` on both, no package named | |
| hwclock | sles | cache-hit: BCI 15.6 `.present`, `.help` holds `--systohc` | 1 |
| hwclock | rhel, debian | unresolved: `.missing` on both, no package named | |

Checker notes for this group:

- openssl rows 6 and 7 name the subcommands `s_client` and `x509`, and no
  `openssl.s_client.help`/`openssl.x509.help` is cached yet. The run would collect them;
  `openssl s_client --help` and `openssl x509 --help` both exit 0 and print `s_client` and
  `x509` with `-connect`, `-showcerts`, `-in`, `-noout`, `-dates`, `-subject` (checked on
  the host's OpenSSL 3.5.3, so this is a checker-mechanics fact, not family evidence).
- The rhel `update-crypto-policies` man page cached from AlmaLinux 10 is empty, so the five
  rows would be confirmed from `--help` alone; that is allowed (`docs: help-only`).

### C. unresolved: no permitted source names the provider (17 rows, not covered)

| Tool | Family | Rows | Reason |
| - | - | - | - |
| aa-status | rhel, sles, debian | 2 | `unresolved`: `.missing` in all three caches; `packages.txt`, the report and every card row name no provider for the AppArmor tools |
| aa-complain | rhel, sles, debian | 1 | same |
| aa-enforce | rhel, sles, debian | 1 | same |
| auditctl | rhel, sles, debian | 3 | `unresolved`: `.missing` in all three caches; the card cites auditctl(8) only |
| ausearch | rhel, sles, debian | 4 | `unresolved`: `.missing` in all three caches; the cards cite ausearch(8) only |
| aureport | rhel, sles, debian | 1 | `unresolved`: same, aureport(8) only |
| audit2allow | rhel, sles, debian | 1 | `unresolved`: same, audit2allow(1) only |
| semodule | rhel, sles, debian | 2 | `unresolved`: same |
| getenforce | rhel, sles, debian | 1 | `unresolved`: same |
| sestatus | rhel, sles, debian | 1 | `unresolved`: same |

None of these ten tools has a `packages.txt` row, and no card in the deck runs a package
manager for them. Guessing a name (for example a `*-utils` or `*-scripts` package) would
break the copied-never-recalled rule, so they stay `unresolved` here.

### D. out-of-scope: not a package gap (4 rows)

| Tool | Rows | Reason |
| - | - | - |
| chronyc | 4 | `out-of-scope`: every chronyc row names a subcommand (`tracking` 2, `sources` 1, `makestep` 1) and `check_unit` requires that word inside `<tool>.<subcommand>.help`. On the host's chronyc, `chronyc tracking --help` exits 0 but prints the generic usage, byte-identical to `chronyc --help`, with no `tracking`; so the checker would return `subcommand-missing` and the row would stay `unverified` even with the package installed. Package name is also unresolved. |

The chronyc rows are not a fetch target. They need either a checker change (read the tool's
man page for subcommand words) or a reviewer, and that is a `tools/` decision, not this
list.

## Coverage

- Covered by this proposal: **8 of 40 rows** (20%): sos 4, supportconfig 4.
- Left unverified: **32 of 40**.
  - 28 blocked on an `unresolved` package (group B 11 + group C 17).
  - 4 `out-of-scope` (chronyc), which no package entry can fix.
- If the 11 `unresolved` providers were settled, up to 28 more rows of the ten cards could
  be confirmed, and up to 95 `tool-missing` rows deck-wide (107 for these 18 tools, minus
  the 8 settled and the 4 chronyc rows). The single highest-leverage item is the
  journalctl/timedatectl provider: 69 journalctl rows in 44 cards, plus 1 timedatectl row.
- Two operational facts change the run itself:
  1. **A stale `<tool>.missing` marker blocks a re-check.** `tool_cached()` in
     `tools/check-man` (lines 555 to 560) treats `.missing` as a cached result, and
     `collect_image` (lines 519 to 524) then skips the install, `subcommand_plan` (lines
     506 to 513) skips the help. So a run with a new `packages.txt` row but the old marker
     still in place is a silent no-op. The markers to delete for this list are
     `almalinux_10/sos.missing`, `debian_13/sos.missing` and
     `registry.suse.com_bci_bci-base_15.6/supportconfig.missing`; for group B later, the
     matching `<family>/<tool>.missing` of each unresolved family.
  2. **`.present` is not stale.** A present tool keeps its cached man/help; only the
     `.missing` markers need removal.

## Ask

Approve this list for a networked cache run (N5 method), in two steps:

1. Now: the two settled entries of group A only (sos on rhel and debian, supportconfig on
   sles), with the three stale `.missing` markers removed first. This is a package install
   in four already-local images, no image pull, and it should turn 8 rows `unverified` to
   `man` after the usual review gate.
2. Then, for the remaining 28 rows: approve a package-index lookup to settle the 11
   unresolved providers, using the same three sources the existing `packages.txt` comments
   cite (AlmaLinux 10 primary metadata, the scc.suse.com package search, the Debian
   Contents index). A second list and a second run follow; nothing in group B or C can move
   before that lookup exists.

No card, `packages.txt`, tool or decision file was touched by this lane. This list is a
proposal only: `tools/lab` is not involved, nothing is tagged `man` by approving it, and the
run's own report is the evidence, not this log.

STATUS: DONE
cost: in=38000 out=4200 (estimate)
- Approved 2026-12-22 by the human: the two settled entries (rhel `sos` / debian `sosreport`; sles `supportutils`) are approved for a networked cache run (N5 method, future session); the 15 unsettled entries stay logged.

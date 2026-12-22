# MC3-V H review verdicts of the E11 man-check retag (run MC-3)

Merged from lane MC3-R2 (a byte copy of dev/logs/MC3-R2.md); section 7 holds the 16 per-card verdicts.

## Lane R2

Task: lane 5 of run MC-3 (decision 24 (g)). Role: reviewer, tier H, fresh session. Inputs: `dev/logs/man-check-2026-12-22.{md,json}` (22 cards, 113 rows), `dev/logs/MC3-R.md`, `dev/logs/MC3-F2.md`, `dev/logs/MC3-L.md` (notes for the reviewer), `tools/man-check/packages.txt` (approved E11 block and sssctl row), the cache `dev/cache/man-check/<image>/` (man and help text of the three family images).

## 1. Method

- Evidence refresh. The dated report predates the sssctl sles install. I re-ran the tool offline on a copy of the 22 cards (`python3 -B tools/check-man --offline --cards-dir /tmp/opencode/MC3-R2/cards --out /tmp/opencode/MC3-R2/report`, same method as MC3-R). Delta against the dated report: exactly the 4 sssctl rows (rows 2 to 5), `tool-missing` to `confirmed`, proposed `man`; every other record identical. Totals: 113 rows, confirmed 81, flag-missing 10, subcommand-missing 6, not-checkable 5, tool-missing 11; proposed `man` 68 (64 from the full run plus the 4 sssctl rows). The dated report files were not touched.
- Of the 68 proposed rows, 22 already carried `man` in the cards (no change); 46 rows would flip from `unverified`.
- Review per row: (1) the row's family result is `confirmed` in every image its family names (all 68: yes; the sles sssctl rows are help-only after the approved `sssd-tools` install, no man page); (2) plain tool-and-flags test (path, session, subcommand rule); (3) the command's meaning against the tool's own help. Meaning was read from the cached man or help text of the three images (`dev/cache/man-check/...`), and on this workstation (openSUSE Tumbleweed, systemd 262) from the local pages of `journalctl`, `findmnt`, `systemd-analyze`, `getent`, (`hwclock`, `auditctl`, `semodule`, `getenforce`, `ausearch`, `sssctl`, `dpkg` and `dnf` are not installed here; for those the cached image text is the only evidence, and it is the same text the tool used).
- Retag: the tool wrote the tags. A scratch wrapper loaded `tools/check-man`, read the offline report, set the 4 rejected rows back to `unverified` in the in-memory report and called the tool's own `write_cards` on the 22 live cards (it also recomputes card-level `verified:` by `lib.subject_verified`). No tag was typed by hand. The wrapper and the scratch copies lived under `/tmp/opencode/MC3-R2/` and are removed.

## 2. Rules applied

- Subcommand rows: a subcommand with its own help (`openssl s_client`/`x509`, `sssctl <sub>`, `zypper verify`, `dnf check`, `getent`-databases list) confirms its own flags. `systemctl` and `systemd-analyze` have no per-subcommand help: the cached `systemctl.<sub>.help` files are all the same 12585-byte global text. A no-flag subcommand row (`systemctl is-system-running`, `reset-failed`, `daemon-reload`, `systemd-analyze time|blame|critical-chain|verify`) is approved: the subcommand name and its one-line description are in the tool's own list, and the deck already carries such rows as `man` (`dnf repoquery`, `apt-cache policy`, `sos clean`). A row with a subcommand and a flag whose subcommand has no own help (`systemctl status <UNIT> --no-pager`) stays `unverified`.
- Placeholder rows (`fuser -v <LOCKFILE>`, `systemd-analyze verify <FILE>`, `openssl x509 -in <PEM>`): approved under the placeholder precedent (decision 41 (d), `ls -l <LOCKFILE>`); none names a literal path.
- State-changing rows (`auditctl -b/-f 2`, `systemctl daemon-reload`, `systemctl reset-failed`, `semodule -DB`, `semodule -B`, `hwclock --systohc`, `zypper verify`): MC3-L expected these to stay `unverified`, and I decided differently. `man` states that tool and flags are documented, not that the command is safe; the deck already tags `zypper install`, `dnf install`, `sos report` and `make ... modules` as `man`, and `dev/man-check.md` says flag presence is not behavior. Each of these rows sits under a `CONFIRM WITH HUMAN:` line of its card and its flag meaning matches the local help (checked below). Items for the human: if the state-change rows should still stay `unverified`, say so and a follow-up lane sets them back; they are named in this list and all appear in section 4.
- Crypto `--set` rows (5 rows with `update-crypto-policies`): stay as they are, `tool-missing` on debian (no package in the trixie Contents files), never a `man` proposal.

## 3. Meaning checks (command against the tool's own help)

- `auditctl -s` reports the kernel audit status; `-b` sets the max number of outstanding buffers (kernel default 64); `-f [0..2]` failure mode 0 silent, 1 printk, 2 panic (auditctl man, all three images). Matches the kauditd card.
- `semodule -DB` is the man page's own example for turning on all `dontaudit` denials, `semodule -B` the example to turn them back on (`-B, --build`: force a rebuild, also reloads unless `-n`). `audit2allow -a -w`: `-a | --all` reads audit and message logs, `-w | --why` translates a denial. `ausearch -m` takes a comma separated type list, `-ts recent` is "10 minutes ago". `getenforce`, `sestatus`: no flags.
- `journalctl --list-boots`, `-b [ID]`, `-o short-iso`, `--utc`, `-u UNIT`, `--no-pager` all as the card uses them (local man 262 and image man). `uname -r` kernel release. `timedatectl` no flags. `mokutil --sb-state` is in the synopsis.
- `systemctl is-system-running` ("Check whether system is fully running"), `reset-failed` ("Reset failed state"), `daemon-reload` ("Reload systemd manager configuration"), `--failed` ("Shortcut for --state=failed"), `--no-pager`. `findmnt -x/--verify` ("verify mount table content (default is fstab)"), `-s/--fstab`.
- `systemd-analyze time|blame|critical-chain|verify` each listed with the description the card paraphrases.
- `sssctl domain-list|domain-status|user-show|config-check`: each subcommand has its own help (`Usage: sssctl <sub> ...`); the one-line list matches ("List available domains", "Print information about domain", "Information about cached user", "Perform static analysis of SSSD configuration"). The card rows use none of the subcommand flags (`-s/--start` of `domain-list` is named in the card Pitfalls only).
- `openssl s_client -connect ... -showcerts` ("Show all certificates sent by the server"), `openssl x509 -in -noout -dates -subject` (each in `openssl x509 -help` of all three images).
- `getent ahosts|hosts|passwd`: the database list is in the getent help; local `man getent` says `ahosts` calls getaddrinfo with AF_UNSPEC and `hosts` uses gethostbyname2/gethostbyaddr, as the card says. `dig +search`: "uses the search list ... not used by default"; `+timeout=T`: query timeout, default 5 s (matches the glibc card Pitfall).
- `zypper verify`: own help lists `-D, --dry-run` ("Don't change anything, just report what would be done"), `--debug-solver`; `dnf check` is "check for problems in the packagedb" in `dnf --help`; `hwclock --systohc`: "Set the Hardware Clock from the System Clock, and update the timestamps in /etc/adjtime". `fuser -v`: verbose, ps-like output.
- Unchecked: behavior of any row (the tag does not claim it); presence of `journalctl` pages on almalinux (help-only there); sles is an SLE BCI proxy, rhel an AlmaLinux 10 proxy.

## 4. Applied tag set (42 rows, `unverified` to `man`, written by the tool)

- kauditd-backlog-full-stall-and-failure-mode: rows 1, 2, 3.
- package-manager-lock-holder-before-any-delete: row 1.
- solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver: rows 1, 3, 5.
- case-summary-fields-for-a-vendor-escalation: rows 1, 2, 3, 4.
- support-state-facts-to-record-before-escalation: row 7.
- failed-unit-triage-is-system-running-and-systemctl-failed: rows 1, 2, 4.
- fstab-nofail-and-device-timeout-against-emergency-mode: rows 1, 2.
- selinux-avc-search-and-dontaudit-visibility: rows 1, 2, 3, 4, 5, 6.
- slow-user-lookup-nss-order-getent-and-pam-leg: row 2.
- sssd-read-service-state-domain-status-logs-and-cache-files: rows 2, 3, 4, 5 (the 4 sssctl rows, evidence MC3-F2), 8.
- systemd-analyze-blame-critical-chain-time-and-verify: rows 1, 2, 3, 4.
- chrony-sources-symbols-makestep-and-rtc-before-stepping: row 4.
- crypto-policy-show-check-and-openssl-handshake-probe: rows 6, 7.
- dns-lookup-path-nsswitch-hosts-getent-versus-dig: rows 1, 2, 3, 4.
- glibc-dns-timeouts-resolv-conf-options-and-res-options: row 1.
- systemd-resolved-read-status-stub-listener-dnsovertls-and-cache: row 7.

Diff check: after the apply, a comparison of every proposed-`man` row (68) against the live card tag shows exactly 4 differences, the 4 rows I rejected (section 5), and nothing else; the card diff holds only Commands tag cells and `verified:` lines. `git diff --stat -- deck/cards`: 16 files changed, 51 insertions, 51 deletions (42 tag cells plus 9 `verified:` lines). Card-level `verified: unverified` to `man` (computed by the tool, ADR 0015): kauditd-backlog, package-manager-lock-holder, solver-conflict-evidence, case-summary-fields, fstab-nofail, selinux-avc-search, sssd-read-service-state, systemd-analyze-blame, dns-lookup-path (9 cards). `lab` rows: 13, untouched.

## 5. Rejected for `man` (proposed `man`, kept `unverified`)

| Card | Row | Command | Reason |
| - | - | - | - |
| apparmor-denied-and-allowed-lines-and-complain-mode | 3 | `journalctl -g "apparmor="` | MC3-L note: row family `all`, subject exists on sles and debian only (the other four rows of the card are `tool-missing` on rhel), the card needs a family split; the flag alone is documented on all three. Gains no card-level flip. |
| failed-unit-triage-is-system-running-and-systemctl-failed | 3 | `systemctl status <UNIT> --no-pager` | subcommand plus flag; `systemctl` has no own help per subcommand (global text), so the subcommand's own flags were not checked (PROTOCOL review rule) |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 2 | `RES_OPTIONS="single-request-reopen" getent ahosts <NAME>` | the tool checked `getent ahosts`; the environment variable and its value, which carry the row, are resolv.conf(5) facts the tool never read: tag stronger than the evidence |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 5 | `systemd-analyze cat-config systemd/resolved.conf` | the argument is a config file name (the man page documents the `NAME` form with `systemd/logind.conf`); that `systemd/resolved.conf` exists and where it resolves is a path fact the help cannot confirm (N5 precedent, decision 15) |

## 6. Rows kept as they are (not proposed `man`)

- flag-missing (10): evidence-archive row 1 (`du -sh`, combined token); package-history rows 1, 2 and rpm-database rows 7, 8 (`rpm -qa`, `lab` tag kept); rpm-database row 6 (sles `rpmdb --verifydb`); support-state rows 8, 9 (`rpm -qi`); systemd-boot row 2 (`systemctl list-jobs --after`); systemd-resolved row 6 (`ss -lntu`, combined token). The `-sh`, `-lntu` and `-qa`/`-qi` rows are real flags that the combined-token and help-text limits of the tool miss; a human or a split row can settle them later.
- subcommand-missing (6): chrony rows 1, 2, 3 (`chronyc tracking|sources -v|makestep`: subcommand help not cached as a flag source); sssd row 1 and systemd-resolved row 1 and systemd-boot row 1 (the parser reads a unit name as a subcommand).
- tool-missing (11 after the sssctl settlement): apparmor rows 1, 2, 4, 5 (`aa-*` not installable on rhel: family difference); crypto rows 1 to 5 (`update-crypto-policies` absent on debian); resolved rows 3, 4 (`resolvectl` absent on sles, MC3-R section 5).
- not-checkable (5): livepatch rows 1, 3 and support-state rows 3, 4 (kernel paths under `/proc` or `/sys`), support-state row 12 (`zypper lifecycle`, no cached help).
- Path or session rows the tool already demoted: glibc row 3 (`printf ... >> /etc/resolv.conf`), the `cat`, `readlink -f /etc/resolv.conf` and `ls -l /var/...` rows.
- `lab` rows (13) keep their tag.

## 7. Per-card verdicts

Verdict `approved` means the retag evidence for the card was reviewed and the applied tags, if any, are the ones above; no card text was edited. No claim line needed a fix, so `dev/AUDIT.md` is unchanged.

## apparmor-denied-and-allowed-lines-and-complain-mode: approved
No tag change. Row 3 rejected (section 5); rows 1, 2, 4, 5 `tool-missing` on rhel stay `unverified`.

## case-summary-fields-for-a-vendor-escalation: approved
Rows 1 to 4 `man`; card-level `verified: man`. Meaning of `--list-boots`, `-b <BOOT_ID>`, `-o short-iso`, `--utc`, `uname -r`, `timedatectl` checked.

## chrony-sources-symbols-makestep-and-rtc-before-stepping: approved
Row 4 `man` (state change under the CONFIRM line; `--systohc` meaning matches); rows 1 to 3 stay `unverified` (subcommand-missing).

## crypto-policy-show-check-and-openssl-handshake-probe: approved
Rows 6, 7 `man` (own help of `s_client` and `x509` lists every flag); rows 1 to 5 stay `unverified` (tool-missing on debian).

## dns-lookup-path-nsswitch-hosts-getent-versus-dig: approved
Rows 1 to 4 `man`; card-level `verified: man`. getent has no man page in the cached images (help-only); local `man getent` confirms the `ahosts`/`hosts` meaning the card states.

## evidence-archive-check-size-and-checksum-before-upload: approved
No change (rows 2 to 7 already `man`, spot-checked: `sha256sum -c`, `xz -t`, `gzip -t`, `split -b`, `tar --list --file`); row 1 `du -sh` flag-missing.

## failed-unit-triage-is-system-running-and-systemctl-failed: approved
Rows 1, 2, 4 `man`; row 3 rejected (section 5). Card stays `verified: unverified`.

## fstab-nofail-and-device-timeout-against-emergency-mode: approved
Rows 1, 2 `man`; card-level `verified: man`. `daemon-reload` is covered by the CONFIRM line.

## glibc-dns-timeouts-resolv-conf-options-and-res-options: approved
Row 1 `man`; row 2 rejected (section 5); row 3 stays `unverified` (redirect to a path).

## kauditd-backlog-full-stall-and-failure-mode: approved
Rows 1 to 3 `man`; card-level `verified: man`. `-b` and `-f 2` sit under the CONFIRM line.

## livepatch-state-sysfs-directory-modules-and-taint: approved
No change; all rows `lab` or `n/a`.

## package-history-sources-rpm-zypp-dnf-and-dpkg: approved
No change; all rows `lab` (the `rpm -qa` flag-missing rows keep `lab`).

## package-manager-lock-holder-before-any-delete: approved
Row 1 `man` (placeholder file argument); row 2 already `man`; card-level `verified: man`.

## rpm-database-check-on-a-copy-before-rebuild: approved
No change; the `man` rows (3, 4, 5, 9, 10, 11) were already tagged and are consistent with the report; row 6 flag-missing, rows 1, 2, 7, 8 `lab`.

## selinux-avc-search-and-dontaudit-visibility: approved
Rows 1 to 6 `man`; card-level `verified: man`. `-DB` and `-B` are the man page's own examples. Note for the writer, not fixed: the Details line says the man example searches "four record types with `-i -ts recent`" while the row uses `-m avc,user_avc -ts recent`; the card never claims they are the same command, so no claim is wrong, but the sentence could name the row's own types.

## slow-user-lookup-nss-order-getent-and-pam-leg: approved
Row 2 `man` (row 3 already `man`); rows 1 stays `unverified` (path argument of `cat`); card stays `verified: unverified`.

## solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver: approved
Rows 1, 3, 5 `man` (rows 2 `lab`, 4 already `man`); card-level `verified: man`. `zypper verify` and `--dry-run` come from `zypper verify`'s own help; `dnf check` description matches the card.

## sssd-read-service-state-domain-status-logs-and-cache-files: approved
Rows 2 to 5 (sssctl) and 8 `man`; card-level `verified: man` (subject tool `sssctl`, all its rows `man`). The Pitfalls line "SLES: package seen" is still true; MC3-R now shows `rpm -qf /usr/sbin/sssctl` giving `sssd-tools` on SLES 15-SP6 BCI, a possible later wording update, not an error.

## support-state-facts-to-record-before-escalation: approved
Row 7 `man`; rows 2, 5, 6, 10, 11, 13, 14 already `man`; rows 1, 3, 4, 8, 9, 12 stay `unverified`.

## systemd-analyze-blame-critical-chain-time-and-verify: approved
Rows 1 to 4 `man`; card-level `verified: man`. `verify <FILE>` is a placeholder row.

## systemd-boot-targets-and-required-versus-wanted-units: approved
No change; row 1 subcommand-missing (unit name read as a subcommand), row 2 flag-missing (`--after`).

## systemd-resolved-read-status-stub-listener-dnsovertls-and-cache: approved
Row 7 `man`; row 5 rejected (section 5); rows 1, 2, 3, 4, 6 stay `unverified`.

## 8. Generated files and validation

- `python3 -B tools/build.py`: 24 skills, 245 references, 13 written, 0 removed (the retagged cards that skills deal).
- `python3 -B tools/export.py`: 216 records written to `deck/index.jsonl`.
- `python3 -B tools/validate.py`: 216 cards, 24 skills: 0 errors, 0 warnings.
- `git diff --stat`: deck/cards 16 files, 51 insertions and 51 deletions; skills (13 reference files) and deck/index.jsonl 14 files, 55 insertions and 55 deletions. `tools/man-check/packages.txt` is the pre-existing approved change.

## Items for the human

- State-change rows are now `man` against the MC3-L expectation (section 2); say so if the policy should be the other way.
- The four rejected rows could be split or reworded by a writer (aa-* family split, `RES_OPTIONS` row, `cat-config` name) to reach `man`.
- The 10 flag-missing rows are tool limits (combined short flags, `rpm` help text); a `tools/check-man` improvement is the way to clear them, not a retag.

Result: 42 rows retagged `man` by the tool, 4 proposed rows kept `unverified`, 9 cards flip to card-level `man`; validate 0 errors.

lane-cost: in=330000 out=24000 (estimate)

STATUS: DONE
cost: in=330000 out=24000 (sum of the lane estimates)

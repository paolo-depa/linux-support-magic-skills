# MC3-R: man-check run for the E11 cards and the sles settlement

Task: lane 3 of run MC-3 (dev/decisions.md entry 24 (g); human 2026-12-22). Role: runner, tier M. Ran `tools/check-man` for the 22 E11 cards of `dev/logs/MC3-L.md` section A and settled the two open sles tools in-image. No card, skill, tool or doc changed; no tag applied; no `packages.txt` row added. Files written: the tool's own `dev/logs/man-check-2026-12-22.json` and `.md`, and this log.

## 1. Scope used, and why

`tools/check-man --help` offers `--cards-dir`, `--topic`, `--out`, `--apply`, `--offline`. There is no card-id flag, and no topic holds exactly the E11 set: `system-log` 8 of 35 E11, `kernel-log` 1 of 37, `packages` 5 of 5, `time-dns-tls` 5 of 5, `support-bundles` 3 of 6. A `--topic` run would either miss cards (5 runs still over-report rows of non-E11 cards) or need five runs.

So the narrowest supported scope is `--cards-dir` over a copy of exactly the 22 E11 cards, keeping the `deck/cards/<topic>/<id>.md` two-level layout `lib.load_cards` globs (`*/*.md`). Tree: `/tmp/opencode/MC3-R/cards/` (5 topic dirs, 22 files). Parse check before the run: 22 cards, 113 Commands rows, plus the 2 `n/a` rows the parser skips, which matches the 115 rows of MC3-L section A.

Install-set guard, computed from the parsed rows before any container start (wanted = tool with no `.man`/`.help`/`.missing` cache entry, mapped through `tools/man-check/packages.txt`, `none` dropped):

| image | packages the run would install | count | inside the approved list (MC3-L C)? |
| - | - | - | - |
| almalinux:10 | audit, audit-rules, bind-utils, chrony, iproute, libselinux-utils, mokutil, openssl, policycoreutils, policycoreutils-python-utils, psmisc, sssd-tools, systemd, util-linux | 14 | yes, subset of the 16 |
| debian:13 | apparmor, apparmor-utils, auditd, bind9-dnsutils, chrony, iproute2, mokutil, policycoreutils, policycoreutils-python-utils, psmisc, selinux-utils, sssd-tools, systemd, systemd-resolved, util-linux-extra | 15 | yes, subset of the 17 |
| registry.suse.com/bci/bci-base:15.6 | apparmor-parser, apparmor-utils, audit, bind-utils, chrony, crypto-policies-scripts, iproute2, mokutil, policycoreutils, policycoreutils-python-utils, psmisc, selinux-tools, systemd, util-linux-systemd, zypper-log | 15 | yes, subset of the 17 |

`almalinux:9` is not started: no E11 row is release-scoped. Images checked with `podman image exists` before the run: almalinux:10, registry.suse.com/bci/bci-base:15.6, debian:13 all present, so no pull could happen; `dev/cache/man-check/_candidates.json` records both optional sles candidates as `pulled`, so `probe_candidates` made no pull either.

Commands:
- dry run: `python3 -B tools/check-man --cards-dir /tmp/opencode/MC3-R/cards --out /tmp/opencode/MC3-R/man-check-dry-2026-12-22`
- real run: `python3 -B tools/check-man --cards-dir /tmp/opencode/MC3-R/cards --out dev/logs/man-check-2026-12-22`

The tool's "dry run" is its default mode (report written, cards untouched); it is not a no-container mode, so the dry run did the container work and the approved installs and filled the cache, and the real run then read that same cache. The two reports hold identical `records` (checked by diff of the JSON record lists), 8.5 s for the real run against 1 m 51 s for the dry run.

## 2. Dry-run summary

`wrote /tmp/opencode/MC3-R/man-check-dry-2026-12-22.json and .md`, `dry run: cards unchanged (use --apply to rewrite tags)`, 1 m 51 s. 113 rows: confirmed 77, flag-missing 10, subcommand-missing 6, not-checkable 5, tool-missing 15; proposed `man` 64, `unverified` 49. Image docs: almalinux:10 man (help-only for journalctl, openssl, resolvectl, sssctl and the coreutils set), debian:13 man, bci-base:15.6 man.

## 3. Real run summary (the dated report)

`check-man: report goes under dev/logs/; it is untracked unless you commit it`, `wrote dev/logs/man-check-2026-12-22.json and dev/logs/man-check-2026-12-22.md`, `dry run: cards unchanged (use --apply to rewrite tags)`, 8.5 s. Same counts as section 2; both files are the tool's own output, unedited.

## 4. Per-card results (22 E11 cards, 113 rows)

`man` and `unverified` are the tool's proposed tags; `lab` counts rows the tool left at their existing `lab` tag. `sm` is subcommand-missing.

| card | rows | confirmed | flag-missing | sm | not-checkable | tool-missing | man | unverified | lab |
| - | - | - | - | - | - | - | - | - | - |
| apparmor-denied-and-allowed-lines-and-complain-mode | 5 | 1 | 0 | 0 | 0 | 4 | 1 | 4 | 0 |
| case-summary-fields-for-a-vendor-escalation | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 4 | 1 | 0 | 3 | 0 | 0 | 1 | 3 | 0 |
| crypto-policy-show-check-and-openssl-handshake-probe | 7 | 2 | 0 | 0 | 0 | 5 | 2 | 5 | 0 |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| evidence-archive-check-size-and-checksum-before-upload | 7 | 6 | 1 | 0 | 0 | 0 | 6 | 1 | 0 |
| failed-unit-triage-is-system-running-and-systemctl-failed | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| fstab-nofail-and-device-timeout-against-emergency-mode | 2 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 3 | 3 | 0 | 0 | 0 | 0 | 2 | 1 | 0 |
| kauditd-backlog-full-stall-and-failure-mode | 3 | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| livepatch-state-sysfs-directory-modules-and-taint | 3 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 3 |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 5 | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 5 |
| package-manager-lock-holder-before-any-delete | 2 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| rpm-database-check-on-a-copy-before-rebuild | 11 | 8 | 3 | 0 | 0 | 0 | 6 | 1 | 4 |
| selinux-avc-search-and-dontaudit-visibility | 6 | 6 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| slow-user-lookup-nss-order-getent-and-pam-leg | 3 | 3 | 0 | 0 | 0 | 0 | 2 | 1 | 0 |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 5 | 5 | 0 | 0 | 0 | 0 | 4 | 0 | 1 |
| sssd-read-service-state-domain-status-logs-and-cache-files | 8 | 3 | 0 | 1 | 0 | 4 | 1 | 7 | 0 |
| support-state-facts-to-record-before-escalation | 14 | 9 | 2 | 0 | 3 | 0 | 8 | 6 | 0 |
| systemd-analyze-blame-critical-chain-time-and-verify | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| systemd-boot-targets-and-required-versus-wanted-units | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 2 | 0 |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 7 | 3 | 1 | 1 | 0 | 2 | 2 | 5 | 0 |
| **total** | **113** | **77** | **10** | **6** | **5** | **15** | **64** | **36** | **13** |

The 37 rows not confirmed are listed row by row in the report's "Rows not confirmed" table; this table adds nothing to it. Observations a reviewer will want and I do not judge:

- The 15 `tool-missing` rows are on one family each, not all three: `aa-status`, `aa-complain`, `aa-enforce` and `update-crypto-policies` are absent on almalinux:10 only (`rhel:none` in the map, no apparmor or crypto-policies package there); `sssctl` rows 2 to 5 and `resolvectl` rows 3 and 4 are absent on sles only.
- `journalctl` on almalinux:10 is documented help-only (no man page cached for it there); its rows still came out confirmed.
- `sssd` row 1 (`systemctl status sssd`) and `systemd-resolved` row 1 (`systemctl status systemd-resolved`) are subcommand-missing because the parser reads the unit name as a `systemctl` subcommand, and `systemd-boot` row 1 (`systemctl list-dependencies local-fs.target`) the same way.
- `chrony` rows 1 to 3 are subcommand-missing (`chronyc tracking`, `sources`, `makestep`: the subcommand's own `--help` is not cached), row 4 (`hwclock`) is confirmed.
- `du -sh` (evidence row 1) and `ss -lntu` (systemd-resolved row 6) are flag-missing on the combined token; `rpm -qa` and `rpm -qi` are flag-missing on rhel and sles (the images' rpm shows them in help text only on debian).

## 5. Settlement of the two open sles tools (read-only queries after the approved candidate installs)

Both in `registry.suse.com/bci/bci-base:15.6`, `NAME="SLES"`, `VERSION="15-SP6"`.

### sssctl: settled, the package is `sssd-tools`

```
== install candidate sssd-tools ==
zypper --non-interactive install -y sssd-tools   (36 packages, sssd-2.9.3 pulled as a dependency)
== sssd-tools installed versions ==
sssd-tools-2.9.3-150600.3.28.1.x86_64
sssd-2.9.3-150600.3.28.1.x86_64
== rpm -qf /usr/sbin/sssctl ==
sssd-tools-2.9.3-150600.3.28.1.x86_64
rc=0
```

`/usr/sbin/sssctl` exists and is owned by `sssd-tools`; no second step with the candidate `sssd` was needed. Note for the deployment: `sssd-tools` also installs `sssd` and its module packages in this image.

### resolvectl: not settled

```
== baseline: rpm -qf /usr/bin/resolvectl ==
error: file /usr/bin/resolvectl: No such file or directory
rc=1
== after installing systemd (the approved package) ==
error: file /usr/bin/resolvectl: No such file or directory
rc=1
== systemd-network from the image's default repositories ==
zypper search --details systemd-network -> No matching items found.
zypper install -y systemd-network -> Package 'systemd-network' not found.
command -v resolvectl -> resolvectl: absent
```

Correction to the dispatch premise: `systemd` is **not** installed in the plain `bci-base:15.6` image (`rpm -q systemd` -> `package systemd is not installed`; only `filesystem` is there), so systemd was installed from the approved list first and the query repeated. The binary is absent afterwards, and `systemd-network` is not offered by the image's configured repositories (it would need an extra repository, which I did not add). Result: `resolvectl` stays `sles:none`; an sles proxy has no resolvectl to check.

## 6. Follow-up mini-proposal - for human approval, not applied

`tools/man-check/packages.txt` already carries (from MC3-F):

```
sssctl rhel:sssd-tools sles:none debian:sssd-tools
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/sssctl in sssd-tools.
# sles: none - SCC lists sssd and sssd-tools in the SLE 15.6 Basesystem Module but no read source shows which one carries /usr/sbin/sssctl, and Leap 15.6 has no sssd package to read.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/sssctl in sssd-tools.
```

Proposed replacement, evidence being the `rpm -qf` run above in the SLE 15.6 BCI image (`registry.suse.com/bci/bci-base:15.6`, `VERSION="15-SP6"`, `rpm -qf /usr/sbin/sssctl` -> `sssd-tools-2.9.3-150600.3.28.1.x86_64`):

```
sssctl rhel:sssd-tools sles:sssd-tools debian:sssd-tools
# sles: rpm -qf /usr/sbin/sssctl in registry.suse.com/bci/bci-base:15.6 (SLES 15-SP6) prints sssd-tools-2.9.3-150600.3.28.1.x86_64 after installing sssd-tools from the image's default repositories.
```

The same edit settles 4 more rows (sssd card rows 2 to 5) on sles at the next run. The `resolvectl` row is left as it is: section 5 shows no package in the image's repositories carries the binary, so `sles:none` stands and the row keeps a family difference a reviewer may split.

## Notes for the reviewer

- Evidence only: I applied no tag and changed no card. Every proposed tag in section 4 comes from the tool, not from me.
- Scope: the run covers exactly the 22 cards, so the report's 113 rows are the whole E11 set and nothing else.
- `man` for a row needs the tool and flags documented; the tool's own limits in the report (proxy images, minor-version drift, flag presence is not behavior) still apply.
- The install sets actually used (section 1) are subsets of the approved lists; nothing outside them was installed, and the only in-image installs beyond the run were the two settlement candidates in section 5.
- 13 rows keep their `lab` tag; the tool never lowers a `lab` row.

STATUS: DONE
cost: in=96000 out=7200 (estimate)

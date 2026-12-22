# S-1a: cards systemd-resolved (D18) + SSSD from the S-0 survey

Note: the task named `dev/logs/S-1.md`, but that id is taken (S-1: SEL card risk to disruptive, tracked). This file uses `S-1a.md`; `S-1b.md` is left for the concurrent case-summary lane (S1b). Facts come only from `dev/logs/S-0.md`; no network, no deck file of another lane touched.

## Changes

Card 1: `systemd-resolved-read-status-stub-listener-dnsovertls-and-cache`
- Topic `time-dns-tls`, type `howto`, `families: [all]`, `releases: [all]`, `tool: resolvectl`, `artifacts: [live]`, `risk: read-only`, `verified: unverified`.
- 694 tokens, 7 command rows, all `unverified` (no `man`, no `lab`; nothing was checked on a host with resolved).
- Rows used: RES-1 (what it is), RES-2 (D-Bus, Varlink, `nss-resolve`), RES-3 and RES-4 (stub addresses, the 250 page boundary), RES-6 and RES-10 (resolv.conf modes and the five `resolv.conf mode` words), RES-9 (`Protocols` notation), RES-11 (the three `DNSOverTLS` cases), RES-13 (cache defaults), RES-16 (per-release read subcommands), RES-8 (field-name colon difference), RES-19 (`Using degraded feature set`), RES-17 (`ndots`, `$RES_OPTIONS`), RES-20 (`SIGUSR1`), RES-21, RES-22 (cat-config, is-active).
- Not-verifiable rows: RES-26 (no default per family) and RES-27 (no sample output) stay out; the only trace is the Pitfall "Package and shipped default per family not checked". RES-12 is handled the same way (no default claimed).
- Dropped for size, no claim kept: RES-5 (`DNSStubListener=`, a configuration change, out of scope), RES-14 (cache-size options, latest page only; the card states no cache size), RES-15 (`statistics` block names), RES-23 to RES-25 (per-family package facts; compressed into the package Pitfall, no default stated).

Card 2: `sssd-read-service-state-domain-status-logs-and-cache-files`
- Topic `system-log`, type `howto`, `families: [all]`, `releases: [all]`, `tool: sssctl`, `artifacts: [live, log]`, `risk: read-only`, `verified: unverified`.
- 685 tokens, 8 command rows, all `unverified`.
- Rows used: SSSD-1 (what it sits behind), SSSD-5 (root), SSSD-17 (check order), SSSD-6 (`Online status`, `Active servers:`, `--start`), SSSD-7 (`Cache entry expiration time`, `Expired`), SSSD-9 (cache paths), SSSD-10 (log path), SSSD-11 (unit name for `systemctl status`), SSSD-13 (two documented defaults), SSSD-14 (config paths), SSSD-4 (`cache-upgrade` boundary, `config-check` build flag), SSSD-12 (`debug_level` in `[sssd]`), SSSD-16 (the 2.10.1 boundary and the Debian/Ubuntu-only path proof), SSSD-8 (never remove a cache offline logins rely on).
- Not-verifiable rows: SSSD-15 (no `config-check` output text is claimed), SSSD-18 (no "not running" message, no sample output, no object threshold), SSSD-19 (no RHEL/SLES doc; the card says only the package is confirmed for those two families).
- Dropped for size, no claim kept: SSSD-3 (the full subcommand table; only the eight rows and two Pitfall names survive), SSSD-16's version numbers per distro.

## Size against the 560 target
Both cards exceed the survey's 560 writer target (694 and 685) and stay under the 700 error limit with 6 and 15 tokens of room. Arithmetic: the front matter costs 548 and 497 characters, the 7-row and 8-row tables 440 and 457; that is about 290 tokens before any prose, so the remaining 270 tokens could not carry 4 to 5 fact lines, 5 pitfalls and 4 to 5 links without dropping plan content. The four existing `time-dns-tls` cards measure 636 to 655 tokens and the `system-log` cards 590 to 641, so both new cards sit in the same band. `dev/card-spec.md` says "split instead of trimming meaning". Flagged for the H reviewer; if a shorter card is required, the cut candidates are the cache line and the `ss -lntu` row.

## Checks
- `python3 -B tools/build.py`: `24 skills, 245 references: 0 written, 0 removed` (no skill deals the new cards yet).
- `python3 -B tools/export.py`: `wrote 216 records to deck/index.jsonl` (index only; no `dist/` change).
- `python3 -B tools/room` on both cards: `694 -134 -94 6` and `685 -125 -85 15`, `files 2 over 0`.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `216 cards, 24 skills: 0 errors, 0 warnings`.
- No `__pycache__` or `.pyc` written (all runs with `python3 -B`).

STATUS: DONE
cost: in=95k out=9k (estimate)

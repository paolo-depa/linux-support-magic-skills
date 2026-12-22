# S-2b: card case-summary (D21) from the S-0 survey

Lane id note: `dev/logs/S-2.md` was already taken (an unrelated verdict log, "fresh review of S1"); this lane used `S-2b.md`.

## Changes
- Card `case-summary-fields-for-a-vendor-escalation` (the S-0 planned id; checked free by `ls` and by no `deck/index.jsonl` entry), topic `support-bundles`, type `howto`, no `tool:` key, `families: [all]`, `releases: [all]`, `artifacts: [log, live]`, `risk: read-only`, `verified: unverified`, `updated: 2026-12-22`, one source (the SUSE handbook page of CASE-1). 560 tokens by `tools/room`; index body measure 476.
- Method content, in the order the survey plan gave: Summary; Details with the SUSE four questions (CASE-1, named as SUSE wording), the field order 1 What (CASE-1, CASE-6, link only to CASE-12), 2 When (CASE-4, CASE-8, CASE-11), 3 first error against cascade and gaps (CASE-7, CASE-9), 4 ruled-out causes and what was collected (CASE-12, CASE-13), then two interpretation lines: clock jump (CASE-11) and quoted line is data (CASE-10).
- Commands: 4 `all` rows, all `unverified` (no `man`, no `lab`): `journalctl --list-boots`, `journalctl -b <BOOT_ID> -o short-iso --utc`, `timedatectl`, `uname -r` (CASE-4, CASE-5, CASE-6). `<BOOT_ID>` defined where first used. No `CONFIRM WITH HUMAN` line; no state-changing row.
- Related (5, all existing ids): `log-first-error-versus-cascade`, `log-boot-ids-and-merging-timelines`, `log-clock-jumps-and-time-source`, `support-state-facts-to-record-before-escalation`, `evidence-archive-check-size-and-checksum-before-upload`. No card id named inline outside Related.
- Not-verifiable rows and how they were handled - CASE-3 (no Red Hat or Canonical page): the card states no vendor requirement beyond SUSE's four questions; the Pitfalls say what those vendors require and any size limit is `not checked`. CASE-14 (the field list is practice, not a vendor rule): stated as "practice, not a rule", no sentence says a vendor requires a field. CASE-15 (no numeric rule for "recent" or line counts): no number is given; the Pitfalls say no numeric threshold exists. CASE-2 not quoted and its URL not listed: the four-questions line rests on CASE-1 alone, so the second SUSE URL was dropped from `sources`.
- Dropped from the plan under the 560 budget: the two optional bundle-card Related lines (`sosreport-...`, `supportconfig-...`); the plan allows this cut before cutting a Details point.

## Checks
- `python3 -B tools/build.py`: `24 skills, 245 references: 0 written, 0 removed` (the card is not dealt to a skill; that is the orchestrator's step).
- `python3 -B tools/export.py`: `wrote 216 records to deck/index.jsonl`. Concurrent-lane note: 216 = 213 cards before this batch + the S1a lane's two cards (`systemd-resolved-...`, `sssd-...`) + this card; the shared index therefore covers both lanes, as expected.
- `python3 -B tools/room` on the card: `560 0 40 140`, i.e. 560 tokens, within the 120 to 700 limit and at the 560 writer target.
- `python3 -B tools/validate.py | tail -2`: `216 cards, 24 skills: 1 errors, 0 warnings`. The single ERROR is `deck/cards/system-log/sssd-read-service-state-domain-status-logs-and-cache-files.md: ~725 tokens exceeds the hard limit 700`, which belongs to the concurrent S1a lane and is not this card; no error or warning names `case-summary-fields-for-a-vendor-escalation`. (A card-tree-only `--cards-dir` run was tried first and cannot resolve Related ids in a separate tree, so it was discarded as evidence.)
- Temporary files: none kept (`/tmp/opencode/cards-s2b`, the validation copy, removed); no `__pycache__` (`-B` throughout).

STATUS: DONE
cost: in=60000 out=9000 (estimate)

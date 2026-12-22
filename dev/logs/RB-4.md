# RB-4: entry 24 triage (E11 open items)

Read-only triage of entry 24 of `dev/decisions.md` ("Open items after E11", Status `open`, eleven lettered items). Date 2026-12-22. No network, no git write, no edit but this log. The tree is not clean (other lanes edit `deck/eval/logs/**/expect.json`, `tools/check-kmsg`, `tools/levelc`, `tools/test_levelc.py` and the levelc-2026-12-22 artifacts); none of those was touched. `HEAD` equals `origin/main` (`2dc8492`, 0 commits ahead).

Key finding first: entry 25 (answered 2026-12-03, archived in `dev/decisions-archive.md`) already answers items (a) to (i) "as written there; entry 24 itself is unchanged". Entry 24 was therefore never re-stated, and its Status `open` is stale. Entry 25 says: a one-line wording fix of the faillock card; the review policy is the two-step check from E12 on; `stuck-process-debugging` stays separate; a new `artifacts` value `live` (ADR 0010); `live-system` keeps its meaning, topics `packages` and `time-dns-tls` (ADR 0011); the case-summary card, the `systemd-resolved` card and the SSSD content stay postponed; one exact man-check fetch list after the E12 survey; real-machine runs after all epics; the 15 placeholder cards are fixed now; push after the batch. Each item below was re-checked against the current tree, not taken from that text.

Baseline checks: `python3 -B tools/validate.py` gives `213 cards, 24 skills: 0 errors, 0 warnings`; `python3 -B tools/test_validate.py` gives `Ran 87 tests ... OK`.

## Items

### (a) faillock card `CONFIRM WITH HUMAN` line: FIXED (by the decision's own wording)

- Card `deck/cards/system-log/log-pam-sudo-and-faillock-lines.md`: `risk: read-only`; Commands table holds two read rows (`faillock --user <NAME>`, `journalctl -t <IDENT> ...`); Pitfalls line 1 reads "`faillock --reset` clears failure records: a state change; a human must confirm before it is run."
- History: commit `db99c56` (WF-L, 2026-12-03) changed the old Pitfalls bullet ("a state change, not a reading step") to the present one; `dev/logs/WF-L.md` Part B and an `dev/AUDIT.md` row record it (card ~697 tokens, under 700). Entry 25 says "a one-line wording fix", not a CONFIRM line.
- There is no literal `CONFIRM WITH HUMAN` line and none is wanted. `faillock --reset` is not a command row, so the validator warning ("a state-changing command with no CONFIRM line above it", `dev/card-spec.md` line 84) cannot fire; a CONFIRM line would force `risk:` to at least `intrusive` (`tools/validate.py` line 359, `dev/card-spec.md` line 83) and the card has no room for it (697 of 700 tokens). The skill `access-control-forensics` rule also forbids changing faillock state (AUDIT row for T076-e11, lane R4).
- Fix needed: none. Recommendation: close as answered.

### (b) `live-system`: topic ADR or wording change: FIXED (answered, ADR 0011)

- `dev/adr/0009-performance-and-live-system-topics.md` (accepted 2026-12-02) is the topic ADR that created `live-system`. `dev/adr/0011-topics-packages-and-time-dns-tls.md` (accepted, human decision 2026-12-03) decision 3: "`live-system` keeps its original meaning and wording: live /proc state and stuck-process evidence", decision 7: recall tolerance 0.02 on `live-system`; nine cards moved to `packages` (5 now) and `time-dns-tls` (4 now).
- Wording is unchanged in `dev/card-spec.md` line 19 and `tools/_lib.py` line 21 (topic list). `live-system` holds 16 cards today.
- Observation, not a defect: five of the 16 (btrfs x2, multipath, NFS mount options, rp_filter, NVMe-oF paths) are live storage and network reads that the wording covers only loosely; the human accepted that stretch (E11-S0 decision table; ADR 0011 rejects rewording).
- Fix needed: none. Recommendation: close as answered by ADR 0011.

### (c) postponed cards D18 (`systemd-resolved`), D21 (case summary) and the SSSD content: STILL OPEN, a human decision (not a fetch)

- Still postponed: no card mentions `systemd-resolved` or `resolvectl` as a subject (grep over `deck/cards`: none), no SSSD card exists (the only SSSD text is `slow-user-lookup-nss-order-getent-and-pam-leg` line 30: "SSSD database, cache and timeouts are `not checked`"), no case-summary card. `dev/skill-map.md` line 84 still says "SSSD database and cache content postponed by the gate (T121 C10, not checked)".
- The fetch half is stale. The E11 fetch lists (twelve items: T120, T121, T122 and T123, three each, all "NOT APPROVED", found only in git history at `99c49e9^:dev/e11-fact-survey.md`, because the survey was deleted in N1-B) were never approved; the SSSD pages are T121 item 1 and the resolved pages T123 item 1. Since N1 (2026-12-04, entry 36) a worker may read public pages over HTTPS without storing them, with the fact tagged `unverified` and the claim row quote `none` (`dev/worker-brief.md` section 1). So an approved fetch is no longer needed to write an `unverified` card; the E3 fetch list (entry 3) and per-family stored pages remain the human's.
- D21's survey row (VE-13) was removed with the card (`dev/logs/E11-S0.md` item 7), and the survey is gone; a case-summary card would start from a new survey.
- What it takes if wanted: one H survey lane per card (network reading, `unverified` rows only), one M writer lane per card, the two-step review, then the usual build, export and validate. All inside the existing structure; no authority-list item changes (a new card is not a skill-set or schema change).
- Why it still needs the human: the gate decision of 2026-12-02 postponed them on purpose, and the items have no owner in `dev/backlog/INDEX.md` (grep for D18, D21, SSSD finds only decision text and skill-map).
- Recommendation: do not write them unprompted; record them as parked, not as open. See human question 1.

### (d) the 15 placeholder-defined-lint cards (decision 16): FIXED

- The lint is `check_placeholders` (`tools/validate.py` lines 91 to 139, message "placeholder <NAME> is used before it is defined"); tests in `tools/test_validate.py` lines 220 to 240 pass.
- Count today: `python3 -B tools/validate.py 2>&1 | grep -ci placeholder` is 0; the whole run has 0 warnings (it had 15 flagged cards, 26 placeholders, per decision 16).
- Fix history: commit `db99c56` (WF-L, 2026-12-03) touched the 15 cards (asan, coredumpctl, gdb threads, strace, valgrind, journald-corrupt, audit-record, boot-ids, previous-boot and four more; log `dev/logs/WF-L.md` Part A: "all three placeholder warnings gone", cards 693 to 698 tokens). Entry 25 records "fixed now".
- Fix needed: none. Recommendation: close as fixed.

### (e) review policy (T079) and G5 decision 4: FIXED (answered), one stale doc line

- Review policy: entry 25 set the two-step check (cheap runner, strongest-tier judge) for new cards from E12 on; it is written in `dev/backlog/PROTOCOL.md` line 56 and was amended twice: D1 (entry 33, 2026-12-04, the runner runs only claims with a runnable command) and entry 38 (b) (the runner step is optional from N4, only for cards with many runnable rows that read host state). The pilot gate T079 itself produced `dev/pilot-report.md`.
- G5 decision 4: `stuck-process-debugging` stays separate from `kernel-hang-analysis` (entry 25; `dev/skill-map.md` section 0 point 4 and section 4 row 2). The trigger "decide again when T106 lands" has now fired: T106 landed (9 cards dealt, skill built and reviewed in T111 and T076-e10). Union of the two hands is 16 cards, 10,114 tokens (computed from `skills/*/references/` and the index `tokens` field), exactly at the 16-card hand ceiling of `dev/skill-map.md` line 15, so the merge threshold named in row 2 ("about 16") is reached but not exceeded; three cards are shared. The human decided "keep separate", so no merge.
- Stale text: `dev/skill-map.md` lines 10, 171 and 193 still say "decide again when T106 lands". A doc-only lane can mark it resolved (union 16 cards, keep separate, human 2026-12-03). `dev/skill-map.md` is a hand-written dev page, not generated.
- Recommendation: close as answered; fold the three skill-map lines into any later docs lane (no human decision).

### (f) `artifacts` value for live tools: FIXED (ADR 0010)

- `dev/adr/0010-artifact-value-live.md`: `status: accepted`, approved 2026-12-03. Implemented: `"live"` in `ARTIFACTS` (`tools/_lib.py` line 28), the `artifacts` row of `dev/card-spec.md` line 40, test `test_artifact_live_accepted` (`tools/test_validate.py` line 206); commit `9cb6ee4` (WF-S, 2026-12-03).
- The old cards were relabelled in N1 (entry 36: 37 cards, review N1-RA approved); 90 cards carry `artifacts: [... live ...]` today; one card in `live-system`, `performance`, `packages` and `time-dns-tls` still has `kernel-log`.
- Fix needed: none. Recommendation: close as fixed.

### (g) man-check cache fetch list: ANSWERED by D4 and run in N5; one E11-specific remainder is OPEN but optional

- D4 (entry 29): the list was approved at the N5 gate and run on 2026-12-14 (N5-F, whole deck, 721 rows: confirmed 160, flag-missing 19, not-checkable 167, tool-missing 375; report `dev/logs/man-check-2026-12-14.md`). Entry 40 and the D4 line in entry 29 record it. So the item as written ("the man-check cache fetch list", proposed NOT APPROVED in entries 26 and 28) is settled. The human approved "install list as listed; all 12 `packages.txt` rows" for the N5 run; E4 tools were the scope.
- Remainder: the tools that E10 to E13 cards use are mostly not in `tools/man-check/packages.txt` (it has 12 data rows; no `ausearch`, `auditctl`, `semodule`, `aa-status`, `aa-complain`, `aa-enforce`, `update-crypto-policies`, `chronyc`, `openssl`, `sos`, `supportconfig`, `resolvectl`, `systemctl` and so on). The 2026-12-14 JSON shows 32 tool-missing rows from these tools alone, in ten E11-era cards (crypto-policy 7, apparmor 4, sosreport 4, supportconfig 4, chrony 3, kauditd 3, selinux 3, log-audit-record-fields 2, log-auth-lines-are-data 1, log-clock-jumps-and-time-source 1), and 104 distinct missing tools deck-wide (journalctl 69 rows, systemctl 16, sar 16, smartctl 9 and so on). All stay `unverified`; none is wrong, they are just unchecked against a man page.
- Two things make this a new decision, not leftover E11 work: a new package list needs a new human approval (N5 approved only its own list), and some tools cannot come from a base image (`journalctl` and `systemctl` need a systemd image, `supportconfig` is SUSE-only, `update-crypto-policies` is RHEL-only).
- What it takes: an H read-only lane that proposes the exact install list per image (tool, package, family, source of the package name), human approval, then a networked run of `tools/check-man` and a retag lane with the review gate. Gains: at most the 32 E11-tool rows (and more deck-wide) can move from `unverified` to `man`.
- Recommendation: close (g) as answered by D4/N5; carry the remainder as one optional later epic only if the human wants more `man` tags. See human question 2.

### (h) lab runs: ANSWERED (ADR 0014), partly done; nothing is waiting on this item

- `tools/lab` exists; `dev/lab.md`, `dev/lab-sheet.md`, `dev/lab/scenarios/` (3 topic folders, 19 scenario files), `dev/lab/results/` (573 files). Entry 7 is answered (ADR 0014, 2026-12-05): lab runs are done by the lab tool in VMs; a person's hand-recorded run stays possible.
- What ran: LB4 trial (2026-12-11), then the core-fixture epic N16 to N19 (2026-12-15: 95 of 96 row-runs pass, 18 rows tagged `lab`, 48 run ids); latest commit touching the results is `2e5b652` (SK-0, 2026-12-21, orphan results). 16 cards carry `lab` rows today (process-core, binary-analysis, packages).
- What did not run: of the 13 cards of `dev/lab-sheet.md`, 2 are tagged (`core-dump-gates-rlimit-and-core-pattern`, `core-file-not-written-checklist`); 11 are not (kdump x2, nvme, pcie-aer, block-io, iommu, hung-task decode, nfs-hang, crash x2, gdb-core-missing-libraries). `dev/lab.md` section 12 defers `crash>` and `gdb>` rows and the injected-fixture rows (decided 2026-12-05: `apply` skips them). Anything further needs a new epic plan approved by the human (ADR 0014 gate), so it is not an open item of entry 24.
- Side note: entry 7 still sits in the "Open now" list with a Status that says answered 2026-12-05; its bullet looks stale (same for entry 6, answered 2026-12-16 by ADR 0015). Not in this triage's scope; a later lane can delete both bullets.
- Recommendation: close as answered by entry 7 and ADR 0014; the lab-sheet remainder is a future epic.

### (i) push: MOOT / DONE

- The E11-era push is done: entry 12 (three pushes by 2026-12-04, 7ffa153 to 5981ac6) and the second push in entry 35 (33d286a to c229f3d); entry 25's "push after this batch" is spent. Today `git rev-list --count origin/main..HEAD` is 0 and `origin/main` is `2dc8492`.
- The per-batch push now in force is recorded only as push-fact lines at the end of lane logs ("Push done 2026-12-22 at the human's request", RB-1 to RB-3); `dev/backlog/PROTOCOL.md` ("Push only on a human's request") and `AGENTS.md` ("Push only on a human's request") still read literally true, since each push is requested. No edit is needed or proposed.
- Recommendation: close as done.

### (j) workers deleted git-ignored `tools/__pycache__`: FIXED as a lesson (rule in place); optional one-line hardening

- The rule exists since WF-1 (commit `7ad23ef`, 2026-12-03): `dev/worker-brief.md` section 2 ("Never delete a git-ignored folder such as `tools/__pycache__` ..."), `dev/backlog/templates/editor.md` rule 6, `check.md` rule 7 (and `check.md` rule 2 requires `PYTHONDONTWRITEBYTECODE=1`). Every template names the brief.
- One recurrence after that: `dev/logs/N1-handoff-1.md` (2026-12-04) "a helper removed the git-ignored tools/__pycache__". Since then 20+ logs state "no `__pycache__` created (`-B`)" and none records another deletion (grep of `dev/logs/` for removed/deleted pycache: only N1-handoff-1). `tools/__pycache__` does not exist today; `git status --ignored` shows no pycache anywhere.
- Code-side guard already present: tests `test_lib`, `test_room`, `test_state`, `test_task` assert that the tools write no bytecode; `.gitignore` lists `__pycache__/` and `*.pyc`. The harm of a deletion is nil (git-ignored, regenerated); the real risk is a worker deleting something that matters under the same wording, which the brief already forbids.
- Minimal fix if one is wanted: one line in `dev/worker-brief.md` section 2, "Run every python command with `-B` (or `PYTHONDONTWRITEBYTECODE=1`) so no `__pycache__` appears; then there is nothing to clean". A hook is not worth it: no tool sees worker deletions, and `tools/lanecheck` checks logs, not the tree.
- Recommendation: close as a lesson (rule in force since WF-1, no recurrence since 2026-12-04). Add the one `-B` line only in the next docs lane that touches `dev/worker-brief.md`; no separate lane.

### (k) `tools/taskcommit` merge-audit drops a lane's first card heading when the lane file has no carrier H1: STILL OPEN and reproducible

- Code: `audit_body` (`tools/taskcommit` lines 545 to 558) takes `first = next(i for i, line in enumerate(lines) if line.strip())` and returns `lines[first + 1:]` unconditionally. Unlike `log_body` (line 516 to 517: "the first non-blank line must be an H1", a `Refusal`), it never checks that the dropped line is an H1. Its docstring says "drop the carrier H1"; `dev/taskcommit.md` line 73 says "without its first non-blank line (the carrier H1)".
- Reproduced without writing anything (import of `tools/taskcommit` with bytecode off, calling `audit_body` on two texts):
  - `"## card-one\n\n| a | b |\n| - | - |\n| x | y |\n"` returns `'| a | b |\n| - | - |\n| x | y |'`: the card heading is gone, the rows fall under the previous heading; no warning or error.
  - `"# Carrier\n\n## card-one\n\n| a | b |\n..."` returns `'## card-one\n\n| a | b |...'`: correct.
- Tests: `tools/test_taskcommit.py` lines 497 to 545 always give the lane an H1 (`# T6 carrier`, `# C`), so the gap is untested.
- Residue in `dev/AUDIT.md`: none found. Lane R4 and lane R5 of the T076-e11 block (lines 1220 to 1265) together hold all five E11 skill headings (R4: systemd-investigation, access-control-forensics, vendor-escalation-package; R5: package-and-livepatch-forensics, time-dns-tls). The R5 first heading is followed by a blank line the other headings do not have, consistent with a by-hand repair (not proven). No AUDIT edit is proposed (the block is an unchanged-prefix guarantee of `merge-audit`).
- Minimal fix (a tools/ lane, protected: `allow-protected: tools/taskcommit` and `tools/test_taskcommit.py`, named in the approved plan, strongest-tier review verdict before the merge commit, one task id):
  1. `tools/taskcommit`, `audit_body`: after the empty-file check add `if not lines[first].startswith("# "): raise Refusal(f"{lane.raw}: the first non-blank line must be an H1")`, the same text and test as `log_body`. Fails closed, so a card heading can never be dropped by mistake; a different carrier (a `##` lane title) is also caught.
  2. `tools/test_taskcommit.py`: one case next to the table-check tests: a lane `"## card\n\n| a | b |\n| - | - |\n| 1 | 2 |\n"` makes `--apply` exit 1, stderr names the lane file and "must be an H1", `dev/AUDIT.md` bytes and `HEAD` unchanged.
  3. `dev/taskcommit.md` line 73 (and acceptance line 95): add "a lane whose first non-blank line is not an H1 is refused".
- Rejected: drop the line only when it starts with `# ` and keep it otherwise. It would silently pass a carrier written as `## Lane R5` into the audit and hide the operator's mistake.
- Risk of the fix: no in-flight merge-audit lane files exist (both applied audit lanes are gone; the re-run path "the lane files are gone; already applied" is untouched); all existing tests use an H1.
- Recommendation: fix it, in the next approved tooling plan that already names a `tools/` edit; it is small (about 3 lines of code, one test, 2 doc lines). Not urgent: the failure mode is one lost heading in a human-read table and every audit lane so far has carried an H1 or was repaired. It needs the human's approval of the `tools/` edit (protected path), see human question 3.

### Summary table

| Item | State | Closes by |
| - | - | - |
| (a) faillock CONFIRM | fixed (wording per decision) | status wording |
| (b) live-system | fixed (ADR 0011) | status wording |
| (c) D18, D21, SSSD | open, human choice | question 1 |
| (d) 15 placeholder cards | fixed | status wording |
| (e) review policy, G5-4 | fixed (answered); stale skill-map lines | status wording; docs lane optional |
| (f) artifacts `live` | fixed (ADR 0010) | status wording |
| (g) man-check list | answered by D4/N5; E11-tool remainder optional | question 2 |
| (h) lab runs | answered (ADR 0014); remainder is a future epic | status wording |
| (i) push | done | status wording |
| (j) pycache | fixed as a lesson | status wording |
| (k) merge-audit heading | open, tools/ lane | question 3 |

## Human questions (if any)

1. The postponed content (D18 `systemd-resolved` card, D21 case-summary card, SSSD content): what now?
   - Option A (recommended): park them. Close item (c) as "postponed on purpose, no owner, reopened only by a human request"; the blocker is no longer a fetch approval because workers may read pages under the network rule (rows `unverified`).
   - Option B: schedule them as a small epic (survey H, writers M, two-step review): one SSSD card, one `systemd-resolved` card, and for D21 a new survey first. Each would be `unverified`-only until a lab or man check exists.
   - Option C: drop them for good (record "not wanted").
   - Recommendation A: no user need is logged, three of the four fact sources (SSSD, resolved, a case template) are not available as local text, and a card written from memory-free `unverified` reading adds weakly checked content.
2. The E11-era tools (audit, SELinux, AppArmor, chrony, crypto-policies, OpenSSL, sos, supportconfig, resolvectl) are not in the man-check package list, so about 32 rows (10 cards) stay `unverified`; extend the list?
   - Option A (recommended): close (g) as answered by D4/N5; do nothing now. A new list is proposed only when the human wants another retag wave.
   - Option B: approve an H read-only lane that proposes the exact per-image install list (tool, package per family, source of each package name) for a later networked `tools/check-man` run; the run and the retag then need their own approvals.
   - Recommendation A: the rows are not wrong, the gain is a tag, and the image work (pulls, installs) has to be approved again.
3. Fix the `tools/taskcommit` merge-audit lane check (item (k))? It is a `tools/` edit (protected path, `allow-protected`, strongest-tier review).
   - Option A (recommended): yes, fold it into the next tooling plan that already names a `tools/` edit (three lines, one test, two doc lines as above).
   - Option B: leave it as a known trap and add one sentence to `dev/taskcommit.md` ("an audit lane file must start with a carrier H1; otherwise its first line is dropped"), no `tools/` edit.
   - Recommendation A: the refusal is the same rule `merge-logs` already has, so it is a consistency fix that makes the silent failure loud.

No question touches an authority-list item of `AGENTS.md` (supported releases, license, schema and tags, top-level folders, personas, skill set, card IDs). Questions 1 and 2 are scope choices; question 3 is the `tools/` approval.

## Closing wording

Two ways, depending on the answers.

### A. Close the resolvable subset now (no human answer needed)

For a later lane, in `dev/decisions.md`, replace the entry 24 "Options and status" list and Status with:

```
    - Options and status: re-checked 2026-12-22 (RB-4); (a) to (i) were answered by entry 25 (2026-12-03), and each is verified in the tree:
      - (a) faillock card: fixed 2026-12-03 (WF-L, commit db99c56): the Pitfalls line now says a human must confirm `faillock --reset`; no CONFIRM line is needed (it is not a command row; the card stays read-only);
      - (b) `live-system`: answered, ADR 0011 keeps its wording (nine cards moved to `packages` and `time-dns-tls`);
      - (c) postponed cards D18, D21 and the SSSD content: still postponed, open (human choice, see RB-4 question 1);
      - (d) the 15 placeholder-defined-lint cards: fixed 2026-12-03 (WF-L); validate reports 0 placeholder warnings;
      - (e) review policy and G5 decision 4: answered; the two-step check is in PROTOCOL.md (amended by entries 33 and 38 (b)), `stuck-process-debugging` stays separate (union 16 cards, three shared);
      - (f) `artifacts` value for live tools: fixed, ADR 0010 (`live`, 90 cards use it);
      - (g) man-check cache list: answered, D4 approved and run in N5 (2026-12-14); the tools of the E11 cards are not in `packages.txt` (32 rows stay `unverified`), optional, see RB-4 question 2;
      - (h) lab runs: answered by entry 7 and ADR 0014; tools/lab ran the core-fixture epic (N16 to N19, 18 rows `lab`); the other 11 cards of dev/lab-sheet.md need a new approved epic;
      - (i) push: done (E11 pushes in entries 12 and 35; HEAD equals origin/main on 2026-12-22);
      - (j) tools/__pycache__ deleted by workers: closed as a lesson; the rule is in dev/worker-brief.md section 2 since WF-1, one recurrence on 2026-12-04, none since;
      - (k) taskcommit merge-audit drops a first card heading when the lane has no carrier H1: open, reproduced in RB-4; fix is a refusal in `audit_body` (tools/taskcommit) plus a test, needs the human's tools/ approval (RB-4 question 3).
    - Recommendation: close (c), (g) and (k) as in RB-4 (park the postponed cards; no new man-check list now; fix (k) in the next tooling plan).
    - Status: partly answered 2026-12-22 (RB-4): (a), (b), (d), (e), (f), (h), (i) and (j) closed; (c), (g) and (k) stay open; see dev/logs/RB-4.md.
```

And replace the "Open now" bullet `- entry 24: Open items after E11.` with:

```
- entry 24 (c), (g), (k): the postponed cards D18, D21 and SSSD (a human choice); the optional man-check list for the E11 tools; the taskcommit merge-audit heading drop (a tools/ lane); the rest closed in RB-4.
```

### B. Close the whole entry (if the human answers the three questions as recommended)

Replace the Status line with:

```
    - Status: answered 2026-12-22 (RB-4): (a), (b), (d), (e), (f), (h), (i) and (j) verified closed in the tree; (c) parked by the human (D18, D21 and the SSSD content stay postponed, no owner); (g) closed as answered by D4 (N5), no new list now; (k) scheduled as a `tools/taskcommit` refusal plus test in the next tooling plan (human approval of the tools/ edit). No card change; see dev/logs/RB-4.md.
```

Then delete the `- entry 24: ...` bullet from "Open now" and, if (k) is scheduled, add one line `- entry 24 (k): taskcommit merge-audit H1 check, waiting for a tooling plan.` Answer B1 for (k) option B (documentation only): replace the (k) clause with "documented in dev/taskcommit.md; no tool change".

### Lane notes for the apply lane

- Doc-only edits under `dev/` (decisions.md, optionally skill-map.md lines 10, 171, 193 and worker-brief.md section 2): no `allow-protected`, validate unaffected.
- Commit with the task id first, for example `RB-4: triage and status of decisions entry 24`.
- The `tools/` fix for (k) is a separate lane with `allow-protected` and a strongest-tier review verdict; it must not ride the doc commit.
- Side findings (not entry 24): the "Open now" bullets for entries 6 and 7 describe entries that are answered; `dev/skill-map.md` lines 10, 171, 193 carry the fired T106 trigger.

## Checks

- `python3 -B tools/validate.py | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `python3 -B tools/test_validate.py | tail -3`: `Ran 87 tests ... OK`.
- Reproduction of (k) was a read-only import of `tools/taskcommit` with `sys.dont_write_bytecode = True`, calling `audit_body` on two in-memory strings.
- `git rev-list --count origin/main..HEAD`: 0. No git write command run.
- `tools/__pycache__` does not exist; no `__pycache__` or scratch file created. Only file written: `dev/logs/RB-4.md`.

STATUS: DONE
cost: in=190000 out=11000 (estimate)

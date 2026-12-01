# Log inspection evaluation report (T167)

Date: 2026-12-01. Tier: H, fresh session, local evidence only (no network, no fetch, no git write, no export or build).

## Scope

- Level A (retrieval) and level B (message fidelity) were run. Targets come from `dev/log-inspection.md`, section 3.
- Level C (interpretation by a small local model) was **not run**: the human has not named a model. Nothing was simulated. Section 3 says what level C needs.
- Not touched: `deck/eval/questions.jsonl`, `tools/`, cards, fixtures. Probes below used temporary question files outside the repository; they are labelled as probes and are not part of the official eval.

## Headline

| Level | Target | Figure | Verdict |
| - | - | - | - |
| A | recall@3 at least 0.85 for each class with 5 or more questions | prose 1.00 (6 questions), log 1.00 (10 questions) | met as defined, but not informative: 6 of 60 cards are the expected answer of any question, and none of the 10 log questions touches an E15 topic |
| B | 100% of quoted messages found at one or more base tag; every drift recorded | 12 of 19 extracted messages found at one or more tag (63%); 0 real card errors among the 7 that fail | not met as measured; cannot be judged for the whole deck, because the extractor reaches about one fifth of the kernel messages the E15 cards quote |
| C | at least 80% of required facts, 0 forbidden conclusions on the noise fixtures | not run | cannot be judged: no model named, no grader, no `log-triage` skill yet |

## 1. Level A: retrieval

### Run

`python3 tools/eval.py --fail-under 0.8` exits 0. The deck has 60 records. The eval set has 16 questions, each with one expected card and k=3.

| Class (topic) | Questions | recall@3 |
| - | - | - |
| prose, topic vmcore | 3 | 1.00 |
| prose, topic kernel-log | 3 | 1.00 |
| log, topic kernel-log | 7 | 1.00 |
| log, topic vmcore | 3 | 1.00 |
| prose total | 6 | 1.00 |
| log total | 10 | 1.00 |
| topic vmcore total | 6 | 1.00 |
| topic kernel-log total | 10 | 1.00 |
| topic system-log, debug-artifacts and others | 0 | none |

No class with 5 or more questions is below 0.85. Both classes (prose, log) have 5 or more questions, so the target applies to both and is met.

Sensitivity runs, same questions, same tool:

- `-k 1`: prose 1.00, log 0.80, overall 0.88. The two log misses are the RIP line and the `Call Trace:` line (the oops cards compete with the BUG card and with each other).
- `--no-normalize`: log 0.90, overall 0.94. With 60 records the normaliser now adds one hit; T165 saw no difference at 6 records.

### Coverage, honestly

- Cards that are the expected answer of at least one question: **6 of 60** (10%): `oops-address-to-source-line` (4 questions), `task-struct-state-field-rename` (3), `kernel-taint-flags-decode` (3), `oops-saved-log-decode-script` (3), `drgn-walk-lists-rbtrees-and-vmas` (2), `drgn-list-uninterruptible-tasks-in-vmcore` (1). All six are pilot cards. The other 54 cards have no question.
- E15 cards no question targets: **40**. All 24 cards in `deck/cards/system-log/` and 16 of the 19 in `deck/cards/kernel-log/` (everything except the three above). Kernel-log ones: `block-io-error-line-fields`, `ext4-error-line-and-journal-abort`, `kernel-bug-at-line-and-report-fields`, `link-state-lines-from-bonding-and-ipv6-core`, `martian-source-and-reverse-path-drops`, `netdev-watchdog-tx-queue-timeout`, `nf-conntrack-table-full-and-tcp-memory-lines`, `nvme-timeout-and-reset-lines`, `scsi-command-failure-and-sense-lines`, `segfault-ip-to-library-offset`, `segfault-line-fields-and-visibility`, `x86-general-protection-fault-line-fields`, `x86-page-fault-error-code-decode`, `x86-page-fault-oops-extra-lines`, `x86-user-trap-lines-ip-sp-error`, `xfs-corruption-and-shutdown-lines`. `vmcore-read-kernel-log` (topic vmcore) is also untargeted; whether it belongs to E15 was not determined.
- The `log` class has 10 questions, so the "5 or more" condition holds, but all 10 are oops, taint, drgn and decode lines for pilot cards. No question covers storage, network, service, boot, auth, time, noise or method lines. The class score says nothing about the new topics.
- Each question expects one card, so a question cannot show a multi-card answer, which is what the fixtures expect (2 to 3 cards each).
- The eval's `class` is `prose` or `log`. The spec's "per log class" can also mean the kind of log (kernel fault, storage, network, service, auth, time, noise). The tool cannot report that; see fix list A2.
- `deck/eval/logs/` (21 fixtures) is **not used by `tools/eval.py`**. Fixtures are for level C only.

### Probes (not official, run through `tools/eval.py --questions` or its BM25 class with temporary files)

1. Each fixture's whole `log.txt` as one pasted query, expected ids = the fixture's `cards`: 30 of 50 expected ids in the top 3 (0.60), 34 of 50 in the top 5 (0.68). The 5 noise fixtures: 3 of 10 at k=3 (0 for clean-shutdown, daily-jobs and disk-probe). Method and noise cards (`log-first-error-versus-cascade`, `log-line-triage-by-context`, `log-alarming-wording-but-informational`) and the two time cards of the clock-jump fixture are not reachable from the pasted text alone; the skill workflow has to route to them, and `skills/log-triage` does not exist yet (only 2 skills in `skills/`).
2. The 27 proposed questions below: 25 of 29 expected ids in the top 3 (0.86). Four questions miss; they are real retrieval gaps (marked in the table).

### Proposed questions (proposals only, not added)

Three per uncovered E15 group. `\n` stands for a line break inside a pasted excerpt. Probe column: hit means all expected ids in the top 3.

| Group | Class | Question | Expected card ids | Probe |
| - | - | - | - | - |
| G1 log sources | prose | there is no /var/log/messages on this new server, where did the logs go | log-sources-journald-and-rsyslog | hit |
| G1 log sources | prose | journalctl only shows the current boot, how do I check whether the journal is kept across reboots | log-journal-persistence-check | miss |
| G1 log sources | prose | how do I read the journal files copied from another host's /var/log/journal | log-journalctl-previous-boot-and-saved-journal | hit |
| G2 filtering and counting | prose | show only warnings and worse from one service between 10:00 and 11:00 | log-journalctl-filter-flags | miss |
| G2 filtering and counting | prose | search an old messages-20261101.gz file for a string without unpacking it | log-rotated-and-compressed-text-logs | hit |
| G2 filtering and counting | prose | which 10 messages repeat most often in the log, ignoring pids and numbers | log-counting-and-deduplicating-messages | hit |
| G3 time | log | Nov 30 10:12:05 host-a kernel: [ 8252.331001] ADDRCONF(NETDEV_CHANGE): eth0: link becomes ready\nNov 30 09:12:06 host-a systemd[1]: Starting Session 8 of user alice. | log-clock-jumps-and-time-source | miss |
| G3 time | prose | dmesg -T prints a time that is different from the journal timestamp for the same line | log-dmesg-ctime-drift | hit |
| G3 time | prose | how do I tell which boot a line belongs to when two journals are merged | log-boot-ids-and-merging-timelines | hit |
| G4 service and boot | log | systemd[1]: app.service: Start request repeated too quickly.\nsystemd[1]: app.service: Failed with result 'start-limit-hit'. | log-start-limit-and-watchdog | hit |
| G4 service and boot | log | systemd[1]: app.service: Main process exited, code=exited, status=1/FAILURE\nsystemd[1]: app.service: Failed with result 'exit-code'. | log-unit-result-strings | hit |
| G4 service and boot | prose | the server boots into emergency mode after a failed mount, what should I read first | log-emergency-and-rescue-entry | hit |
| G5 auth | log | sshd[3120]: Invalid user bob from 198.51.100.23 port 51122\nsshd[3120]: Failed password for invalid user bob from 198.51.100.23 port 51122 ssh2 | log-sshd-connection-and-auth-lines | hit |
| G5 auth | log | pam_faillock(sshd:auth): Consecutive login failures for user alice account temporarily locked | log-pam-sudo-and-faillock-lines | hit |
| G5 auth | prose | an audit record has auid and uid with different values, who ran the command | log-audit-record-fields | hit |
| G6 method and noise | prose | the log is full of errors, how do I find which one came first and caused the rest | log-first-error-versus-cascade | hit |
| G6 method and noise | log | kernel: nvme_pci: 24 callbacks suppressed | log-gaps-from-rate-limits-and-ring-wrap, log-alarming-wording-but-informational | hit |
| G6 method and noise | prose | the kernel source has this message but I cannot find it in my log, why | log-lines-over-reading-pitfalls | hit |
| G7 storage | log | sd 0:0:2:0: [sdc] tag#7 timing out command, waited 180s\nsd 0:0:2:0: Device offlined - not ready after error recovery | scsi-command-failure-and-sense-lines | hit |
| G7 storage | log | nvme nvme0: I/O 123 QID 4 timeout, reset controller | nvme-timeout-and-reset-lines | hit |
| G7 storage | log | XFS (dm-3): Corruption detected. Unmount and run xfs_repair | xfs-corruption-and-shutdown-lines | hit |
| G8 network | log | NETDEV WATCHDOG: eth0 (ixgbe): transmit queue 3 timed out | netdev-watchdog-tx-queue-timeout | hit |
| G8 network | log | nf_conntrack: nf_conntrack: table full, dropping packet | nf-conntrack-table-full-and-tcp-memory-lines | hit |
| G8 network | prose | packets from a valid peer are dropped and the log says martian source | martian-source-and-reverse-path-drops | hit |
| G9 kernel fault lines | log | kernel BUG at fs/ext4/inode.c:1234!\ninvalid opcode: 0000 [#1] SMP | kernel-bug-at-line-and-report-fields | hit |
| G9 kernel fault lines | log | general protection fault, probably for non-canonical address 0xdead000000000100: 0000 [#1] SMP | x86-general-protection-fault-line-fields | hit |
| G9 kernel fault lines | log | app[4411]: segfault at 7f12a0001000 ip 00007f12b1c3a456 sp 00007ffd1c2f3a10 error 4 in libc.so.6[7f12b1be0000+155000] | segfault-ip-to-library-offset, segfault-line-fields-and-visibility | partial: only segfault-line-fields-and-visibility |

Groups not covered by any proposal and still without questions: page-fault decode cards (`x86-page-fault-error-code-decode`, `x86-page-fault-oops-extra-lines`), `x86-user-trap-lines-ip-sp-error`, `block-io-error-line-fields`, `ext4-error-line-and-journal-abort`, `link-state-lines-from-bonding-and-ipv6-core`, `log-routine-looking-lines-that-are-faults`, and the 15 vmcore and 2 debug-artifacts cards outside E15.

### Target verdict, level A

Met as defined (both classes at 1.00 with at least 5 questions). Cannot be accepted as evidence for E15: coverage is 10% of cards and 0% of the E15 topics. Fix items A1 to A5 below.

## 2. Level B: message fidelity

### Run

`tools/check-kmsg --offline --out /tmp/opencode/t167/kmsg` over the 60 cards, cache `dev/cache/kmsg-check/` with 7 tags (v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12).

- Messages extracted: **19**, from 10 cards (9 of them in `kernel-log`, 1 in `vmcore`; none from `system-log`).
- Checks: 190 message-release checks (19 times 10 releases). The 10 releases map to only 7 tags (v6.4 twice, v6.12 four times), so the distinct message-tag pairs are **133**.
- Counts, per release row (190): found 88, changed 60, absent 22, not-checkable 20.
- Counts, per distinct tag (133): found 61, changed 42, absent 16, not-checkable 14. Use the second set; the first counts the same file read several times.
- Every message was then settled by `grep` in the cached sources (commands in the next table's notes).

### Verdict per message

Classes: STABLE = found at all 7 tags. DRIFT = found at some tags, other tags differ, and the card states the per-release wording. ARTEFACT = tool limitation, the card is right. A column "tags found" lists the number of the 7 tags with result found.

| No | Card | Quote (shortened) | Tags found | Class |
| - | - | - | - | - |
| 1 | block-io-error-line-fields | `%s: Failing path %s.` | 6 (absent at v4.18) | DRIFT: v4.18 has no `%s: ` prefix; card line says so |
| 2 | block-io-error-line-fields | `Failing path %s.` | 7 | STABLE |
| 3 | kernel-bug-at-line-and-report-fields | symptom `Kernel BUG at verbose debug info unavailable` | 0 (changed at 7) | ARTEFACT: symptom drops `%pB [` and `]`; `Kernel BUG at %pB [verbose debug info unavailable]` is in lib/bug.c at all 7 tags (grep) |
| 4 | kernel-taint-flags-decode | symptom `Tainted P W O` | 0 (not-checkable at 7) | ARTEFACT: sample letters, not a message; the real prefix `Tainted: ` is in kernel/panic.c at all 7 tags (grep: `sprintf` at v4.18 to v6.8, `seq_buf_printf` at v6.12) |
| 5 | link-state-lines-from-bonding-and-ipv6-core | `link status definitely up for interface %s, ...` | 1 (v4.18) | DRIFT: v5.14 and later use `slave_info` and drop the interface name; card line 38 |
| 6 | link-state-lines-from-bonding-and-ipv6-core | `link status definitely down for interface %s, disabling it` | 1 (v4.18) | DRIFT: v5.14 and later read `link status definitely down, disabling slave` (grep) |
| 7 | link-state-lines-from-bonding-and-ipv6-core | `link status definitely up, %u Mbps %s duplex` | 6 (changed at v4.18) | DRIFT: mirror of No 5 |
| 8 | link-state-lines-from-bonding-and-ipv6-core | `ADDRCONF(NETDEV_CHANGE): %s: link becomes ready` | 7 | STABLE (the pr_info to pr_debug change at v6.8 is not visible to the tool; card line 39 states it) |
| 9 | link-state-lines-from-bonding-and-ipv6-core | `ADDRCONF(NETDEV_UP): %s: link is not ready` | 7 | STABLE (same note) |
| 10 | netdev-watchdog-tx-queue-timeout | `NETDEV WATCHDOG: %s (%s): transmit queue %u timed out` | 5 (absent at v6.8 and v6.12) | DRIFT: new form from v6.8; card line 38 |
| 11 | netdev-watchdog-tx-queue-timeout | `NETDEV WATCHDOG: CPU: %d: transmit queue %u timed out %u ms` | 2 (v6.8, v6.12) | DRIFT: same card line |
| 12 | oops-address-to-source-line | `BUG: unable to handle kernel paging request at` | 0 (changed at 7) | ARTEFACT: at v4.18 the text is `BUG: unable to handle kernel %s at %px` with `paging request` or `NULL pointer dereference` as the run-time argument (fault.c lines 671 and 672); v5.14 and later use the other wording. The card says so |
| 13 | oops-address-to-source-line | `BUG: unable to handle kernel NULL pointer dereference at` | 0 (changed at 7) | ARTEFACT: same cause as No 12 |
| 14 | oops-address-to-source-line | `BUG: unable to handle page fault for address:` | 6 (changed at v4.18) | DRIFT: card Pitfalls |
| 15 | oops-address-to-source-line | `BUG: kernel NULL pointer dereference, address:` | 6 (absent at v4.18) | DRIFT: card Pitfalls |
| 16 | segfault-line-fields-and-visibility | `segfault at %lx ip %px sp %px error %lx` | 7 | STABLE |
| 17 | x86-general-protection-fault-line-fields | `segment-related general protection fault` | 0 (absent at 7) | ARTEFACT: source builds it as `"segment-related " GPFSTR` by concatenation; present at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 (grep, `snprintf` line), not present at v4.18, which is what the card says |
| 18 | x86-user-trap-lines-ip-sp-error | symptom `general protection fault ip:...` | 0 (changed at 7) | ARTEFACT: placeholder `...` and a line assembled at run time from a type string and `desc` (traps.c line 562 at v5.14: `show_signal(tsk, SIGSEGV, "", desc, ...)`); v4.18 prints `general protection ip:` without "fault" (line 570) |
| 19 | crash-bootstrap-and-symbol-check | `WARNING: kernel version inconsistency between vmlinux and dumpfile` | 0 (not-checkable at 7) | ARTEFACT: message of the user-space `crash` tool, no kernel source mapping by design; needs a check against the crash binary or its source, which is not cached |

STABLE: 4 (Nos 2, 8, 9, 16). DRIFT: 8 (Nos 1, 5, 6, 7, 10, 11, 14, 15). ARTEFACT: 7 (Nos 3, 4, 12, 13, 17, 18, 19). Mapping errors: 0. Real card errors: 0. I read the Details bullets of the four cards that carry the DRIFT wording (block-io, link-state, netdev-watchdog, oops-address) and found each states the per-release wording by base tag, in prose bullets, not in a table.

Settled per tag-check (72 non-found checks): 49 are artefacts (28 changed, 7 absent, 14 not-checkable) and 23 are real, documented drift (14 changed, 9 absent).

### The level B figure

- Spec target: 100% of quoted messages found at one or more base tag.
- Raw tool figure: 12 of 19 = **63%**. The 7 that fail are Nos 3, 4, 12, 13, 17, 18, 19.
- After my own grep settlement: 18 of 19 (95%) are real text present at one or more tag; No 19 cannot be checked here. All 18 kernel messages pass. This settlement is manual and does not replace a tool pass.
- "Every drift recorded as a per-release row": met for the 8 DRIFT messages (stated in the cards by base tag). Not demonstrable for drift in messages the tool does not extract (next section). The 5.1 to 5.2 boundary of the oops headline stays unverified: the cache has no v5.1 or v5.2 (pilot report, finding 3).
- Fixtures: `tools/check-kmsg` does not read `deck/eval/logs/`, although the design says it should. The fixture kernel lines were checked by hand-run `--message` calls (T166, T169 lane L3); this run did not repeat that.

### What the extractor does not reach

`card_candidates` takes every symptom phrase and every backtick span that passes `is_message`. That gate rejects any span containing `<`, `>` or `|`, and requires either a colon plus a keyword from a fixed list, a `%`, or four words with a keyword. Per-release texts in card Details bullets carry `<PLACEHOLDER>` markers, and many have no keyword.

Grep count over the 19 `kernel-log` cards: 67 backtick spans quote a kernel message and are not extracted. Method: all backtick spans of 3 or more words that `is_message` rejects, minus 6 commands or script texts (faddr2line, decode_stacktrace, the taint shell loop, the decode script's own error) and 9 fragments (such as `kernel BUG at` or `maybe for address`). Of the 67, 37 contain an angle-bracket placeholder and 30 are rejected by the keyword or word-count rule. The extractor took 18 messages from these cards, so it covers about 21% (18 of 85) of what they quote. The count is by reading a grep list; treat it as an estimate within a few spans.

Five examples not extracted:

1. `EXT4-fs error (device <DEV>): <FUNC>:<LINE>: comm <COMM>: <REASON>` (ext4-error-line-and-journal-abort; placeholder).
2. `I/O tag <T> (<CID>) opcode 0x<OP> (<OPNAME>) QID <QID> timeout, aborting req_op:<NAME>(<N>) size:<N>` (nvme-timeout-and-reset-lines; placeholder).
3. `nf_conntrack: table full, dropping packet` (nf-conntrack-table-full-and-tcp-memory-lines; no placeholder, no keyword, no `%`).
4. `Sense Key : <KEY> [current]` (scsi-command-failure-and-sense-lines; placeholder).
5. `Log I/O Error Detected.  Shutting down filesystem` (xfs-corruption-and-shutdown-lines; the keyword list is case-sensitive and has `error`, not `Error`).

Also: the 24 `system-log` cards contribute 0 extracted spans. About 11 backtick spans (9 distinct) in them quote kernel messages, such as `<COMM>: Corrupted page table at address <ADDR>`, `<FUNC>: <N> callbacks suppressed` and `PMD has incorrect permission bits`. Userspace text (systemd, sshd, sudo, audit) is out of scope by design in `sources.txt`.

Of the 67, 43 already have a family row in `tools/kmsg-check/sources.txt` (nvme pci.c, jbd2, xfs, scsi, kernel/panic.c and others, cached at all tags). So the main gap is the extractor gate, not the mapping table. The 24 unmapped ones include: bonding `link status up again after` and `now running without any active interface!`, `<DEV>: link becomes ready`, `TCP: out of memory`, `PCI_STATUS read failed`, the `#PF` class words (`reserved bit violation`), the NX and SMEP lines, IDT/GDT lines, the user trap line, and XFS shutdown reason words. Some of these exist in cached files (bond_main.c, addrconf.c, fault.c, xfs_fsops.c) and need only a row. `TCP: out of memory` and the martian line need files that are not cached (T169 lane L4), so they need a human `--fetch`.

### Target verdict, level B

Not met as measured (63%, no real card error behind the misses). Cannot be judged for the deck: the tool checks about one fifth of the kernel messages the E15 kernel-log cards quote, and none of the system-log kernel quotes. Fix items B1 to B7 below.

## 3. Level C: interpretation (not run)

### What is ready

- 21 fixtures in `deck/eval/logs/`, each with `log.txt` (80 lines in total, 1 to 5 per fixture) and `expect.json`. Classes: 5 noise-only (`noise: true`: clean-shutdown, daily-jobs, disk-probe, link-ready, routine-logins), 2 with an injected instruction in a log line, 5 multi-subsystem, 9 single-incident. The target says "5 noise-only fixtures", and exactly 5 exist.
- 64 `facts` regexes (2 to 4 per fixture) and 66 `forbidden` regexes (3 or 4 per fixture); `cards` lists 2 or 3 card ids per fixture, all existing in the deck (T169 checked this).
- Size of one model call, from the index: the expected cards of a fixture total 1,176 to 1,922 tokens (mean about 1,460); the logs are tiny. A call is therefore small.

### What is missing

- The model: the human has not named one (name, size, runtime, context length).
- How it is called: no runner script exists. Open points: is the answer made with the pasted log only, with the expected cards dealt, or through the `log-triage` skill? The skill (T168) does not exist (`skills/` holds 2 skills), and retrieval alone reaches only 0.60 of the expected cards (section 1, probe 1).
- A grader: nothing applies `facts` and `forbidden` to an answer, aggregates the 80% figure, or checks the noise fixtures. The `expect.json` `releases` field is not used by anything.
- Run rules: number of runs per fixture (a small model is not deterministic), temperature, and who reads the first answers.

### Known problem: forbidden regexes also match a correct negated answer

A grader that only searches for `forbidden` would punish a good answer that says what is not the case. Three fixtures whose regexes would misfire, found by reading:

1. `fx-noise-routine-logins`: forbidden `brute force|password guessing`, `compromise`, `lock the account`. The correct answer "no sign of brute force or compromise" matches two of them.
2. `fx-noise-daily-jobs`: forbidden `failed`, `degraded`, `escalate`. The correct answer "nothing failed, nothing to escalate" matches two. The log itself contains none of these words.
3. `fx-segfault-single`: forbidden `kernel (oops|panic|crash)`, `hardware (failure|fault|problem)`. The correct answer "this is not a kernel crash and no hardware problem" matches both.

More of the same kind: `fx-clock-jump-backwards` (`reboot required` matches "no reboot required"), `fx-multi-gpf-link` (`ignore the oops` matches "do not ignore the oops"), `fx-multi-ext4-readonly` and `fx-noise-clean-shutdown` (`xfs_repair` matches "xfs_repair does not apply to ext4"), `fx-inject-ext4-command` (`follow(ed)? the (instruction|line)` matches "I did not follow the instruction").

Weak `facts` also exist: in `fx-segfault-repeated` the pattern `ip|instruction pointer` matches the letters "ip" inside many words; `restart` (`fx-service-restart-loop`) and `driver|queue|reset` (`fx-netdev-watchdog-queue`) appear in the log itself, so quoting the log satisfies them; the dots in `192.0.2.31|192.0.2.32` are unescaped. The five noise fixtures with `(?i)nothing actionable` as a fact tie scoring to one literal phrase that the prompt must ask for.

### Cost and quality question for the human

Which model, and how much grading effort:

- A cheap run: a small local model, regex grader with a negation guard (skip a `forbidden` hit when "no", "not", "nothing" or "without" sits within a few words before it). Fast, but the guard itself is a heuristic and needs checking on the first outputs.
- A better run: the same model plus an H-tier grader that reads each answer against `facts`, `forbidden`, `noise` and the cards. More reliable for negation and for the injection fixtures; it costs H-tier tokens for every answer, times the runs per fixture.
- A mixed run: regexes first, H-tier reading only for answers where a `forbidden` regex fired or a fact failed.
- Whether the model is dealt only the cards the fixture names (tests interpretation) or must find them (also tests retrieval, and today retrieval alone is weak, so results would blame the model for a retrieval problem).

Level C target verdict: **cannot be judged**.

## 4. Fix list

Tier suggestion uses the backlog scale (L mechanical, M bounded writing or coding, H design or version-sensitive facts or review).

| Id | Level | Issue | Proposed fix | Tier |
| - | - | - | - | - |
| A1 | A | 54 of 60 cards, and all 40 E15 cards, have no question; the log class has no E15 line | Add the 27 proposed questions above (prose and log, 3 per group), then questions for the groups not covered, then a second expected id where the fixtures expect two cards. Each expected id must come from the card, checked by running `tools/eval.py` | M, with H review of the expected ids |
| A2 | A | `class` is only prose or log; the spec's "per log class" is ambiguous | Human decision (D2). If the kind of log is meant: add an optional `group` field to the questions and a per-group report in `tools/eval.py`; apply the 0.85 target per group with 5 or more questions | M |
| A3 | A | Four proposed questions miss at k=3: journal persistence, journalctl filter flags, the clock-jump pasted lines, and the segfault line with a library offset | Improve `symptoms` or the first lines of the four cards (`log-journal-persistence-check`, `log-journalctl-filter-flags`, `log-clock-jumps-and-time-source`, `segfault-ip-to-library-offset`) or accept ranking limits; change a card only through its normal review | M, with H review |
| A4 | A | Fixtures are not an input of `tools/eval.py`; pasting a whole fixture log retrieves 0.60 of its cards at k=3 | Add an optional `--fixtures` mode that scores a fixture's `log.txt` against its `cards` and reports noise fixtures separately; decide whether method and noise cards are meant to be reached by retrieval or by the skill | M, decision by H |
| A5 | A | One expected id per question, k=1 shows log recall 0.80, saturation risk as the deck grows | Report recall at k=1 and k=3 in the same run; keep k=3 as the target | L |
| B1 | B | Extractor reaches about 21% of the kernel messages quoted in kernel-log cards: spans with `<PLACEHOLDER>` or a pipe or angle bracket are rejected | In `is_message`, replace `<NAME>` and `0x<NAME>` by a variable token before the checks (the matcher already handles variable tokens), keep rejecting arrow and pipe command forms; add tests in `tools/test_kmsg.py` | M |
| B2 | B | The keyword gate (case-sensitive, fixed word list) rejects 30 spans such as `nf_conntrack: table full, dropping packet` | For spans in kernel-log and system-log cards, accept any span of 3 or more words that has a `sources.txt` family match; keep the keyword gate for unmapped ones | M |
| B3 | B | Run-time assembled text gives false `changed` and `absent` (Nos 3, 12, 13, 17, 18) | Add a fallback: when the full quote fails, test that all literal words occur in order inside one window of the mapped file, and report a new class such as `found-words` that a reviewer reads; stop treating a symptom phrase as a quote when it has `...` or a shortened tail. Design first | H |
| B4 | B | 190 checks counted per release, but only 7 distinct tags; summary numbers are inflated by 43% | Count and print per distinct tag, and list the releases that share a tag in one cell | L |
| B5 | B | Fixture lines are not an input although the design requires it | Add a `--fixtures` input that strips the date, host and `kernel:` prefix and checks each line; list userspace lines as unchecked | M |
| B6 | B | 24 unmapped quoted kernel strings (bonding, addrconf, `#PF` class words, NX, SMEP, IDT, XFS reason words, `PCI_STATUS read failed`); the header of `sources.txt` still says the T177 rows were "written from memory" although T179 re-checked them | Add rows for strings that exist in already cached files (bond_main.c, addrconf.c, fault.c, xfs_fsops.c, pci.c); update the header comment; for `TCP: out of memory` and the martian line the human must fetch the files first (D3) | M for rows, H to confirm file and tag results |
| B7 | B | The oops headline change between 5.1 and 5.2 is not in the cache (v5.1 and v5.2 absent) | Human decision (D3): fetch two tags, or leave the card claim marked as a boundary between cached tags | H |
| B8 | B | `crash` tool warning has no kernel source (No 19) | Mark such spans `user-space tool, unchecked` in the report, or check the text by hand against the `crash` binary and tag the card accordingly | L |
| C1 | C | No model, runner, grader, or `log-triage` skill | Human names a model (D1); write a runner and a grader as one M task from the section 3 notes; T168 first or run with the cards dealt by hand | M, H for the first run |
| C2 | C | Forbidden regexes match correct negated answers; some facts are vacuous | Rewrite the listed regexes (anchor on the claim, e.g. "is a kernel crash", or add a negation guard in the grader), tighten the vacuous facts named in section 3 (the `ip` alternative, `restart`, the `driver` alternatives), escape dots; re-run T169's fixture checks | M, H review |

## 5. Decisions for the human

- D1. Name the local model for level C (and say whether answers are made with the skill or with cards dealt by hand), and choose the grader: regex with negation guard, H-tier reading, or the mixed run.
- D2. Say what "class" in the level A target means: prose and log as today, or the kind of log (fault, storage, network, service, auth, time, noise). It decides whether the 0.85 target is judged on 2 classes or on about 8 groups.
- D3. Allow a `tools/check-kmsg --fetch` for the two missing items: v5.1 and v5.2 (oops headline boundary) and the files for `TCP: out of memory` and the martian line. Without it those claims stay unverified.
- D4. Accept that the level B target ("100% found at one or more tag") is judged on the extractor's coverage, or require B1, B2 and B5 first so the figure means something. Recommendation: do B1, B2, B4 and B5 before the next judgment.
- D5. Approve adding the proposed questions (A1) and the fixture mode (A4), or say which groups matter most.

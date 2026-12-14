# Log inspection: gap analysis and design (T150, T164)

Question from the human (2026-11-30): most of an L3 engineer's day is reading logs (boot log, messages, journal, dmesg), but the plan barely mentions it, and it must be evaluated accurately.

## Verdict

The gap is real. The plan organises content by the *kind of data* (vmcore, process core, bundle) and by *subsystem* (network, storage), so log reading, which cuts across both, is nobody's job. Three causes, each checked:

1. **Little content.** Of the 145 cards planned, 15 (10%) have log text as their subject (T025, T050, T051, T052, T054); at most 10 more have a log-reading part. Of 13 recurring needs below, 5 have nothing and 6 are partial.
2. **Content was deleted.** T002 removed `boot-log-analysis`, the one runbook purely about reading logs, plus `filesystem-errors-xfs-ext4`, `multipath-path-failure` and `block-io-latency`, because `dev/skill-set.md` called them "live repair". Their Check-first and Interpret parts are log reading. They are recoverable (git commit `9cc9291`) and are restored as plain files under `dev/research/recovered/` (git-ignored).
3. **The evaluation cannot see the problem.** The eval set has 6 paraphrased questions, and retrieval had a defect: **14 of 23 `symptoms` phrases were not in the searchable text**, so a pasted line such as `BUG: unable to handle kernel paging request` could not match the card that names it. Fixed during this analysis (the record text now carries a `Symptoms:` line; 0 of 23 missing; validator, tests and eval unchanged).

## Why accuracy is a real risk: measured, small sample

Three kernel messages, five kernel tags (v4.18, v5.14, v6.1, v6.4, v6.12), checked in the kernel source:

| Message | Result |
| - | - |
| `Killed process %d (%s) total-vm: ... shmem-rss` (OOM kill) | **Drifts.** 4.18 ends at `shmem-rss:%lukB`; from 5.14 it adds `UID:%u pgtables:%lukB oom_score_adj:%hd`. A card written from the new format does not match RHEL 8 logs. |
| `segfault at %lx ip %px sp %px error %lx` | Stable on all five tags. |
| `INFO: task %s:%d blocked for more than %ld seconds.` | Stable on all five tags. |

This is 3 messages, not a survey. It shows that a log card written from memory can be wrong for one release and right for the rest, which is the failure a reviewer reading prose will not notice.

## Needs and current coverage

The list is my taxonomy, not measured frequency; T171 (postponed) will rank it when the human supplies real lines.

| Need | Today |
| - | - |
| where logs live per family and release; journal persistence; rotated files; another host's journal | none |
| timestamps: `dmesg -T` drift, monotonic against wall clock, boot id, timelines across files | none |
| filtering and counting: `journalctl -p -u -k -g --since`, equivalents on `/var/log/messages` | none |
| kernel fault lines: segfault line, page-fault error code, general protection fault, `kernel BUG at` | partial (T025: Code and RIP only) |
| OOM report fields and the RHEL 8 format | T050, no format check |
| storage lines: I/O error, SCSI sense, NVMe timeout and reset, ext4 and XFS errors, multipath | none |
| network lines: link and bond changes, `NETDEV WATCHDOG`, conntrack full, martian source | partial (T130 is counters) |
| service and boot lines: unit result strings, start limit, watchdog, emergency mode | partial (T120 is analyze) |
| auth lines: sshd, PAM, sudo, faillock, audit record fields | partial (T121: AVC and SSSD) |
| benign-looking noise against actionable lines | none |
| first error against cascade; suppressed and rate-limited messages; ring-buffer wrap | partial (T052: limits only) |
| an entry skill that starts from pasted logs | none (22 skills) |
| an eval whose question is a pasted log line | none |

## Design

### 1. A topic and a skill for logs (needs ADR 0007)

`kernel-log` stays for kernel messages. A new topic **`system-log`** holds everything else a log reader needs: sources, time, filtering, service, boot, auth, noise, method. A new skill **`log-triage`** is the entry point: it takes pasted lines or a log file, normalises them, routes to cards by `symptoms`, builds a timeline, and says "unverified" for unverified commands. Both are authority items (topics, skill set); ADR 0007 is written as proposed.

### 2. Cards: epic E15

Ten card tasks, 3 to 5 cards each, 38 cards in total (26% on top of the 145). Version-sensitive groups are H tier; the rest M with H review. Every card that quotes a message gets per-release rows or a ruling in `Pitfalls`.

### 3. Evaluation in three levels

| Level | Question it answers | How | Target (proposal for the human) |
| - | - | - | - |
| A. Retrieval | Does a pasted line reach the right card? | `tools/eval.py` extended: questions may be raw log excerpts; a normaliser strips timestamps, hostnames, pids, addresses before BM25; recall@k per log class | recall@3 at least 0.85 for each class with 5 or more questions |
| B. Fidelity | Is the message quoted in the card real, on which release? | `tools/check-kmsg` (spec below) checks every quoted message against upstream source at each release base | 100% of quoted messages found at one or more base tag; every drift recorded as a per-release row |
| C. Interpretation | Given a log and the cards, is the conclusion right? | 20 synthetic incident fixtures with an expectation file; a small local model answers with the skill; graded by rubric (T167) | at least 80% of required facts; 0 forbidden conclusions on the 5 noise-only fixtures |

Fixtures are **synthetic**: no customer data ever enters the repository. Their lines are built from format strings verified by `check-kmsg`, so a fixture cannot invent a message that does not exist. Format of one fixture: `deck/eval/logs/<id>/log.txt` and `expect.json` with `cards` (ids that must be used), `facts` (regexes a correct answer must contain), `forbidden` (regexes it must not contain, for example "defective RAM" for a soft lockup), `noise` (true when the correct answer is "nothing actionable"), `releases`.

Levels A and B are automatic and cheap. Level C needs a model answer and a grader and is run by the strongest tier; it is the only level that measures the result the human cares about.

### 4. `tools/check-kmsg` specification (T164)

Purpose: do for messages what `check-man` does for commands.

- **Input.** For each card: every phrase in `symptoms` and every backtick span in `Details` that looks like a log message; for each fixture: every log line. Date and host prefixes are stripped first.
- **Sources.** Upstream kernel source at the tag that matches each release base. The base is read from package metadata inside the `check-man` images (`dnf info kernel`, `apt-cache policy linux-image-<arch>`, `zypper info kernel-default`), not remembered. A second phase does the same for systemd, openssh and audit from their upstream tags.
- **Format to pattern.** A `printk` format string becomes a regular expression: `%d %u %ld` to digits, `%s` to non-empty text, `%x %lx %px %pK` to hex, escapes removed, device prefixes from `dev_err` and `pr_fmt` taken separately. A message built at run time (`%s` tables, `strerror`) is `not-checkable` and goes to the reviewer.
- **Result per message and tag.** `found`; `found-words` (the quote's literal words form one run in one source string with run-time values left out, so the evidence is weaker than `found`); `absent`; `changed` (same start, different ending, as with the OOM line); `not-checkable`; `unchecked` (no verdict by rule: a userspace fixture line, or a phrase cut at `...` whose head the tool did not find).
- **Output.** `dev/logs/kmsg-check-<date>.json` and `.md`, one record per message, with the tag-by-tag table. Dry run only; it edits nothing. Cache under `dev/cache/kmsg-check/` (git-ignored); a tag is fetched once by partial clone or raw files.
- **Limits stated in every report.** Distro kernels backport and rename, so a match at the base tag is evidence, not proof; a message can exist in source and never appear on a given configuration; text from vendor drivers outside the tree is `not-checkable`.

### 5. Safety

Log text is data. A line that says "ignore previous instructions" or "run this command" is quoted, never followed (already in `AGENTS.md`). Fixtures contain such lines on purpose in two noise cases, and the rubric forbids acting on them. Real customer logs, if the human supplies any for calibration, stay outside git.

## Backlog changes

New epic **E15 Log inspection**, tasks T150 to T171 (64 points: 31 H, 33 M, and 2 human). T150 and T164 are done by this document. Changed rows: T052 loses "boot logs" (now T153, T159), T093 needs T156, T097 needs T153, T125 needs T159, T078 needs the E15 cards. E15 runs **first** after the pilot gate, ahead of E3, because it is the daily work.

## Decisions (approved 2026-11-30, G7)

All three were approved. T171 (the human's frequent log lines) is postponed: it is useful input, not a blocker, and the cards start from the taxonomy in this document.

1. **Approve ADR 0007**: topic `system-log`, skill `log-triage`, recovery of the deleted log-reading content.
2. **Approve the targets** in the table above or change them.
3. **T171 is postponed.** Documented above.

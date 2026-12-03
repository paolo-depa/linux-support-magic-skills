# WF-RV fresh-session review of the workflow, schema and topic changes; verdicts and audit

Lanes: R, R2a, R2b1, R2b2.

## Lane R

Reviewer: H tier, fresh single pass, 2026-12-03. Local evidence only. The claimcheck step does not apply (no claims table).

## Part A WF-1: fixed

Checked: the four new templates against writer, reviewer, runner and commit (header line, numbered steps, 8-line reply cap, local-only wording); the dispatch fill-in fields; `tools/skeleton --help` and `tools/skeleton` (`new_skill`, `parse_headers`, `file_problems`); `tools/taskcommit` (H1, STATUS, cost, audit merge); `tools/claimcheck` (reads claims tables only, no STATUS or cost rule); `dev/skeleton.md`, `dev/taskcommit.md`; token sizes (characters / 3.5). Nothing in any template is remote; `skills-ref` is named only as "do not run".

Defects found and fixed:
1. `check.md` used placeholders COMMANDS and FILES that dispatch.md does not define, and a `/tmp/opencode/TASK_ID/` folder where dispatch and runner use `<LANE>`. Fixed: header now uses FILES_MAY_CHANGE, FACT_SOURCES (the commands and files to snapshot) and ACCEPTANCE; the scratch folder is `/tmp/opencode/<LANE>/`; the log starts with an H1.
2. `skill-writer.md` told the worker to write a double-quoted `description`. `tools/skeleton` refuses a `"` in a header value (`parse_headers`) and adds the quotes itself. Fixed: "no `"`: the generator adds quotes". It also used SKILL_NAME and "the prompt's model skill" with no source in dispatch; now FILES_MAY_CHANGE and FACT_SOURCES. Trimmed (about 485 tokens; over about 450, justified: seven skeleton steps, no spare prose).
3. `editor.md` checked scope with `git diff --stat`, which misses new untracked files and shows other lanes' edits. Fixed: `git status --short`, a path of another lane is named in the log. The log path is tied to FILES_MAY_CHANGE and starts with an H1 (taskcommit refuses a lane log without one). "listed edits" now points to GOAL.
4. PROTOCOL.md role list differed from dispatch.md (it lacked reviewer2 and runner). Fixed: same ten roles, same order.
5. worker-brief section 7: the H1 bullet said taskcommit refuses "a log" without H1; the tool refuses a lane log only (log_body); an audit lane's first non-blank line is dropped as the carrier. Reworded. Added what the tool really counts: no other line may start with `STATUS: ` or `cost: ` (a second one is refused or dropped).

Checked and correct: STATUS rule (exactly one, `STATUS: DONE` for taskcommit; the brief lists the three worker values, which is not looser); cost rule (the tool needs one non-empty `cost: ` line; plain integers are stricter by design, needed for `lane sums`); audit shape (`## <id>` plus table is convention, tool checks only column counts). skill-reviewer.md matches skeleton checks (`--check`, standard Rules first, `#!` headers, 1,000 tokens). Sizes: editor ~293, check ~405, skill-writer ~485, skill-reviewer ~469 tokens. worker-brief section 2 bullet (git-ignored folders) is consistent with .gitignore. Unchecked: nothing ran `tools/skeleton --new` (it writes in the repository).

## Part B WF-2: fixed

Checked: the diff of tools/mkmanifest, tools/test_mkmanifest.py, dev/lane-brief.md 4b.
- Byte-identical output without `path`: the HEAD test file (9 tests, incl. the golden) passes against the new tool in a scratch copy; the HEAD tool passes it too.
- Exit codes: form errors (absolute, `..`, glob, trailing slash, empty, `path` in questions or generated entries) exit 2; missing file, duplicate, forbidden (cards, index, dist, skill references) exit 1. Right.

Defects found by probing a scratch repo, all accepted before the fix with exit 0:
1. A symlink to a file outside the repository, and a path through a symlinked folder: mkmanifest emitted them (taskcommit would refuse later). Fixed: refusal (exit 1) when any component is a symlink.
2. `./dev/x`, `dev/./x`, `~/x`, drive prefix, `.git/config`: accepted. Fixed as spec errors (exit 2), same rules as taskcommit `split_relative`.
3. Debug artifact names (`vmcore*`, `vmlinux*`, `core`, `core.*`, `*.debug`): accepted. Fixed: refusal (exit 1), same list as taskcommit.
4. The round-trip test wrote the extra files before `init_repo`, so they were tracked and unchanged, and it only asserted "not exit 2". Fixed: the files are written after the base commit and the test asserts they appear in the `would stage:` lines of the right entries.
5. Tests had no case for 1 to 3. Added `test_path_cannot_escape_or_name_taskcommit_refusals` and four spec-error cases (`.`, leading `./`, `~`, `.git`). Test count 15 to 16.
6. lane-brief 4b updated to the rules above.

Mutation check (scratch copy under /tmp/opencode/WF-R/, not the repository): removing the symlink check, the debug check, the `.` rule, the `.git` rule, the `~` rule, the skill-references rule, the `deck/cards/` rule, the `dist/` rule, or the existence check each makes the tests fail. Removing the trailing-slash rule alone does not: the empty-component rule gives the same exit 2 (equivalent mutant, not a gap).

## Results
- `python3 -B tools/test_*.py`: all 11 files pass (mkmanifest 16 tests).
- `tools/validate.py`: 0 errors, 176 warnings (pre-existing card-size warnings).
- `tools/skeleton --check`: up to date.

## Audit (changed claims)
| Old claim | New claim | Source |
| - | - | - |
| skill-writer: description is double-quoted | description holds no `"`; the generator adds quotes | tools/skeleton `parse_headers` |
| brief: taskcommit refuses a log without H1 | taskcommit refuses a lane log without H1 | tools/taskcommit `log_body` |
| mkmanifest 4b: only `/`, `..`, glob, trailing slash, empty are errors | adds `~`, drive, `.`, `.git`; symlink and debug names refused | tools/taskcommit `split_relative`, `real_path`, `DEBUG_GLOBS` |

Edits: dev/backlog/templates/check.md, editor.md, skill-writer.md, dev/backlog/PROTOCOL.md, dev/worker-brief.md, tools/mkmanifest, tools/test_mkmanifest.py, dev/lane-brief.md. Not edited: skill-reviewer.md, dispatch.md.

`git status --short` at the end shows exactly the ten expected paths (six modified, four new templates).

Result: Part A fixed, Part B fixed.

lane-cost: in=330000 out=24000 (estimate)

## Lane R2a

## Piece 1 ADRs and decisions: fixed

Defects found (unsupported statements, missing decision) and edits:
- ADR 0010: "about 40 to 50 cards" (invented number) removed; "New cards use `live` from the next epic" (a decision not in the list) removed; "retrospective" wording (not in the sources) changed to "after E11"; the meaning of `live` cut to the human's wording (output of commands run on a live host). Context now cites ADR 0009 and entry 21 (the real source of the kernel-log stand-in).
- ADR 0011: "Rejected by the human: do not mix things" (invented quote) replaced by the real decisions; "E12 topics ... proposed in the E12 survey" (new decision) removed; context corrected (cards came from live-system, system-log and kernel-log, not only live-system); the recall tolerance 0.02 on `live-system` (human decision, missing everywhere) added as decision 7 and in Consequences; file list item 5 now also names `tools/test_validate.py`, the artifact default in `tools/convert`, and `README.md` (its topic list is stale, see Piece 2).
- decisions.md entry 25: "11 retrospective questions" (invented count), "the earlier trial was inconclusive", "measured figures", "it also helps the cache question" and "topic and label batch" removed or reworded; items "(b), (c) to (i)" corrected to "(a) to (i)" (the faillock fix answers (a)); recall tolerance 0.02, `live-system` keeps its meaning and no relabelling yet added. Entry 24 untouched.
Checked: shape against ADRs 0008 and 0009 (front matter, sections), the nine moves and old topics in ADR 0011 against `git show HEAD:` (all correct: 3 live-system and 1 system-log and 1 kernel-log to packages; 3 live-system and 1 system-log to time-dns-tls), card-spec wording equals the ADR wording, each decision of the human list present exactly once.

## Piece 2 schema: approved

- `tools/_lib.py` (TOPICS + `live` in ARTIFACTS), `dev/card-spec.md` (two topic rows, `live` in the artifacts row; `git diff` shows only those two hunks, worked examples untouched), `tools/test_validate.py` (two topic tests, one `live` test; unknown value test already existed), `tools/convert` (ARTIFACT_BY_TOPIC entries for the two topics: `live`; only place in convert that keys on topic; a small choice, consistent with ADR 0010, now named in ADR 0011 item 5): correct and minimal.
- Missed place: `README.md` line 31 lists the topics and stops at `live-system` (also missing `packages`, `time-dns-tls`). Outside my edit list: NOT changed, for the orchestrator. dev/GLOSSARY.md, AGENTS.md, CONTRIBUTING.md, docs/INSTALL.md name no topic list or artifact value.
- Not in scope, seen in `git status`: tools/mkmanifest and tools/test_mkmanifest.py changed by another lane; not reviewed.
- `tools/validate.py`: 0 errors from the schema; the remaining errors are stale generated copies of cards of the other lane (log-audit, log-pam, strace, journald, log-journalctl, log-boot). All `tools/test_*.py` pass with `python3 -B`.

## Piece 3 card moves: approved

- Nine cards: `diff` of `git show HEAD:<old path>` against the new path is exactly the `topic:` line (line 4) in each; each folder equals its topic; packages 5, time-dns-tls 4; old files are deleted.
- `deck/eval/questions.jsonl`: 262 lines before and after; 18 lines differ, each only in the `topic` string (byte-checked, no other key); every one of the 262 questions has `topic` equal to the topic of all its expected cards (script, 0 bad).
- `#! topics:` of the 11 skills with a references.txt header: each equals the set of topics of the dealt cards (script, all OK); changed: package-and-livepatch-forensics `packages`; time-dns-tls `system-log, time-dns-tls`. kernel-crash-analysis has no topics header (not touched).
- Notes: token warnings (over 600) on the moved cards existed before; deck/index.jsonl is generated and not checked.

## Edits of mine
- dev/adr/0010-artifact-value-live.md, dev/adr/0011-topics-packages-and-time-dns-tls.md, dev/decisions.md (entry 25 only): reasons above.
- No other file changed by me.

## rpm-database-check-on-a-copy-before-rebuild: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/rpm-database-check-on-a-copy-before-rebuild.md` against `deck/cards/packages/rpm-database-check-on-a-copy-before-rebuild.md` shows only the `topic:` line, `live-system` to `packages`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver.md` against `deck/cards/packages/solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver.md` shows only the `topic:` line, `live-system` to `packages`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## package-manager-lock-holder-before-any-delete: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/package-manager-lock-holder-before-any-delete.md` against `deck/cards/packages/package-manager-lock-holder-before-any-delete.md` shows only the `topic:` line, `live-system` to `packages`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## package-history-sources-rpm-zypp-dnf-and-dpkg: approved
- Re-check: `diff` of `git show HEAD:deck/cards/system-log/package-history-sources-rpm-zypp-dnf-and-dpkg.md` against `deck/cards/packages/package-history-sources-rpm-zypp-dnf-and-dpkg.md` shows only the `topic:` line, `system-log` to `packages`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## livepatch-state-sysfs-directory-modules-and-taint: approved
- Re-check: `diff` of `git show HEAD:deck/cards/kernel-log/livepatch-state-sysfs-directory-modules-and-taint.md` against `deck/cards/packages/livepatch-state-sysfs-directory-modules-and-taint.md` shows only the `topic:` line, `kernel-log` to `packages`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## glibc-dns-timeouts-resolv-conf-options-and-res-options: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/glibc-dns-timeouts-resolv-conf-options-and-res-options.md` against `deck/cards/time-dns-tls/glibc-dns-timeouts-resolv-conf-options-and-res-options.md` shows only the `topic:` line, `live-system` to `time-dns-tls`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## dns-lookup-path-nsswitch-hosts-getent-versus-dig: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/dns-lookup-path-nsswitch-hosts-getent-versus-dig.md` against `deck/cards/time-dns-tls/dns-lookup-path-nsswitch-hosts-getent-versus-dig.md` shows only the `topic:` line, `live-system` to `time-dns-tls`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## crypto-policy-show-check-and-openssl-handshake-probe: approved
- Re-check: `diff` of `git show HEAD:deck/cards/live-system/crypto-policy-show-check-and-openssl-handshake-probe.md` against `deck/cards/time-dns-tls/crypto-policy-show-check-and-openssl-handshake-probe.md` shows only the `topic:` line, `live-system` to `time-dns-tls`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

## chrony-sources-symbols-makestep-and-rtc-before-stepping: approved
- Re-check: `diff` of `git show HEAD:deck/cards/system-log/chrony-sources-symbols-makestep-and-rtc-before-stepping.md` against `deck/cards/time-dns-tls/chrony-sources-symbols-makestep-and-rtc-before-stepping.md` shows only the `topic:` line, `system-log` to `time-dns-tls`; it equals the folder.
- `tools/validate.py`: no error for this card (run total: 0 errors).

Result: pieces 1 fixed, 2 and 3 approved; README.md topic list open for the orchestrator.

lane-cost: in=120000 out=9000 (estimate)

## Lane R2b1

Method: `git diff` per card against HEAD, full read of each card, `tools/validate.py` (placeholder lint only checks placeholders of the Commands section; Details-only shapes such as `<KIND>`, `<ADDR>`, `<ERR>`, `<N>` in quoted lines are outside it and untouched by the diffs), local `journalctl --help`/man, `coredumpctl --help`, `man ausearch`. Common result for all 12: diff is only a definition moved or added (or reworded in the two inline cases); no command, tag, risk, CONFIRM line, claim, section order or Related id changed; no `placeholder` warning after the review (except none). All cards are at or under 700 tokens.

## asan-report-decode: approved
Definition `<SRC>`/`<BIN>` moved above the CONFIRM line; matches the table (`-o <BIN> <SRC>`, `./<BIN>`). CONFIRM line still precedes the table. 699 tokens. Unchecked: `<KIND>`, `<ADDR>` in the quoted header are shapes of output, not in the validator scope, text names error kind and address.

## faulting-instruction-to-fault-address: approved
Line moved before the table unchanged (`<BIN>`, `<CORE>`, `<REG>` all as used in the table). 699 tokens.

## journald-corrupt-journal-files-verify-and-read: approved
Only change: `<SIZE>` "takes K, M, G or T suffixes" became "is a size that takes K, M, G or T suffixes". Suffix claim unchanged and matches local journalctl man (`--vacuum-size=`: K, M, G, T, base 1024); "a size" is not wider than the text (deletes archived files down to that size). `<FILE>` was already defined first in Details. 698 tokens.

## coredumpctl-find-and-extract-a-core: approved
Two inline rewordings: `<PID>` "(from `list`)" became "from `list`:" and `<FILE>` got ": the path". Meaning not reversed or widened (`-o --output=FILE` per local `coredumpctl --help`). The colon makes the Match line read as a list, slightly awkward; I tried a comma and the validator then warns (`:` is its definition marker), so reverted to the worker text. A clearer wording needs about 13 characters and the card sits at 700 tokens: left as is. Final text equals the worker's. 700 tokens (limit not exceeded).

## kernel-bug-at-line-and-report-fields: approved
`<LOG>` line moved before the table. Note: `<FILE>`/`<LINE>` are used in Summary and defined in Details (pre-existing, not a command placeholder, not in the diff). 688 tokens.

## log-audit-record-fields: approved
`<ID>`, `<TYPE>`, `<TIME>` line moved to the first Details line, before their first use. `<TIME>` "a word such as today or recent": ausearch man lists now, recent, today, ... for `-ts`; fine. 691 tokens.

## log-journalctl-previous-boot-and-saved-journal: approved
`<BOOT_ID>` definition moved to the first Summary line (first use); "32-character id from `--list-boots`": local man says 32-character ID for `-b`; `--list-boots` output not seen (no journal access for this user), the man page states the id form only. `-b 1` is the first boot kept in Details. 657 tokens.

## valgrind-memcheck-report-decode: approved
`<BIN>` line moved above CONFIRM line; used as `./<BIN>` in the table. 698 tokens.

## x86-64-registers-and-calling-convention: fixed
Defect: placeholder defined reversed against the card's own command. `<SRC>` was "your own test source", but the table runs `gcc -S -O0 -o <ASM> <SRC>.c`, so a reader fills in `test.c` and gets `test.c.c`. Edit: "`<SRC>` is your own test source, without `.c`" (+12 characters; 694 tokens). Audit row written. `<FUNC>` is defined inline in Details; `<ASM>`, `<BIN>`, `<CORE>` fine.

## x86-64-syscall-registers-at-a-crash: fixed
Defect: `<NAME>` defined only as "a name", which does not say whose. Edit: "its name" (the name of the call number; +2 characters; 698 tokens). Used as `__NR_<NAME>` in the table. Audit row written. Header path per family stays "not checked".

## x86-general-protection-fault-line-fields: approved
`<LOG>` line moved before the table. `<ERR>`, `<N>`, `<A>` are Details-only shapes; `<A>` defined inline. 692 tokens.

## x86-user-trap-lines-ip-sp-error: approved
`<LOG>` line moved before the table. 695 tokens.

Result: 10 approved, 2 fixed. After edits: `python3 tools/build.py` ran (13 skills, 104 references, 0 written, 0 removed: no skill copy of these cards changed), `tools/validate.py`: 0 errors, no `placeholder` warning, none of the 12 cards over 700; `python3 tools/skeleton --check`: 12 skills, up to date.

lane-cost: in=60000 out=5000 (estimate)

## Lane R2b2

Claimcheck run on /tmp/opencode/WF-F/WF-F.md: 7 rows, ok 5, no-quote 2 (C6, C7: gdb, no man page; I ran `gdb -batch -nx -ex 'help thread' -ex 'help frame'` and `help frame level` myself). Local tool help read: man journalctl (-b, --list-boots, --file), man strace (-p, -o, -ff, -c), man faillock, gdb help.

## gdb-core-threads-and-frames: fixed
- Checked: `<N>` definition matches gdb help (thread ID; frame by level). `<BIN>`, `<CORE>`, `<TID>` still defined. Cut "Load the libraries first." is advice, not a sourced claim. No tag, risk or Related change. Section order kept.
- Defect: "`0` is the innermost" followed "frame level in `frame <N>`" and could read as a thread number. Edit: "(`0` is innermost)" tied to `frame <N>`. File shrank 2441 to 2438 chars (696.6 tokens).
- Unchecked: that level 0 is innermost (not in gdb help; carried from HEAD); the `Thread <N> (...)` header.

## strace-last-syscalls-before-a-crash: approved
- `<PID>` (-p and `<PREFIX>.<PID>` per man strace: `filename.pid`, `-ff`), `<SUMMARY_FILE>` (-o writes trace output to a file; with -c the summary is not claimed to go there) true to man strace. Cut ", so the human agrees first" is not a fact; the `CONFIRM WITH HUMAN` line, `risk: intrusive` and all tags are unchanged. Cut "read the lines around it" is advice. Related ok. 695.4 tokens.

## log-boot-ids-and-merging-timelines: approved
- `<BOOT_ID>` "an id from --list-boots" matches man journalctl (--list-boots lists IDs; -b takes [ID][offset]). `<GLOB>` matches `--file=GLOB` "Takes a file glob". Cut ", for example from the kernel's startup lines" was an unsourced example. Tags, risk, Related unchanged. 692.3 tokens.

## log-pam-sudo-and-faillock-lines: fixed
- Bullet now says a human must confirm before `faillock --reset` is run; nothing broader added; tags, risk, Commands table unchanged (the table holds no reset command, so no CONFIRM line is required there).
- Defect: "clears a user's record" is narrower than faillock(8) ("all or individual usernames"). Edit: "clears failure records". 696.3 tokens.

Builds: `python3 tools/build.py` (references follow), `tools/validate.py` 153 cards 0 errors, `tools/skeleton --check` up to date. No card over 700 tokens (692 to 697).

## dev/topic-recheck.md: fixed
Own counts from the front matter of all cards (script over deck/cards/*/*.md):
- topics: vmcore 15, kernel-log 35, debug-artifacts 5, system-log 33, process-core 13, binary-analysis 10, support-bundles 4, performance 21, live-system 8, packages 5, time-dns-tls 4; total 153. Equal to section 3 "Now". The "after" columns recompute to the stated numbers (31/30/12/11/6 after all eight moves, sum 153).
- `artifacts` values (card count with the value): kernel-log 87, core 19, binary 20, log 32, debuginfo 12, vmcore 17, vmlinux 10, source 6, sosreport 2, supportconfig 1, build 1, live 0. Equal to "now 0" for live. Every Current and Current-topic cell of every proposal row equals the real front matter (script check, no mismatch).
- Section 1 row counts: 8, 4, 4, 21, 14 = 51 (live proposals incl. 3 mixed `log, live` style rows); folder equals topic for all cards.
- Spot check read (Summary and Commands): all 11 low rows of the original (5 sysstat, rpm-database, fstab, slow-user, taint, kauditd, sysrq), 12 high rows (hung-task-knobs, nfs-hang, kernel-memory, oom-settings, failed-unit, support-state, nfs-client, psi, benchmark-method, use-method, ebpf cards, bpftrace, perf-c2c, numa, proc cards, d-state, lsof, strace-attach, systemd cards, chrony, crypto-policy, bcc) and all 8 topic moves (hung-task-knobs, nfs-hang, kernel-memory, oom-settings, log-clock-jumps, slow-user-lookup, segfault-ip-to-library-offset, log-routine-looking-lines). Sibling claims checked (d-state card in live-system, pie-address card in binary-analysis, oom-kill-log-lines card in kernel-log, dns card in time-dns-tls).
- Misses: unlisted `kernel-log` cards were listed by script (35 plus system-log ones); all read saved log lines, with live `ip`, `ss`, `lspci`, `cat` rows only as support (section 4 says so). No obvious live-tool card missed. Listed cards that are not live-tool cards: the five sysstat cards read a saved file and three cards have no Commands rows (below).
- File edits: three cards (benchmark-method-baseline-repeat-and-tool-limits, ebpf-tracing-overhead-and-measure-before-use, use-method-run-queue-and-saturation) have no Commands section, so they did not meet the file's own `high` rule; moved to the low table (high 40 to 37, low 11 to 14, performance 16 high to 13 high, live-after-high count 40 to 37); sysstat note now says a saved file is outside the plain ADR 0010 wording. Evidence cell on each row present. The file proposes no new topic or schema change and decides nothing.
- Unchecked: confidence labels for rows I did not open (about 20 high rows of section 1d/1e rely on the tools column).

Edits of mine: gdb card (1 phrase), faillock card (2 words), dev/topic-recheck.md (rows, counts), generated skills references via tools/build.py. Audit: /tmp/opencode/WF-R2b2/audit-WF-R2b.md.

Result: gdb fixed, strace approved, boot-ids approved, pam fixed, topic-recheck fixed. validate 0 errors; skeleton ok.

lane-cost: in=170000 out=15000 (estimate)

STATUS: DONE
cost: in=680000 out=53000 (sum of the lane estimates)

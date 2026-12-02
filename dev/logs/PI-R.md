# PI-R review

Fresh reviewer of the uncommitted PI-1, PI-3 and PI-4 changes. Verdicts were formed before I read `dev/logs/PI-1.md`, `PI-3.md` and `PI-4.md`. Local reads and writes only; scratch under `/tmp/opencode/pir/` (removed at the end).

## A PI-3 lints: fixed

Defects found:
- `placeholder-defined` was too noisy: 71 flags on 31 cards before my change. I read the flagged lines of all 31 cards. About half (roughly 35) were false positives of three kinds: log-line notation in `Details`, `Pitfalls` or `Summary` that no command uses (`<N>`, `<REQ>`, `<QID>`, `<C>`, `<S>` in nvme, segfault, xfs, scsi, netdev, strace-output cards); a definition list on a bullet that starts with the placeholder and has no definition word (oops-saved-log-decode-script, 5 flags); and a definition on a plain line of the `Commands` section placed before the table (nfs-hang `<PID>`, glibc `<LIBC>`, kernel-memory-growth `<CGROUP>`), which the lint ignored because it only accepted `Summary` and `Details`.
- `confirm-before-change` false positives that the deck does not show yet but will: `STATE_WORDS` matched anywhere in the text, so `journalctl -g "shutdown"`, `grep -i kill FILE`, `grep -c reboot`, `mount | grep nfs`, bare `mount` and `cat /proc/sys/vm/drop_caches` all warned (checked by calling `state_changing`). Grep patterns with these words are normal in a kernel-log deck.
- `confirm-before-change` false negatives: `sudo -n /sbin/rmmod`, `dmesg -c` and `--clear` (destroys the evidence the cards read) and `tee /proc/...` did not warn.
- `man-tag-evidence`: no defect in the code. The 4 flags are all rows tagged `man` that name a path or a gdb `-ex` text, which the brief section 4 says must be `unverified` (oops-address-to-source-line `-ex "list *(...)"`; kdump-capture-chain `/etc/kdump.conf`; kdump-failure-modes `df -h /var/crash`; makedumpfile-dump-levels `/etc/default/kdump-tools`). 4 of 4 are real against the brief. See "Items for the human" for the AGENTS.md wording.

What I changed (fixed):
- `tools/validate.py`, `check_placeholders` rewritten, `BULLET_DEFINES_RE` added. Now: only a placeholder that appears in the `Commands` section is checked (the one the reader fills in); its first occurrence in any section must be on a defining line; a defining line is a `Summary`, `Details` or non-table `Commands` line that either is a bullet starting with a placeholder or has a definition marker after its first placeholder. Table rows never define. Result on the deck: 71 flags on 31 cards became 26 flags on 15 cards. I read the remaining flags: about 20 of 26 are real (definition paragraph placed after the table in faulting-instruction, x86-64-registers, x86-64-syscall-registers, the three `<LOG>` cards; `<SUMMARY_FILE>` and `<PID>` never defined in strace-last-syscalls; `<ID>` used one line before its definition in log-audit; `<BOOT_ID>` in the `Summary` before its `Details` definition; `<SRC>` and `<BIN>` used in a CONFIRM line before they are defined). About 6 stay gray or false: coredumpctl `<PID>` and `<FILE>` and boot-ids `<BOOT_ID>`, `<GLOB>` (explained inline, no marker word), journald `<SIZE>` ("takes" is not a marker), gdb-core-threads `<N>`.
- `tools/validate.py`, `state_changing`: a verb of `STATE_WORDS` now counts only as the command word of a pipeline segment (split at `|`, `||`, `&&`, `;`, backtick, `$(`; leading `sudo` and its options, `env`, `nohup` and `VAR=x` skipped); bare `mount` is not flagged; `drop_caches` counts only when the segment command is not a reader (`READER_WORDS`: cat, grep, head, tail, less, more, ls, stat, wc, awk, sed); `dmesg -c|-C|--clear|--read-clear` and `tee` into `/proc` or `/sys` now warn. `drop_caches` left `STATE_WORDS` (writes are caught by the redirect, `sysctl` and now the segment rule). New constants `READER_WORDS`, `SEGMENT_SPLIT_RE`.
- `tools/test_validate.py`: 4 new tests: placeholder defined on a `Commands` text line before the table is quiet and warns when that line is removed; bullet definition list is quiet; log notation outside `Commands` is quiet; `state_changing` returns true for 8 verbs and false for 7 look-alikes.
- `dev/card-spec.md` line 77 only: "a placeholder used before it is defined" became "a placeholder used in `Commands` before it is defined", to match the tightened lint. Nothing else in the file changed.

What I checked:
- `python3 tools/test_validate.py`: 21 tests OK. `python3 tools/validate.py`: 0 errors, exit 0, 132 warnings (177 before my change; 71 placeholder flags down to 26, 4 `man` flags, 0 confirm flags).
- Warnings only: the three lints call `rep.warn` only; the exit code stays 0 (tests assert it, with all three seeded at once).
- Synthetic cards under `/tmp/opencode/pir/cards/`: `<DUMPFILE>` undefined in a `man` row warned `placeholder <DUMPFILE> is used before it is defined`; `cat /proc/cmdline` tagged `man` warned `row tagged man names a path or a session`; `sysctl -w vm.swappiness=10` without a CONFIRM line warned `command may change state ...`; the clean card (placeholder defined in `Details`) gave no warning; exit 0, 0 errors.
- Deck scan of every state-changing-looking row (`sysctl`, `echo`, `rpcdebug`, `journalctl --rotate` and others): all have a CONFIRM line above them; the `crash> mount` row is skipped by design.
- The card-spec edit touches only the Warnings line and states the three lints accurately.
- Authority: AGENTS.md requires human approval for a change to "the card schema or the command tags". The three warnings add no front matter key, no section, no table column and no tag value; `man`, `unverified` and `lab` keep their meaning, and the validator exits as before. They do not change the schema or the tags, so no ADR is needed. The `man` lint does enforce the brief's stricter reading of the tag, which is a policy question (below), not a schema change.

Stays unchecked:
- False negatives of `placeholder-defined`: the markers ` is `, ` names `, ` holds `, `:` also match a use ("`/proc/<PID>/wchan` holds that function name", `<FUNC>` in oops-address-to-source-line). About 4 of the 38 marker-defined placeholders in the deck are uses, not definitions. Left as is: a stricter rule needs a new grammar for definitions.
- `man-tag-evidence` does not see a path inside an option (`--file=/var/log/x`) or a `./<BIN>` word; `PATH_TOKEN_RE` needs a word that starts with `/`.
- `state_changing` does not know package installs (`dnf install`, `zypper install`, `apt install`), `cp`, `rm`, `kdumpctl` verbs. The only deck card with install rows (debuginfo-package-per-family) has a CONFIRM line, so no card is affected today.
- I did not run the lints on cards of a later epic.

## B PI-4 kgrep: approved

Defects found: none that change behaviour. One documentation point: the count is matches, not lines (`grep -c` counts lines). I added two help lines saying so; no code changed.

What I checked:
- `python3 tools/test_kgrep.py`: 10 tests OK (also after my docstring edit).
- Hand comparison at three cached tags (v4.18, v6.1, v6.12): `"Out of memory"` in `mm/oom_kill.c`: kgrep 4, 4, 4 against `grep -o ... | wc -l` 4, 4, 4 (and `grep -c` 4, 4, 4); `oom_reaper`: kgrep 34, 39, 39 against `grep -o | wc -l` 34, 39, 39 (`grep -c` gives 28, 33, 33 lines, which is the matches-against-lines point above). Absent case: `mm/nonexistent.c` printed `absent 0` for all 7 tags, exit 0, summary lists the 7 tags as absent. Regex mode `-E 'oom_\w+reap'` ran, `present 0` at the first tags. Tag order is v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 (version-aware).
- Source read: imports are `argparse`, `re`, `sys` and `pathlib`; no `subprocess`, socket, urllib or http code; no `open` for writing, no `mkdir`; reads with `read_text` only. The default cache path is a constant, not imported from `check-kmsg`. A missing cache or `--cache DIR` gives a message and exit 2 and creates nothing (tested with a missing directory). `git status` shows nothing under `dev/cache`.
- Exit codes: 0 for hit, no hit and absent; 2 for a missing cache, an absolute or `..` path, a bad regular expression.
- Two runs gave byte-identical output.
- `--help` (the module docstring) says `absent` "proves nothing about the kernel source at that release", and the summary line ends with "a boundary between two cached tags is not provable from this output".

Stays unchecked:
- Symlinks inside the cache are followed by `is_file`; the cache is local and trusted.
- Behaviour on a non-UTF-8 kernel file (read with `errors="replace"`, not tested on a real binary-like file).
- `--lines` was only looked at on `oom_reaper` (first 5 line numbers shown), not compared line by line with `grep -n`.

## C PI-1 documents: fixed

Defects found:
- `dev/backlog/templates/dispatch.md` worked example used the real task id T170 (a review task in INDEX) and named T169 (also real), and listed `deck/eval/questions.jsonl` among the files the writer may change, while `writer.md` step 6 has the writer put draft questions under `/tmp/opencode/<LANE>/Q.jsonl` and not into the deck. Fixed in the example only: id `T000 (an example id, not a real task)`; goal `Write one card on <topic>.`; files `deck/cards/vmcore/<card-id>.md, dev/logs/T000.md`; fact sources and context no longer name T169. The three fixed paragraphs were not touched.
- No other defect.

What I checked:
- Fixed paragraphs: the local-only paragraph in `dispatch.md` is byte-identical to the sentence in the task text (string match, found 2 times: fixed block and worked example). The escalation and cleanup paragraphs keep the content of `dev/worker-brief.md` sections 1 and 2 (make no edits, `ESCALATE: <tier> - <reason>`, revert only own changes, delete only own temporary files, list them, never delete pre-existing or tracked files). The brief's section 1 is a shorter paraphrase of the local-only rule (no network of any kind, no installs, no fetch, no push/pull/clone, no remote APIs, no web), not a contradiction. I could not compare the escalation and cleanup paragraphs to the original PI-1 task text; I compared them to the brief and to the rules of my own prompt.
- 550 tokens: stated in `worker-brief.md` section 5 and `writer.md` step 2 as an aim "so review fixes fit under 700"; 700 stays the cap and "split at design time" stays the rule; the validator warns over 600. It does not contradict `dev/card-spec.md` (120 to 700, warning over 600) or AGENTS.md.
- Verdict heading: `reviewer.md` step 3 states `## <card-id>: <verdict>` with `approved`, `fixed` or `rejected`. `tools/taskcommit` line 746 accepts a card when the log text contains `<card>: approved` or `<card>: fixed`, so the heading matches (a `rejected` heading is correctly not accepted).
- Draft retrieval step: ran `python3 tools/export.py --out /tmp/opencode/pir/lane/index.jsonl` (105 records) and `python3 tools/eval.py --chunks ... --questions ... --show-misses` on 3 real questions (recall 1.00); `git status --short deck` empty, `export.py --check` exit 0, and `cmp` shows the temp index equals `deck/index.jsonl`. Both options exist in `--help`.
- Cost log: PROTOCOL says worker figures stay marked `(estimate)` and a human copies provider totals per epic and per tier; decisions item 11 says the same (answered 2026-12-02). `reviewer.md`, `writer.md` and the brief ask for an estimate-marked cost line. Consistent.
- Decisions item 14: T193 exists in INDEX; "19 of 19 cards fixed" matches `dev/logs/T063.md` (19 headings `: fixed`). Item 11 and 14 consistent with PROTOCOL.
- `dev/worker-brief.md` is 49 lines (limit about 60). `dispatch.md` restates no part of PROTOCOL beyond one sentence that PROTOCOL also holds; PROTOCOL now points to `dispatch.md`. `survey.md` and `writer.md` changes ask for the exact `tools/kgrep` command and per-tag result; they agree with the brief section 6.
- No contradiction found between brief, templates and PROTOCOL. `writer.md` runs `export.py --out` while `reviewer.md` forbids `export.py`: different roles, consistent.

Stays unchecked:
- The escalation and cleanup paragraphs against the original PI-1 task text (not available to me).
- Whether dispatchers follow `dispatch.md` in practice; no prompt was built from it.

## Items for the human
- Policy: AGENTS.md says `man` means "tool and flags checked", while the brief section 4 and the new lint say a path row or an `-ex` text stays `unverified`. The 4 flagged cards (oops-address-to-source-line, kdump-capture-chain, kdump-failure-modes, makedumpfile-dump-levels) follow AGENTS.md and fail the brief. Decide whether a path argument to a man-checked tool may carry `man`; the lint follows the brief until you decide. The cards are not edited here.
- 26 `placeholder-defined` warnings stay on 15 cards, mostly a definition paragraph placed after the Commands table. Whether "defined where first used" means before the table is a card-spec question; I left the cards alone.
- Extra lint coverage I did not add (package installs, `cp`, `rm`): add only if you want it.

STATUS: DONE
cost: in=330000 out=42000 (estimate)

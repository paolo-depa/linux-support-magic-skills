# LB3 self-assessment: the lab trial (2026-12-09)

Scope: epic LB3, "the lab trial": the first run of `tools/lab` (the unattended local test lab of ADR 0014) against the real images, over the topics `process-core` (13 cards) and `packages` (5 cards), on `debian` at `debian13` (real) and `rhel` at `rhel9` run on AlmaLinux 9 (stand-in). SLES is out: it needs the human's one-time registration and is the next epic. Steps and commits, all on branch main, 36 commits ahead of origin/main (`git rev-list --count origin/main..HEAD`), nothing pushed. The 12 LB3 commits, real subjects from `git log --oneline 4f1b259~1..HEAD`:

| Step | Commit | Subject |
| - | - | - |
| LB3-1 / G3 | `4f1b259` | LB3-1/G3: trial source list approved and applied |
| LB3-2 | `13ad7d5`, `017c29d`, `b6e8615` | LB3-2x: run the lexical backstop on the rendered command; LB3-2y: drop --memory=512m from container isolation; LB3-2cm: attended first contact, two smoke scenarios and their real results |
| LB3-3 | `ec786e4` | LB3-3: 11 trial scenarios, preflighted and defect-fixed |
| must-fix 16 + 22 | `9ac9bb4` | LB3-MF16+22: keep inherited SIG_IGN for SIGHUP; a null os-release never tags |
| LB3-5 | `3640c7b` | LB3-5: first unattended run, 40 results |
| LB3-6 | `bb0eb09` | LB3-6: triage of the 19 run failures, fix list for LB3-7 |
| LB3-7 | `6a4fed4`, `5b3fbc6` | LB3-7: apply the 10 scenario fixes from the LB3-6 triage; LB3-7: re-run after fixes, 59 results, 0 fail |
| LB3-8 | `f4af3b1` | LB3-8: apply lab tags to 5 family-specific rows (4 rhel, 1 debian) |
| LB3-F1 (closing fix) | `f053124` | LB3-F1: stage dev/lab/results in the whole-deck validator test |
| LB3-4b | none | the split of the 27 `all` rows was done, then reverted and deferred by the human; no commit and no card change remain (section 5) |

Read: `dev/lab/assessment/LB1b.md` (the shape and the open items), `dev/lab/assessment/LB3-triage.md` (all 472 lines), `dev/lab/g3-proposal.md` section 4, both run logs (`/tmp/opencode/lb3-5-run.log`, `/tmp/opencode/lb3-7-run.log`, 63 lines each) and their driver, start, end and exit files, both session files (`dev/cache/lab/sessions/20261209-e1703b89.json`, `20261209-aa81346a.json`), all 99 result files `dev/lab/results/20261209-*.json` (parsed with local `python3`), the five result files behind the tags, the diff of `f4af3b1`, `tools/lab` and `tools/_lib.py` at the cited places, `tools/validate.py` `check_commands`, `dev/lab.md` sections 2, 6, 8, 9 and ADR 0014 as quoted by it. Ran: the unit suite, `tools/validate.py`, `tools/export.py --check` (read-only compare), `git` read-only commands, and `git archive` of `f4af3b1~1` into `/tmp/opencode` for one baseline run of `tools.test_validate` (deleted). Not done: `tools/lab` was not invoked at all (no verb, so no `verify` or `apply --dry-run` either), no VM, container, network. Not re-verified: the real guest outputs behind the runs (only what the result files and the triage doc hold), the contents of `tools/lab` outside the cited lines, and anything in the orchestrator's plan or hand-off that no file holds. Such facts are marked `recalled` below. I wrote no code, card, test or config; the only file written is this one.

## 1. What the trial proved

LB1b section 6 named a first-contact checklist and open findings. CONFIRMED-by-run means a real run exercised it and the file named shows it. NOT-EXERCISED means no run reached it.

| LB1b item | Status | Evidence |
| - | - | - |
| Must-fix 16: inherited `SIG_IGN` for SIGHUP kept | FIXED in `9ac9bb4`; unit-tested, NOT live-exercised | `interrupt_handlers` (`tools/lab` lines 488 to 508): SIGHUP is probed with `SET_SIGNAL(sig, SIG_IGN)` and, when the old disposition was `SIG_IGN`, left alone; SIGTERM and SIGINT are always handled. `dev/lab.md` section 10 text updated in the same commit. The run was detached by a driver script (`/tmp/opencode/lb3-5-driver.sh`, which has no `nohup` in it; that the launch used `nohup` is `recalled` from the task, no file shows it) and ended normally; no terminal close was delivered mid-run, so the inherited-`SIG_IGN` path has only unit-test evidence |
| Must-fix 22: a null os-release never tags | FIXED in `9ac9bb4`; unit-tested, NOT live-exercised | `_build` (`tools/lab` lines 5313 to 5314) forces `tag_eligible` false when `guest` is missing or `os_release_id` or `version_id` is null; `lib._check_lab_eligible` (`tools/_lib.py` lines 351 to 353) rejects `true` with a null value. In the data: every probe read cleanly, all 5 result files behind the tags carry `os_release_id` `almalinux` or `debian` and `version_id` `9.9` or `13`. No null os-release was observed in either run |
| Checklist 1: `restrict=on` leaves the ssh forward working | CONFIRMED for the forward; NOT-EXERCISED for "guest traffic stops" | `tools/lab` lines 3165 to 3174 add `restrict=on` in phase 2. Every VM row ran its command over ssh in phase 2 (95 result files with `host.qemu` set, 87 of them from the two runs). No row tried to reach the network from the guest, so the block itself is still the QEMU manual's word (recalled) |
| Checklist 2: real `_run` loop on real pipes and real ssh | CONFIRMED | all 118 row results of the two runs (59 rows twice) ran through it, VM rows over ssh and container rows over `podman`; the session files hold `error: null` for all 26 scenario outcomes (13 per run) |
| Checklist 2: group kill of a hung child | NOT-EXERCISED | neither session file contains `timeout`, `timed out`, `output cap` or `interrupted`; no step hit its timeout or the 64 MiB ceiling |
| Checklist 3: real `qemu-img info`, `convert -f qcow2`, `create -b`, `snapshot -c` and `-a` | CONFIRMED (info and convert in LB3-2, the rest in the runs) | bases `alma9-genericcloud.qcow2` and `debian13-genericcloud.qcow2` were converted on 2026-12-08 11:11 (`dev/cache/lab/bases`, mtimes; `dev/cache/lab/downloads.log` holds the fetches) and so were not re-converted by LB3-5 or LB3-7. Overlays (`create -b`) were built per VM row; 15 result files record `snapshot: {taken: true, reverted: true}` (`rpm-database` rows `cp -a` and `rpmdb --rebuilddb`, the `gcc -fsanitize` rows of `asan-report-decode`, the `strace` rows of `strace-last-syscalls-before-a-crash`) |
| Checklist 4: QEMU version line against `QEMU_VERSION_RE` | CONFIRMED | `host.qemu` is `11.1.3` in all 95 VM result files (`dev/lab/results`, field `host`); the 18 container results carry `null` as designed |
| Checklist 5: boot time and firmware; does the UEFI fallback fire | CONFIRMED; the fallback NEVER fired | `firmware` is `bios` in all 95 VM results (87 of 20261209, 8 of 20261208) and `null` for containers; `dev/cache/lab/uefi-needed.txt` does not exist. Boot (`up` wall time) 24 to 58 s per VM in the LB3-6 captures (`dev/lab/assessment/LB3-triage.md`, table at line 347) |
| Checklist 6: cloud-init exit codes, `sudo -n`, ssh stderr, `_is_lab_qemu` on the real command line | CONFIRMED | every VM row passed the guest probe (`os_release_id` and `kernel` filled) and ran as root through `sudo -n`; both runs' cleanup left nothing (`notes: ["cleanup: nothing to remove"]` in both session files, `stale: ["no stale vm dirs"]`), and after the runs `dev/cache/lab/vms/` is empty and `pgrep -a qemu` prints nothing, so the tool tore down its own VMs by pid |
| LB1b 17 UEFI first boot, 26 UEFI timing | NOT-EXERCISED | the fallback never fired (above); both stay as in LB1b |
| LB1b 18 container-stop cleanup scope | NOT-EXERCISED | no step timed out or hit the cap, so `_ct_stop` ran only on the normal path; stays as in LB1b |
| LB1b 19 result fsync | NOT-EXERCISED | no kill or power loss; 113 result files, and the validator loaded the 5 behind the tags; stays as in LB1b |
| LB1b 20 qcow2 `data-file` | NOT-EXERCISED | official images, pinned digests; stays |
| LB1b 21 ssh env AST test | not touched | stays |
| LB1b 23 `run --apply` and the export reminder | HIT LIVE (finding 5) | the LB3-8 step hit the predicted gap |
| LB1b 24 signal timing | NOT-EXERCISED | no signal reached either run |
| LB1b 25 64 KiB streaming cap | HIT LIVE (finding 6) | one row cannot see its own text |
| LB1b 27 one VM at a time | RE-CONFIRMED in a new form (finding 2) | `up --keep` does not hold the rule |
| LB1b 11 to 15 | not touched | stay as in LB1b |

## 2. Run data

Two runs of `tools/lab run --all --max-hours 12`, on the same 13 scenarios, 59 rows (pairs of row and target).

| Item | Run 1 (LB3-5) | Run 2 (LB3-7) |
| - | - | - |
| Session | `20261209-e1703b89` | `20261209-aa81346a` |
| Log | `/tmp/opencode/lb3-5-run.log` | `/tmp/opencode/lb3-7-run.log` |
| `doctor` before | exit 0 (recalled from the task; no file holds it) | same, recalled |
| Scenarios, rows | 13, 59 | 13, 59 |
| PASS / NOCHECK / FAIL | 28 / 12 / 19 (log lines; final line `ran 59, pass 28, fail 19 (scenario bug 19, card disagreement 0, environment 0, refused 0), needs approval 0, tags written 0`, log line 63) | 43 / 16 / 0 (final line `ran 59, pass 43, fail 0 (scenario bug 0, ...), needs approval 0, tags written 0`, log line 63) |
| ASSESS (line 62) | `rows_with_check=46 rows_without_check=13 tag_drops=0 elapsed_s=1137` | `rows_with_check=43 rows_without_check=16 tag_drops=0 elapsed_s=1105` |
| Wall time | 07:26:12Z to 07:45:10Z (session file `started`, `finished`), 1137 s | 09:56:59Z to 10:15:25Z, 1105 s |
| Exit | 1 (`lb3-5-run.exit`; scenario failures) | 0 (`lb3-7-run.exit`) |
| STOP, NOTE, TAGS lines, approval stop | none; `stop` null, `requests` empty | none; `stop` null, `requests` empty |
| Result files written | 40 (14 from 2026-12-08 before, 54 after) | 59 (54 before, 113 after); `ls dev/lab/results` shows 14 files dated 20261208 and 99 dated 20261209 |
| Left behind | `vms/` empty and no qemu process (state checked after both runs; the run's own end-of-run note is `cleanup: nothing to remove`) | same |

The PASS count in the final line counts only PASS; the NOCHECK rows are the difference to 59 (28 + 12 + 19 = 59, 43 + 16 = 59).

**The 19 to 0 arc.** Run 1's 19 failures were all scenario bugs (`LB3-triage.md` sections 1 and 2; class counts as the tool printed them), none a card disagreement, so no card text needed a correction and `dev/AUDIT.md` was not touched: `git diff --stat 4f1b259~1..HEAD -- deck skills dev/AUDIT.md dev/adr` lists only the five files of `f4af3b1`. The 10-entry fix list (`LB3-triage.md` lines 447 to 462; applied in `6a4fed4`, 9 scenario files) turned 15 of the 19 into PASS and 4 into intentional NOCHECK (exit_code-only rows): solver row 3 on alma9, asan row 1 on alma9, glibc-malloc row 1 on deb13 and on alma9 (matched pair by pair in the two session files). The two package-history rows were re-targeted to new VM targets `alma9-vm` and `deb13-vm`, and both PASS. No regressions: all 28 run-1 PASS rows passed again (compared by card, row and target in the two session files). The fixes that no capture could test all held on the real images in run 2: `libasan` links (asan rows 1 and 2 on alma9 are NOCHECK and PASS), `/var/log/dpkg.log` exists after the phase-1 install on the VM (package-history row 5 PASS), the nine-argument `systemd-coredump` `core_pattern` lists an entry and the header matches (coredumpctl row 1, both targets PASS), and the `kill -TERM $$` strace fixture yields the signal and closing lines (strace-output-line-formats rows 1 and 2, all four pairs PASS).

**Count reconciliations** (`LB3-triage.md` section 4, re-checked):

| Question | Answer | Evidence |
| - | - | - |
| "41 run ids against 40 result files" | a miscount: 28 PASS + 12 NOCHECK = 40 run ids, set-equal to the 40 files `20261209-*.json` of run 1; no FAIL row gets a result file | `dev/lab.md` line 164 ("a file is written for every run that reached its command and passed, and for failures of class `card disagreement`; other failures live in the session file only"); my own set comparison of run ids and file names (run-1 ids are a subset of the files, run-2 ids too, no id in both, 99 files in all) |
| ASSESS `rows_without_check=13` against 12 NOCHECK lines | the 13th is asan row 1 on alma9: its only check is `exit_code`, it went FAIL, so ASSESS counts it as "without a positive check" but the report prints FAIL | `LB3-triage.md` line 294; run 2 gives 16 = 16 NOCHECK lines, since that row became NOCHECK |

**The 16 NOCHECK rows of run 2.** All intentional: exit_code-only rows (the scenario comment says "tag-ineligible on purpose") or a row whose only checkable text sits out of reach. No row has a positive check that failed.

| Card | Rows (target) | Why NOCHECK |
| - | - | - |
| `package-manager-lock-holder-before-any-delete` | row 1 (deb13, alma9) | `fuser -v`, exit_code only |
| `rpm-database-check-on-a-copy-before-rebuild` | row 3 `cp -a`, row 5 `rpmdb --verifydb`, row 10 `rpmdb --rebuilddb` (alma9); row 9 `dpkg --audit` (deb13) | exit_code only |
| `solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver` | row 3 `dnf check` (alma9); row 4 `dpkg --audit` (deb13) | a clean `dnf check` prints nothing on either stream (`LB3-triage.md` C2), so exit_code only |
| `asan-report-decode` | row 1 `gcc -fsanitize=address` (deb13, alma9) | exit_code only |
| `glibc-malloc-abort-messages-decode` | row 1 `strings -a <LIBC>` (deb13, alma9) | the `free():` text lies past the 64 KiB a step keeps (finding 6) |
| `strace-last-syscalls-before-a-crash` | rows 2 and 3 (deb13, alma9) | exit_code only |

2 + 4 + 2 + 2 + 2 + 4 = 16, equal to the 12 of run 1 plus the 4 former failures.

## 3. Coverage and tags

`dev/lab/g3-proposal.md` section 4 predicted: with only rhel and debian run, no `all` row can earn `lab` (it needs rhel, sles and debian); of the 65 non-`n/a` Commands rows only the 8 `rhel` rows and the 3 `debian` rows could tag. Outcome: `apply` (commit `f4af3b1`, run by LB3-8) wrote exactly 5 `lab` tags, 4 rhel and 1 debian, across exactly 2 cards. The prediction held. The session file `20261209-aa81346a.json` now carries these five lines as its `tags` list (`unverified -> lab` each; put there after the run, not by it); the run's own log line 63 says `tags written 0` because the run was without `--apply`.

| Card | Row | Family | Command | Run id | Target and stand-in |
| - | - | - | - | - | - |
| `package-history-sources-rpm-zypp-dnf-and-dpkg` | 1 | rhel | `rpm -qa --last` | `20261209-3523ffb7` | alma9 (container), stand-in, release `rhel9` |
| `package-history-sources-rpm-zypp-dnf-and-dpkg` | 4 | rhel | `dnf history` | `20261209-e7cc4e6b` | alma9-vm, stand-in, release `rhel9` |
| `package-history-sources-rpm-zypp-dnf-and-dpkg` | 5 | debian | `grep " install " /var/log/dpkg.log` | `20261209-b521293d` | deb13-vm, real, release `debian13` |
| `rpm-database-check-on-a-copy-before-rebuild` | 1 | rhel | `rpm --eval '%_dbpath %_db_backend'` | `20261209-f602b9aa` | alma9 (vm), stand-in, release `rhel9` |
| `rpm-database-check-on-a-copy-before-rebuild` | 7 | rhel | `rpm --dbpath <COPY> -qa` | `20261209-33acecf7` | alma9 (vm), stand-in, release `rhel9` |

Evidence: the Commands tables of both cards in `f4af3b1`, the `lab_record` lines it added (3 ids and 2 ids), and the five result files: each is `mode: lab`, `tag_eligible: true`, `guard: {positive_check: true, passed: true}`, one passing `regex` check, `fixture: natural`, `guest.os_release_id` `almalinux` (version `9.9`) or `debian` (`13`), `previous_tag: unverified`. The four rhel tags rest on AlmaLinux 9 results, so stand-in counting is confirmed in practice (ADR 0014 decision 8): `_lab_need` in `tools/_lib.py` (line 236) keys on the result's release (`rhel9` maps to family rhel), not on the target's `stand_in` flag.

Why nothing else tagged:

| Rows | Count | Why |
| - | - | - |
| `rhel` rows, exit_code-only | 4 | `cp -a <DBDIR> <COPY>`, `rpmdb --verifydb --dbpath <COPY>`, `rpmdb --rebuilddb` (rpm-database rows 3, 5, 10) and `dnf check` (solver row 3): NOCHECK, no positive output check, so the ADR 0014 decision-2 guard makes the result tag-ineligible. 4 tagged + 4 here = the 8 rhel rows of G3 section 4 |
| `debian` rows, exit_code-only | 2 | `dpkg --audit` in `rpm-database-check-on-a-copy-before-rebuild` (row 9) and in `solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver` (row 4): NOCHECK, and already tagged `man`. 1 tagged + 2 here = the 3 debian rows |
| `all` rows (27 across 10 cards) | 27 | they need a passing run per family; sles is missing, so `apply` writes nothing for them (the results exist and wait) |
| `sles` rows | 10 | no SLES image in the lab |
| `fixture = "injected"` rows of `strace-output-line-formats` | 3 | policy (finding 8) |
| core-opening and `gdb>` rows | 17 | deferred, no core fixture (section 5) |

Deck state after the tags. `f4af3b1` changed 5 files: the 2 cards, their 2 skill reference copies and `deck/index.jsonl` (16 insertions, 12 deletions; `git show --stat f4af3b1`). `apply` wrote only the 2 cards; `tools/build.py` and `tools/export.py` were run after it (finding 5). Now: `tools/validate.py` ends `211 cards, 20 skills: 0 errors, 2 warnings` (the two warnings are the old state-change heuristics on `kernel-module-identity-vermagic-modinfo-and-module-symvers` and `stuck-process-first-split-by-state-letter-and-syscall`) and `tools/export.py --check` prints `211 records OK: deck/index.jsonl`. The validator did re-check the evidence: it loaded the five result files and matched each row fingerprint (an error would have named `run tools/lab apply --refresh`). In `deck/index.jsonl` the two cards carry 3 and 2 `| lab |` cells.

## 4. New findings from the real runs

Not in LB1b. Numbered 1 to 9 here (LB1b numbers are always written "LB1b NN"). 1 to 8 come from the trial narrative and are checked below; 9 was found while re-running the checks and is fixed in `f053124`.

| # | Severity | Where | Finding | Evidence |
| - | - | - | - | - |
| 1 | must fix before any next run (no teardown path) | `tools/lab` `destroy`, `up`, `stale_vms`; `dev/lab.md` section 8 | `up --keep` leaves a VM that no documented verb removes. `destroy <vm>` refuses a running kept VM (`qemu pid ... is running; stop the VM, or run destroy --stale`, line 6026) and `destroy --stale` skips every dir holding a `keep` file (`stale_vms`, line 6137), so it prints "no stale vm dirs". Either add a teardown for kept VMs (the guest poweroff code exists: `REMOTE_POWEROFF`, line 3018) or document the poweroff step in `dev/lab.md` section 8 | `LB3-triage.md` T2 open question 1 (line 466): the LB3-6 captures stopped each kept VM with `sudo -n systemctl poweroff` over ssh and then ran `destroy` |
| 2 | note (re-confirms LB1b 27) | `tools/lab` `live_vm` (line 3329) | `up --keep` does not enforce one VM at a time: the owner pid of a kept VM is dead, so `live_vm` (which looks at owner pids) does not see it. Two kept VMs ran for about a minute, idle, nothing timed on them. The unattended `run` loop still serializes; the gap is the attended verb only | `LB3-triage.md` lines 350 and 466 |
| 3 | should fix (design decision) | `dev/lab.md` section 6 (line 164); `tools/lab` `make_step` (line 1023) | A failed command step's output is not persisted: a result file is written for passes and `card disagreement` only, and the session file keeps one reason line (`check regex no match`, `exit code N`). The LB3-6 triage therefore needed attended captures (boot guests, re-run commands) before a fix could be written for 13 of the 19 rows (groups B and C of its summary, 9 + 4; the strace-output rows of group A took one more capture, C8, to confirm). The task brief said 14; I count 13 in `LB3-triage.md` lines 14 and 15. Decision: keep a bounded excerpt, exit code, `truncated` flag and byte counts of a failed step in the session file (step records in results already carry `excerpt`, line 113) | `LB3-triage.md` line 5 (the honest limit), section 3 CAPTURE (lines 207 to 282, items C1 to C8) and the T2 table (line 347, 8 VMs) and open question 5 (line 470), which lists what the persisted record would and would not have resolved |
| 4 | note (semantics decision) | `tools/validate.py` `check_commands` (lines 439 to 441) | After the 5 tags `verified:` is still `unverified` on both cards, because the validator requires `verified` to equal the lowest tag used (`lib.TAGS = [unverified, man, lab]`, `_lib.py` line 44) and the untouched `sles` rows are `unverified`. A card with 3 `lab` rows reads `verified: unverified`. Intended ("the weakest claim on this card") or a display bug is a human decision; the validator enforces the current reading | `f4af3b1` diff: `verified: unverified` unchanged in the context lines of both cards |
| 5 | should fix | `tools/lab apply`; `tools/validate.py`; `AGENTS.md`; `dev/lab.md` section 2 | `apply` writes only the cards; `deck/index.jsonl` (via `tools/export.py`) and the skill reference copies (via `tools/build.py`) go stale, and `tools/validate.py` checks the reference copies (lines 505 to 535) but has no index check, so a stale index passes validation. The LB3-8 step hit this (LB1b finding 23's reminder, live): its plan named 2 changed files, the real change set was 5. `AGENTS.md` says "run `tools/validate.py`, then `tools/export.py`" after a card change but does not name `tools/build.py`. Close it with a `validate.py` check against a fresh render (`tools/export.py --check` already does the compare) or with the three-tool reminder in `dev/lab.md` section 2 and `AGENTS.md` | `git show --stat f4af3b1` (5 files); `grep index.jsonl tools/validate.py` finds nothing; `tools/export.py` header line 6 (`--check`) |
| 6 | note (confirms LB1b 25 with bytes) | `tools/lab` `STEP_READ_MAX_BYTES` (line 69) | A step keeps 64 KiB (65536 bytes) per stream and checks run on the kept bytes. In `glibc-malloc-abort-messages-decode` the row `strings -a <LIBC>` needs the `free():` strings, which start at byte 129750 (deb13, output 166689 bytes) and 123842 (alma9, output 429679 bytes); 0 of them lie in the first 65536. The text matches the check exactly, so no regex can help; the row was demoted to exit_code-only (tag-ineligible). A future card that needs text past 64 KiB of a shared object cannot be checked as-is. A per-row cap above about 150 KiB would be the cleaner fix, a human decision (tool and `dev/lab.md`) | `LB3-triage.md` C7 table (lines 428 to 437), entry 8 (line 458) and open question 4 (line 469) |
| 7 | planning note, no code | the LB3 plan | The duration estimate was off by about 5 times: the plan estimated 1.5 to 3.5 h for the first unattended run (`recalled`; no repo file holds the plan), it took 19 min (`elapsed_s=1137`, run 2 `1105`). Cause: container targets need no boot, both qcow2 bases were cached from LB3-2, most steps are sub-second (`outcomes[].elapsed_s` in the session files: 2 s for an all-container scenario, 209 s the longest one in run 1). `--max-hours 12` is far above need; nothing came near any cap. Size future unattended runs from about 20 min, plus the one-time SLES registration | session files; run logs line 62 |
| 8 | note (standing policy) | `strace-output-line-formats` (3 rows); `tools/lab` `_injected_covers` (line 6994) | The three rows carry `fixture = "injected"`, so `apply` reports them as `skipped injected` (line 6990) and they earn no `lab` tag until a human decides otherwise (`dev/adr/0014-lab-runs-and-lab-tag.md` line 87: "Rows that need an injected fake kernel log line get no `lab` tag until the human decides otherwise"). Run 1 failed their rows 1 and 2 (a fixture bug, not the policy; section 2) and row 3 passed; in run 2 all three PASS. So only the tag is withheld. This is a policy to revisit, not a defect | `dev/lab/scenarios/process-core/strace-output-line-formats.toml` (lines 45, 63, 81); run 2 log |
| 9 | FIXED in `f053124` (was: must fix before the next commit) | `tools/test_validate.py` `ValidatorTest.setUp` (line 35) | The unit suite was red at `f4af3b1`. `setUp` copies `tools/*.py` and `deck/cards/` into a temp tree but not `dev/lab/results/`, so since the real deck holds `lab` rows (`f4af3b1`) every test that validates the whole deck fails with `result file missing; run tools/lab apply --refresh` and `no result in lab_record carries this row's fingerprint`. 11 of 61 tests fail: `test_artifact_live_accepted`, `test_artifact_log_accepted`, `test_every_topic_in_its_folder_passes`, `test_family_row_repeating_all_command_warns`, `test_lints_warn_without_changing_the_exit_code`, `test_man_tag_with_path_warns`, `test_mixed_table_with_different_commands_is_quiet`, `test_placeholder_used_before_defined_warns`, `test_six_cards_pass`, `test_state_change_without_confirm_warns`, `test_tokens_between_600_and_700_is_quiet`. The validator itself is right (`tools/validate.py` on the real tree: 0 errors). Fix: copy `dev/lab/results/` into the temp tree in `setUp` (or point the validator's results folder at the real one, as the tests already can: `validate.py` line 41), then re-run; fixed in `f053124` (a guarded `copytree` of `dev/lab/results/` in `setUp`) and the suite is green again | the checks table in section 5: `tools.test_validate` alone `Ran 61 tests ... FAILED (failures=11)`; the same suite on the tree of `f4af3b1~1` (extracted with `git archive`) `Ran 61 tests ... OK` |

Why the non-obvious ones.
- Finding 3 is a design decision, not a bug. The cost of the current design is measured: 8 capture items on 8 VMs, about 20 minutes of attended work (10:16 to about 10:35 on 2026-12-09, `LB3-triage.md` line 343). The rows it would not have solved are named in open question 5 (coredumpctl: the cause lived in the journal, not in step output; glibc: only the `truncated` flag and the byte counts show the cap).
- Finding 4: both readings are defensible. Keeping the validator rule means `verified` stays a floor; changing it may touch the card schema (`dev/card-spec.md`), and AGENTS.md puts a schema change behind a human-approved ADR.
- Finding 5: the gap is an ordering of tools, not a wrong tag. The tags in the cards were right; the index and the copies lagged until `export.py` and `build.py` ran, and the validator could not have caught the index. That is why it counts as should fix.
- Finding 9 is a test-fixture gap that the first real `lab` tag exposed. It was not visible earlier because no card carried a `lab` tag. The fix (a guarded `copytree` of `dev/lab/results/` in `setUp`, `f053124`) landed before this file was committed; the suite is green again at the close of the epic.

## 5. Deferrals and open items

- **The `all`-row split (LB3-4b).** Done, then reverted and deferred by the human: 8 of the 10 cards would exceed the 700-token cap (over by about 22 to 134 tokens each) plus 4 stale skill reference copies (`recalled`; the figures come from the task brief and the reverted work left no file, and the final diff shows no card change). Two paths, both a deliberate review-gated task (text edit of cards, ADR 0014 amendment of 2026-12-05): (a) an authorized trim of non-essential filler so the three-way `rhel`+`sles`+`debian` split fits under 700, or (b) a design-split of the 8 over-limit cards into two each. It does not block the tags of this trial (no `all` row can tag without SLES anyway); it blocks tagging the `all` rows later, and SLES has to come first.
- **9 core-opening rows and 8 `gdb>` session rows** (G3 section 4): deferred to a core-fixture epic (no vmcore or core fixture in v1; `gdb -batch` on a made core is the likely shape).
- **SLES.** The human's one-time registration is the first step of the next epic (ADR 0014 decision 8). Until then AlmaLinux stands in for rhel and no `all` or `sles` row can tag.
- **`dev/logs/N5-E.md`.** Untracked, belongs to another task, kept out of every LB3 commit. Not LB3 output.
- **The LB3-8 plan gap.** The plan for `apply` predicted 2 changed files, the real set was 5 (finding 5). A process note: the step that changes a card must run `apply` or the edit, then `tools/build.py`, `tools/validate.py`, `tools/export.py`.
- **Findings 1 to 8** of section 4 stay open; finding 9 is fixed in `f053124`; none changed a card.

### Checks, tests, validation, protected trees

Run twice: first at HEAD `f4af3b1` (the red rows below, finding 9), then again after the fix `f053124` (the green rows), with only the untracked `dev/logs/N5-E.md` besides this file:

| Item | Result |
| - | - |
| Command | `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tools.test_lab tools.test_validate` |
| both together | `Ran 733 tests in 10.482s`, `FAILED (failures=11)` (not `OK`: see finding 9) |
| both together, after `f053124` | `Ran 733 tests in 10.271s`, `OK` (re-run for this file; <X> = the real time from step 0) |
| `tools.test_lab` alone | `Ran 672 tests`, OK, about 7.0 s (LB1b: 663; +9). One run (the first `tools.test_lab`-only run) gave `FAILED (errors=1)` and I did not capture the test name; 17 later runs (1, then 4, then 12 in a loop that stops at the first failure) were all OK. Not reproduced, not explained |
| `tools.test_validate` alone | `Ran 61 tests`, `FAILED (failures=11)`, about 3.2 s (LB1b: 56; +5). All 11 are the `result file missing` family of finding 9 |
| `tools.test_validate` alone, after `f053124` | `Ran 61 tests`, OK |
| baseline for finding 9 | the tree of `f4af3b1~1` (`5b3fbc6`), made with `git archive` of `tools deck/cards dev/lab/results` into `/tmp/opencode`, deleted afterwards: `tools.test_validate` `Ran 61 tests`, OK |
| `python3 tools/validate.py` | `211 cards, 20 skills: 0 errors, 2 warnings` |
| `python3 tools/export.py --check` | `211 records OK: deck/index.jsonl`, exit 0 |
| `git log --oneline` | the 12 LB3 commits match the subjects in the Scope table; `git rev-list --count origin/main..HEAD` is 36 |
| `git status --short` (before this file was written) | `?? dev/logs/N5-E.md` only; that file belongs to another task and is in none of the LB3 commits |
| `git diff --stat 4f1b259~1..HEAD -- deck skills dev/AUDIT.md dev/adr` | 5 files, 16 insertions, 12 deletions: the two cards, two reference copies and the index of `f4af3b1`; no AUDIT or ADR edit, no other card edit |
| size | `tools/lab` 7,481 lines (LB1b: 7,461); `tools/test_lab.py` 9,732 lines (LB1b: 9,573) |
| `dev/cache/lab/` | git-ignored; read only; `vms/` empty, no `qemu` process |
| bytecode | none written by me (`-B`); `tools/__pycache__/` is git-ignored and dates from 4 to 9 December before this task |

## 6. Verdict

The trial's purpose is met: `tools/lab` ran unattended end to end on two real families (debian13 on the real image, rhel9 on AlmaLinux 9), twice, in about 19 minutes each, with no stop rule firing, no approval stop, no leftover VM and no regression between the runs. Every one of the 19 failures of run 1 was a scenario bug and none a card disagreement, so no card text needed a correction and no `dev/AUDIT.md` entry was needed; the 10 scenario fixes took run 2 to 43 PASS, 16 intentional NOCHECK and 0 FAIL. The tag writer worked on real results: 5 `lab` tags (4 rhel on the AlmaLinux stand-in, 1 debian), matching the G3 prediction, each re-checked by the validator against its result file (`validate.py` ends 0 errors). Two weaker points: must-fix 16 and 22 are unit-tested only (no terminal close, no null os-release occurred); and the test suite was red at `f4af3b1` because of a fixture gap the first tags exposed (finding 9), fixed in `f053124` before this file was committed, with the suite green again at the close of the epic.

| Gate | Must fix |
| - | - |
| Before the SLES epic and before any next `run` | Must fix: finding 1 (a teardown path for `up --keep` VMs, or the poweroff step documented in `dev/lab.md` section 8). Should fix: finding 3 (persist a bounded failed-step excerpt in the session file), finding 4 (decide the `verified` semantics), finding 5 (close the index gap with a `validate.py` check against a fresh render, or add the `tools/build.py` and `tools/export.py` reminder to `dev/lab.md` section 2 and `AGENTS.md`). Text only: none blocking |
| Before any SLES run | The human's one-time SLES registration (not a code gate) |
| Before tagging the `all` rows | The `all`-row split (section 5), after SLES results exist |

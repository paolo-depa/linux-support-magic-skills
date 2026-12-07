# LB1 self-assessment: `tools/lab` (2026-12-07)

Scope: epic LB1 plus LB2-1. Read: ADR 0014, `dev/lab.md`, all of `tools/lab`, the lab parts of `tools/_lib.py` and `tools/validate.py`, the structure of `tools/test_lab.py`. Ran: the unit suite, `tools/validate.py` (211 cards, 0 errors), `tools/lab --help`. The backlog has no LB rows, so plan weights come from `dev/lab.md` section 11 and the task text. Nothing ran against a VM, container or network.

## 1. Planned versus done

`tools/lab` has 6,400 lines (325 functions); `tools/test_lab.py` 6,954. Tests: 455 methods in `test_lab.py` (487 runs; 32 are inherited by subclasses), 45 in `test_validate.py`, 817 in the whole suite, all green in 45 s. Per-slice counts are by test class, so approximate. Nothing is committed (both files are untracked), and `tools/lab` has mode 0644, so `tools/lab doctor` fails with "permission denied".

| Task | Tier | Escalated or split | Outcome | Tests |
| - | - | - | - | - |
| LB1-2 parsing, fingerprint, guard, classifier, results, verify | medium | no | done | 54 |
| LB1-3 (one task) | medium | refused, split into a, b, c | n/a | 0 |
| LB1-3a doctor, sources, approvals, caps | medium | no | done | 38 |
| LB1-3b fetch | medium | no | done | 35 |
| LB1-3c security core | medium, then high | medium escalated; human moved it to high | done | 101 |
| LB1-4a (one task) | medium | refused, split | n/a | 0 |
| LB1-4a1 VM builders | medium | no | done | 26 |
| LB1-4a2 (one task) | medium | refused, split into i, ii, iii | n/a | 0 |
| LB1-4a2-i start_vm, wait_ready | medium | no | done | 21 |
| LB1-4a2-ii run_step, console cap | medium | no | done | 22 |
| LB1-4a2-iii guest packages | medium | no | done | 15 |
| LB1-4a3 stop_vm, hooks, phases, up, collect | medium | no | done | 26 |
| LB1-4b1 container runner | medium | no | done | 24 |
| LB1-4b2 stale cleanup, lock, exit 127 | medium | no | done | 19 |
| LB1-5a run_scenario | medium | no | done | 22 |
| LB1-5b run loop, report | medium | no | done | 25 |
| LB1-5c apply, record, verify --bases | medium | no | done | 27 |
| LB2-1 validator | medium | no | done | in the 45 |

`base --register` is a deliberate stub (LB8).

## 2. Claims

| | Verdict | Evidence |
| - | - | - |
| (a) only `apply_cards`/`write_card` writes a card | CONFIRMED | `write_card` has one caller, `apply_cards` (AST test `test_static_only_apply_calls_write_card`); `rewrite_card` returns text only; every other write goes to `dev/cache/lab`, `results/` or `requests.txt`. `test_every_verb_write_target` runs every other verb and sees no card write. |
| (b) never writes `approvals.txt` or `sources.txt` | CONFIRMED | `paths.approvals` and `paths.sources` reach only `load_approvals` and `load_sources`; the append targets are `requests.txt` (`append_request`) and `downloads.log` (`log_download`), both through `append_line` (O_NOFOLLOW, single link). No test compares the file bytes, as design case 7 asked. |
| (c) qemu/qemu-img via `guarded_argv`, podman via `podman_argv` | CONFIRMED | Every `RUN`, `SPAWN`, `run_checked` and `_quiet_podman` call takes a builder result. `StaticInvariantTest` checks this by AST. `xorriso`, `ssh-keygen` and `ssh` have their own fixed builders. |
| (d) no card command in an argv | CONFIRMED | VM: `script_text` goes to `RUN(input=...)`; `ssh_argv` accepts only `REMOTE_COMMANDS`. Container: the script is a 0400 file mounted at `/lab-step.sh`; argv is `bash /lab-step.sh`. Other scenario text in an argv: package names (`PACKAGE_NAME_RE`), `collect` paths (`COLLECT_PATH_RE`), both strict. Test `test_no_argv_holds_card_text`. |
| (e) no card command on the workstation | CONFIRMED | No `host` kind (`KINDS`); the classifier refuses others. Card text reaches only `run_step` (ssh into the guest) and `run_container_step`. |
| (f) no positive check, no `tag_eligible` | CONFIRMED in the tool, PARTLY in the validator | `evaluate` sets `tag_eligible` only with a passing `regex` or `field` check; `_build` forces false for claims and injected rows; `check_result` demands `guard.passed` for mode lab. But `lib._check_lab_result` (what the validator runs) never reads `guard` or `checks`, so a result with `tag_eligible: true` and no check passes the validator. Hand results skip the guard by design. |
| (g) `lab_coverage` and the validator agree | CONFIRMED | `validate.check_lab` and `plan_raise`/`plan_refresh` all call `lib.lab_coverage`, `lib.row_fingerprint` and `lib.load_lab_result`. Backtick differences cancel because normalization removes all backticks. Limit: see (f). |
| (h) tests reach no process, socket or network | CONFIRMED | Test classes patch `Popen` and `socket`. I also ran all 487 tests under a wrapper blocking `Popen`, `subprocess.run`, `socket.socket`, `create_connection`, `getaddrinfo`, `urlopen`, `os.kill`, `os.system` and `fork`: all passed, zero blocked calls. Wrapper deleted. |

## 3. Security review of `tools/lab`

Protected bases are the strongest part: `guarded_argv` resolves every path, matches by real path, (device, inode) and file name, allows only the forms of 7(f) and emits the resolved path; `seal_base`, `make_pristine`, `check_deletable` and `destroy_vm` follow no link and never touch a protected or pristine file. I found no way to write a protected base. Findings:

| # | Severity | Where | Finding |
| - | - | - | - |
| 1 | must fix before first run | `SSH_OPTIONS`, `ssh_argv`, `collect_argv` | `ssh` reads the user's `~/.ssh/config` and keeps `SSH_AUTH_SOCK`. A `ForwardAgent yes` there hands the agent to a guest where card commands run as root. Add `-F /dev/null`, `ForwardAgent=no`, `ClearAllForwardings=yes`, `IdentityAgent=none`, `ControlPath=none`, `LogLevel=ERROR`. |
| 2 | must fix before the first scenario with `setup` or packages | `prepare_guest`, `_load_step` (`setup`) | `setup` commands run as root in phase 1 with open network and no check. A scenario can `dnf install` or `curl` anything and skip `approvals.txt`, which defeats ADR decision 7. Refuse package-manager, download and `git` words in `setup`, or run `setup` in phase 2. Phase 1 also reaches host loopback services at 10.0.2.2. |
| 3 | must fix before the first tag | `_approve`, `_result_target`, `_build` | The scenario's target `family` and `release` are not compared with the image row, and `guest` is never filled. A Debian image declared as `rhel9` would give `rhel` coverage. Compare with the row; record `uname -r` and os-release. |
| 4 | should fix | `make_base` | `qemu-img convert` has no `-f qcow2`: format probing of a downloaded file, and a backing-file reference in an untrusted image is read. Add `-f qcow2`; refuse a backing file seen by `qemu-img info`. |
| 5 | should fix before unattended runs | `_run`, `run_step`, `run_container_step` | `capture_output=True` holds all output in memory until the 600 s timeout, then cuts at 64 KiB. A command that prints fast can exhaust RAM. Stream with a cap and kill. |
| 6 | should fix | `run`, `main` | No SIGTERM or SIGHUP handler (lab.md section 10 promises one). A killed `run` leaves QEMU alive until the next `run` or `up` calls `destroy --stale`. |
| 7 | should fix | `_is_lab_qemu`, `_signal_vm` | The "is this our qemu" test is a substring of the vm dir in `/proc/PID/cmdline`. Also require argv[0] to be `qemu-system-x86_64`. |
| 8 | should fix | `check_caps`, `overlay_over_cap` | Defined, never called: the 4 GiB overlay cap is not enforced; free disk is checked once per scenario. Check after each step. |
| 9 | should fix | `start_vm`, `_make_script_dir` | The vm or ct dir exists before `owner.pid`; a second tool process running `destroy --stale` in that window deletes it. Write `owner.pid` first, or add one global lock. |
| 10 | should fix | `lib._check_lab_result` | Validate guard against `checks` (see claim f). |
| 11 | note | `run_check` | A scenario regex can backtrack without limit; no watchdog. |
| 12 | note | `free_port`, `SSH_OPTIONS` | The port is probed, closed, then bound by QEMU; `StrictHostKeyChecking=no`. A local user could answer on it. Single-user workstation, so accepted. |
| 13 | note | `record`, `apply` | The terminal gate is satisfied by an agent with a pty; only the Hard stops rule stands, as the ADR says. |
| 14 | note | `prepare_container_image`, `sums:` | The prep container has network but no `--cap-drop` or limits. The `sums:` checksum file is unsigned: pin a `sha256:` after the first reviewed fetch. |
| 15 | note | `Guard.mentions`, registry | A base named `overlay` would block every start. The registry holds the inode, so a restored cache gives `STOP protected`; recovery is an undocumented human edit. |

Key handling is sound: per-run ed25519 key, 0700 dir, 0600 files, never copied, console and collected files refused if they hold a private key marker, key removed by `destroy`. The install flow (`require_item`, approvals reloaded per scenario, one request line, exit 4) works for packages; finding 2 is its only hole. `restrict=on` appears only in phase 2 (golden argv test); that it leaves `hostfwd` alone is recalled, not checked, and the `route-cut` fallback was not built.

## 4. Readiness: assumptions no stub could prove (likeliest first)

| # | Assumption | Cheap check first |
| - | - | - |
| 1 | `cloud-init status --wait` exits 0 or 127. Recent cloud-init exits 2 for "done, recoverable errors"; `wait_ready` then fails with `environment`. | Boot once by hand, run `cloud-init status --wait; echo $?`. Plan to accept 2. |
| 2 | Debian 13 genericcloud and AlmaLinux 9 boot with SeaBIOS under `q35`. | Boot with `-serial mon:stdio` and read the console. Correction to the host probe: `/usr/share/qemu/ovmf-x86_64-4m.bin` ships with the qemu package, so a UEFI fallback needs no install (human decides). |
| 3 | Ssh is ready within 180 s with `restrict=on` from the first boot (cloud-init may probe other datasources first); `users:` without a default user works. | Time the first boot; `ssh lab@...` then `sudo -n true`. |
| 4 | `sudo -n systemctl poweroff` and `sudo -n head` work for `lab`; no `requiretty`. | `sudo -n true` over ssh, once per family. |
| 5 | Ssh stderr is clean. `Permanently added ...` and sudo hostname warnings reach `stderr`, which `stderr` and `both` checks read. | Run `ssh ... true` and look at stderr. Add `LogLevel=ERROR` (finding 1). |
| 6 | `qemu-img create -b`, `snapshot -c`, `snapshot -a` work on an overlay, and the registry check survives them. | Run the three argv on 1 MB images in `/tmp/opencode`, no VM. |
| 7 | `restrict=on` leaves the ssh forward working and blocks guest outbound traffic. | In phase 2: ssh works, guest `curl` fails. |
| 8 | Install script: `apt-get`/`dnf` finish within 600 s; `DEBIAN_FRONTEND` is exported inside the script (it is). | Run `install_script` text by hand once per family. |
| 9 | Podman rootless accepts `--read-only`, `--tmpfs /tmp`, `--cap-drop=all`, `--pids-limit`, `--memory`; `rpm -qf` works on a read-only root. | One `podman run` with the exact flags. The host has SELinux off, so `:Z` is inert here. |
| 10 | AlmaLinux `CHECKSUM` is the BSD layout the parser reads (it is); mirrors redirect to https; sizes fit 3072 MiB. | `curl -s URL \| head`, by the human. |
| 11 | A 30-minute scenario cap holds for setup plus several state-changing rows (each costs two reboots). | Time one row. |
| 12 | KVM: `/dev/kvm` is 0666 and the user is in `kvm`. Confirmed on this host. | `tools/lab doctor`. |

Also: `dev/lab/sources.txt` has no rows, and `test_repo_sources_file_has_no_rows` pins that; LB3 must change both. `uefi-needed.txt`, which `doctor` reads, is written by nothing.

## 5. Design deviations and open decisions

| Item | Needs a human? |
| - | - |
| `guest` fields and `host.qemu` always null in results; ADR decision 1 says kernel is recorded | No: fix (finding 3) |
| `run` never calls `apply`, so the morning report says "tags written 0"; ADR decision 9 says the report lists tags | Yes: chain `apply` into `run`, or change the text |
| `setup` commands in the network phase bypass the source list | Yes: choose finding 2's remedy |
| Checksum trust: `sums:` is trust on first fetch | Yes: pin policy |
| UEFI fallback from the qemu-shipped OVMF | Yes (ADR: the human decides) |
| `protected.txt` has an extra `inode` field; no `NOCHECK` line in the design; a container target takes no `setup` | No: update `dev/lab.md` |
| SIGTERM handler, overlay cap, `route-cut`, `uefi-needed.txt` writer not built | No: tasks |
| Stand-in counts as the release; `LAB_RELEASES_PER_FAMILY = 1`; injected rows skipped; one registered overlay at a time | No: decided, stand |
| `base --register` stub | No: LB8 |
| Hand `record` gate is a pty check | No: stands, with the rule |

## 6. Weight and plan

`dev/lab.md` planned four medium build tasks (LB1-2 to LB1-5), 8 points. LB1 became 14 build tasks (13 medium, 1 high, 29 points), plus LB1-1 (3) and LB2-1 (2), plus four wasted dispatches (3 refusals, 1 escalation, about 1 point each): about 38 points against the 16 planned, 2.4 times, and 3.5 times the build task count. The 16 cannot be rebuilt from the repo.

Medium workers finished tasks of one concern (about 250 to 450 lines of code plus tests) and refused or escalated bigger ones.

**Rule.** A medium task is one concern (one verb, or one function cluster), at most about 400 lines of code with its tests, no new file-system or process boundary. Anything that touches argv, signals, permissions, links or approvals is high. A task that says "slice" or lists more than three functions is split before dispatch. Real-host work is attended and gets a fix-up reserve.

**Re-weighting LB3 to LB10** (I cannot see their content; these are factors): multiply each planned medium build slice by 2 to 3 tasks (4 to 6 points). Add a first-contact reserve of 6 points (two high fix-ups, two medium) to LB3 and to LB8, the epics that first run a real VM and a real SLES. A scenario-authoring slice is one medium task per about three cards. Net: expect LB3 to LB10 to cost about 2.3 times their stated weights.

**Foreseeable branches:** ssh hardening and `cloud-init` exit code (low, 2 points); guest and host recording plus target check (medium); `setup` lint (low); streaming output cap (medium); signal handler and global lock (high); UEFI fallback (medium); `run` chained to `apply` (medium); fixing `sources.txt` and its test (low); card splitting of `all` rows (text edit, review gate); `base --register` console (high, LB8); `crash>` and `gdb>` rows with vmcore fixtures (new epic).

## 7. Verdict

Every claim in section 2 holds, except a gap in the validator (f) and in the evidence recorded (finding 3). `tools/lab` is **not yet ready** for LB3-2. Blocking before the first boot: (1) ssh isolation (finding 1); (2) `chmod +x tools/lab`; (3) accept cloud-init exit 2 in `wait_ready` (or prove it unneeded in the first manual boot); (4) rows in `sources.txt` and the pinning test updated, with the `sums:` policy decided; (5) the `qemu-img` pre-flight on tiny images. Blocking before any scenario with packages or `setup`: finding 2. Blocking before the first tag: findings 3 and 10, and the `apply`-in-`run` decision. Before unattended runs: findings 5 to 9. Everything else can wait.

*Process note: I ran `git status` and `git log` once each by mistake, read-only; no other git command.*

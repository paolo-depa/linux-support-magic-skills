# Lab design: `tools/lab` (task LB1-1)

Design for `tools/lab`, the lab tool of ADR 0014 (`adr/0014-lab-runs-and-lab-tag.md`; it binds this page). Terms: **lab** (the local, unattended, VM-based test environment), **lab tool** (`tools/lab`), **lab run** (one run of one command row on one target). Host facts (probe of 2026-12-05): bare metal, 16 cores, 30 GiB RAM, about 112 GiB free, `/dev/kvm` usable by the user, podman 6.2 rootless, qemu 11.1.3, xorriso and ssh present; `cloud-localds`, `genisoimage` and UEFI firmware missing. Python 3.13, standard library only (`tomllib` allowed). Files: `tools/lab` (no extension), helpers in `tools/_lib.py`, tests in `tools/test_lab.py`.

## 1. Purpose, non-goals, isolation rule

**Purpose.** Run a card's commands in a VM or container with the family's own userland, check the output against a declared expectation, record the evidence, and write the tag `lab` when the evidence holds.

**Non-goals.** No real hardware (GPU, BMC, SES, InfiniBand, physical disks); no proof that a card's explanation is true; no libvirt, UEFI, root or workstation service; one VM at a time; no session rows (`crash> `, `gdb> `) in v1 (they need a vmcore or core fixture; later epic).

**Isolation rule** (ADR decision 6), enforced by a classifier before any run. Every `[[row]]` declares `kind`, `changes_state` and `kernel_dependent`; a missing one is exit 2. Refusals are exit 1, class `refused`:

| Condition | Why |
| - | - |
| `kind` is not `container` or `vm` | no `host` kind exists; a card command never runs on the workstation |
| `container` and `changes_state = true` | state change needs a VM with a snapshot |
| `container` and `kernel_dependent = true` | the answer depends on the kernel |
| `container` and the card has `risk` above `read-only` or a `CONFIRM WITH HUMAN:` line in Commands | that line belongs to the section, not to a row, so every row of the card may change state |
| `container` and the command hits the lexical backstop | words implying state or kernel: `/proc`, `/sys`, `sysctl`, `dmesg`, `journalctl -k`, `systemctl`, `mount`, `ulimit`, `uname`, `lsmod`, `kill`, `rm`, `>`, `tee` (a constant in the tool) |
| `changes_state = true` on a card with `risk: read-only` | scenario and card disagree (class `card disagreement`) |

The backstop is evaluated on the rendered command, the card text with each `<NAME>` filled from the row's `placeholders`, which is the text the tool executes (section 5, Execution). A raw `<NAME>` token would always hit the `>` entry, and a placeholder value that renders a backstop word is refused like any other.

Containers: `podman run --rm --network=none --read-only --cap-drop=all` with a pids limit but no memory limit, because not every host's rootless cgroup v2 exposes the memory controller and a memory limit would fail container init there (LB3-2y). The code has exactly two executors, `podman run` and an ssh call into a lab VM; a test checks every recorded argv (section 11).

## 2. Verbs

`tools/lab VERB [args]`. Exit codes: 0 done; 1 refusal or failed check; 2 usage or input error; 3 budget exceeded; 4 NEEDS APPROVAL. Only `apply` writes tags; `record` writes a result file, never a tag.

| Verb | Arguments | Writes | Notes and extra exits |
| - | - | - | - |
| `doctor` | `[--deep]` | nothing | reports what is missing, never installs; 1 if a required item is missing |
| `fetch` | `NAME...` or `--all-approved` | `downloads/`, `downloads.log`, `requests.txt` | with guest package installs and `podman pull`, the only network use; 4 unlisted or unapproved; 3 over size cap; 1 digest mismatch (file deleted) |
| `base` | `NAME --image SRC [--size 10G]`, `--register`, `--protect` | `bases/`, `protected.txt` | download to qcow2 base; 1 on a protected target |
| `up` | `SCENARIO [--target T] [--keep]` | `vms/<vm>/` | boots an overlay, waits for ssh, prints vm id and port |
| `down` | `VM` | nothing | stops the guest of a running VM (the section 8 ordered shutdown); the vm dir stays; exit 0 also when the VM is not running |
| `run` | `SCENARIO...` or `--all [--max-hours N] [--apply]` | results, session, logs; with `--apply` also what `apply` writes | the unattended loop (section 9); 3 budget; 4 approval stop; `--apply` writes `lab` tags for rows whose results were written in this run, never refreshes or lowers, and is skipped after a host or protected stop |
| `snapshot`, `revert` | `VM NAME` | the overlay | offline, section 8 |
| `collect` | `VM` | `logs/<run>/` | pulls the target's `collect` files (at most 1 MiB each) |
| `apply` | `[--dry-run] [--refresh] [CARD...]` | Verified cells, `verified` (by the rule of ADR 0015), `lab_record` | the only tag writer (7) |
| `verify` | `[--all] [RUN-ID...] [--bases]` | nothing | offline: schema, size, name, fingerprint, base files; lists lab rows resting on a stand-in; 1 on a problem |
| `report` | `[SESSION]` | `reports/<session>.md` | re-renders the morning report |
| `record` | `CARD --row N ...` | one result file | hand-recorded run (7c) |
| `destroy` | `VM` or `--stale` | removes overlay, seed, key | never touches a protected file |
| `list` | `[vms, bases, images or results]` | nothing | read-only |

`doctor` checks: `/dev/kvm` readable and writable by this user (`os.access`, then an open; the group fix is the human's); `qemu-system-x86_64`, `qemu-img`, `xorriso`, `ssh`, `ssh-keygen`; `podman` (only for container targets); Python 3.11 or newer; 20 GB free disk; cache size against its cap; `protected.txt` against the files. It prints what is **not** needed (libvirt, `cloud-localds`, `genisoimage`, UEFI for BIOS images). If an image boots only with UEFI, `up` ends as `environment` and `doctor` prints "UEFI firmware (edk2-ovmf) is required for image X; the human decides".

## 3. Directory layout

| Path | Tracked | Content |
| - | - | - |
| `dev/lab.md` | yes | this design |
| `dev/lab/sources.txt` | yes | source list (4) |
| `dev/lab/approvals.txt` | yes | human answers; the tool never writes it |
| `dev/lab/requests.txt` | yes | tool-written, append-only approval requests |
| `dev/lab/scenarios/<topic>/<card-id>.toml` | yes | scenarios (5) |
| `dev/lab/results/<run-id>.json` | yes | evidence of one run (6) |
| `dev/lab/assessment/` | yes | self-assessment notes |
| `dev/cache/lab/` | ignored | `downloads/`, `bases/`, `vms/<vm>/`, `logs/<run>/`, `sessions/`, `reports/`, `protected.txt`, `downloads.log`, `registered.lock` |

`dev/cache/` is already ignored; a later task adds an explicit `dev/cache/lab/` line to `.gitignore`.

## 4. Source list and approvals

`dev/lab/sources.txt`: UTF-8, LF, `#` comments, nine fields separated by a pipe:
`kind | name | family | release | locator | digest | max_mib | stand_in | approved`

| Field | Rule |
| - | - |
| `kind` | `image` or `package` |
| `name` | image: unique `^[a-z0-9][a-z0-9.-]*$`; package: the package name |
| `family`, `release` | `rhel`/`sles`/`debian`; a release of `lib.RELEASES` that the image claims (`-` for packages) |
| `locator` | `https://...` (qcow2), `oci://registry/path:tag` (container image), `manual:<file>` (placed in `downloads/` by the human, never fetched: the registered SLES), or for packages `distro` (the family's own repositories in the image; no other repository) |
| `digest` | `sha256:<hex>`, `sha512:<hex>`, `sums:<https url>:<file name>` (the publisher's checksum file, a download of this row), or `none:<reason>`. Pin when the publisher gives one. The tool always records the sha256 it computed; `none` rows are listed in every report |
| `max_mib` | size cap of the item (default per image 3072) |
| `stand_in` | `yes` for AlmaLinux and openSUSE Leap (the release names what they stand for), else `no` |
| `approved` | `yes` or `no` |

**Rule.** An item is allowed when its row exists and either `approved` is `yes` with no later `denied` line in `approvals.txt`, or `approved` is `no` and the latest `approvals.txt` line for it is `approved`. No row, never allowed. Item names: `image:<name>`, `package:<family>:<name>`.

**Request.** For a disallowed item the tool appends `request  <item>  <date>  <scenario>  <locator or ->` to `dev/lab/requests.txt` (for an item with no row, the line adds "add a row with approved no"), stops only that scenario, and the call ends with exit 4. **Answer.** The human appends `approved  <item>  <date>` or `denied  <item>  <date>` to `dev/lab/approvals.txt` (two spaces; the latest line wins), or sets the row to `yes`. The tool never writes `approved` (a test compares the file bytes).

**Report and worker rule.** The morning report shows a stopped scenario as `STOP` with the answer line to type (section 9) and the scenario's `alternatives` text. Worker rule (ADR decision 7): with approval, proceed; without, draft alternatives or ask to abandon the run. A worker never edits `approvals.txt`.

Downloads use https only, a fixed `User-Agent` (`lab/1`), no cookies or credentials, a timeout, and the size cap enforced while reading. Each is one line in `downloads.log`: `<date>  <item>  <url>  <sha256>  <bytes>`. `oci://` pulls use `podman pull` and log the image digest.

## 5. Scenario file (TOML)

`dev/lab/scenarios/<topic>/<card-id>.toml`; name equals card id, folder equals card topic.

| Table | Keys |
| - | - |
| top | `schema = 1`, `card`, optional `alternatives` |
| `[[target]]` | `name`, `family`, `release`, `image` (an approved image row), `network` (`off` default, or `setup` only with `packages`), `packages` (approved package rows of the family), `setup` (guest scaffolding commands, never tagged; they run offline, after the network phase) |
| `[[row]]` (tag a row) | `family`, `command` (copied from the card), `targets`, `kind`, `changes_state`, `kernel_dependent`, `timeout_s` (default 60, max 600), `placeholders` (values match `^[A-Za-z0-9._/:+-]+$`), `pre` (fixture commands), `fixture` (`natural` or `injected`), `[[row.check]]` |
| `[[claim]]` (check a Details line) | `statement` (copied from the card), `command` (free text), `targets`, the other keys of a row |

A `container` target takes an `oci://` image, a `vm` target a qcow2. A row fits a target when its cell does: `all` any, `rhel` family rhel, `rhel9` release rhel9; a misfit is a scenario bug. The row is matched to the card by fingerprint (7): the tool finds the Commands row whose family cell and normalized command equal the scenario's, else exit 2.

**Execution.** The tool runs the card's own text (`lib.command_text`) with each `<NAME>` replaced from `placeholders`; a scenario never supplies another command. The command is uploaded as a script file and run as root with stdin from `/dev/null` (no quoting layer). Container packages go into a throwaway prep container with network, committed to a local image; the step runs with `--network=none`.

**Output checks** (`[[row.check]]`, `form`; optional `stream` = `stdout` (default), `stderr`, `both`):

| Form | Fields | Passes when | Positive |
| - | - | - | - |
| `regex` | `pattern` | `re.search` (MULTILINE) finds it | yes |
| `field` | `pattern` with named group `(?P<v>...)`, and `equals`, `matches`, `int_min` or `int_max` | the group is extracted and satisfies it | yes |
| `absent` | `pattern` | no match | no |
| `exit_code` | `equals` (default 0) | exit code equals | no |

**Guard.** A row earns a tag only if at least one **positive** check exists, and every check passes. A positive pattern that matches the empty string (`.*`) is rejected at load (exit 2). A row with no positive check still runs, is reported `no output check`, and leaves the tag as it was.

**Claim versus command.** A command scenario asks "does this row run and print what is expected" and can set a tag. A claim scenario asks "does this Details line hold": its result has `goal = "claim"`, outcome `pass` (confirmed) or `fail` (contradicted), never sets a tag, and the validator ignores it. A contradiction is a `card disagreement` and leads to a text correction through the review gate and `dev/AUDIT.md`.

**Snapshot policy.** For `changes_state = true` the tool takes `pre-<row>` before the row and reverts after it, always, also on failure; such a row needs `kind = "vm"`.

Example 1, container, read-only (card id illustrative):

```toml
schema = 1
card = "rpm-file-ownership-query"
[[target]]
name = "alma9"
family = "rhel"
release = "rhel9"
image = "alma9-container"
[[row]]
family = "all"
command = "rpm -qf /bin/sh"
targets = ["alma9"]
kind = "container"
changes_state = false
kernel_dependent = false
[[row.check]]
form = "regex"
pattern = "^bash-[0-9]"
```

Example 2, VM, state-changing (card id illustrative):

```toml
schema = 1
card = "sysctl-runtime-change-example"
[[target]]
name = "deb13"
family = "debian"
release = "debian13"
image = "debian13-genericcloud"
[[row]]
family = "all"
command = "sysctl -w vm.swappiness=10"
targets = ["deb13"]
kind = "vm"
changes_state = true
kernel_dependent = true
[[row.check]]
form = "field"
pattern = "^vm\\.swappiness = (?P<v>[0-9]+)$"
equals = "10"
```

## 6. Result file

`dev/lab/results/<run-id>.json`, UTF-8, LF, written once (an existing file is never overwritten: exit 1). **Run id** `YYYYMMDD-<h8>`: UTC start date, then the first 8 hex of the sha256 of fingerprint, target name, scenario hash, image digest, start timestamp and the 1-based position of the scenario row, or of the claim's step for a claim (newline-joined; 0 for a run that is no scenario step at all, such as `collect` or a hand record); deterministic, sorts by date. A file is at most 16 KiB; an excerpt at most 512 bytes after `lib.printable`, with `(?i)(password|token|secret|key)=\S+` masked. A file is written for every run that reached its command and passed, and for failures of class `card disagreement`; other failures live in the session file only.

| Field | Content |
| - | - |
| `schema`, `run_id`, `mode`, `goal` | `1`; id; `lab` or `hand`; `command` or `claim` |
| `card`, `row` | card id; `{family, command, fingerprint}` (normalized; for a claim `claim = {statement, sha256}` instead) |
| `scenario` | `{path, sha256}`, null when `hand` |
| `target` | `{name, kind, family, release, image, image_digest, stand_in, stand_in_for}` |
| `guest`, `host` | `{kernel, os_release_id, version_id}`; `{kernel, qemu, tool}`. The probe reads them and the tool compares id and version with the declared release; a value it cannot read is null and that comparison is skipped with a session note. A `lab` result whose `guest.os_release_id` or `guest.version_id` is null can never be tag eligible: the tool forces `tag_eligible` false and `lib` rejects `true`, so it never counts in coverage. |
| `firmware` | `bios` or `uefi:<firmware file name>` for a VM target; null for a container; absent in older results |
| `started`, `finished`, `duration_s` | UTC ISO times; seconds |
| `network`, `fixture`, `snapshot` | `off`/`setup`; `natural`/`injected`; `{taken, reverted}` |
| `steps` | `{index, phase (setup, pre, command), exit_code, duration_s, stdout_bytes, stdout_sha256, excerpt, truncated}` |
| `checks`, `guard` | `{form, spec, passed, detail}`; `{positive_check, passed}` |
| `outcome`, `class`, `tag_eligible` | `pass`/`fail`; failure class or null; true only if pass and the guard passed |
| `previous_tag` | the row's tag when the run began (for a refresh run: the earlier result's value) |

```json
{"schema": 1, "run_id": "20261206-3fa9c1d2", "mode": "lab", "goal": "command",
 "card": "core-dump-gates-rlimit-and-core-pattern",
 "row": {"family": "all", "command": "cat /proc/sys/kernel/core_pattern", "fingerprint": "<64 hex>"},
 "scenario": {"path": "dev/lab/scenarios/process-core/core-dump-gates-rlimit-and-core-pattern.toml", "sha256": "<64 hex>"},
 "target": {"name": "deb13", "kind": "vm", "family": "debian", "release": "debian13",
            "image": "debian13-genericcloud", "image_digest": "sha256:<hex>", "stand_in": false, "stand_in_for": null},
 "guest": {"kernel": "6.12.48+deb13-amd64", "os_release_id": "debian", "version_id": "13"},
 "host": {"kernel": "6.17.1-1-default", "qemu": "11.1.3", "tool": "lab/1"},
 "started": "2026-12-06T01:12:09Z", "finished": "2026-12-06T01:12:10Z", "duration_s": 1,
 "network": "off", "fixture": "natural", "snapshot": {"taken": false, "reverted": false},
 "steps": [{"index": 0, "phase": "command", "exit_code": 0, "duration_s": 1, "stdout_bytes": 52,
            "stdout_sha256": "<64 hex>", "excerpt": "|/lib/systemd/systemd-coredump %P", "truncated": false}],
 "checks": [{"form": "regex", "spec": "^\\|?/", "passed": true, "detail": "line 1"}],
 "guard": {"positive_check": true, "passed": true}, "outcome": "pass", "class": null,
 "tag_eligible": true, "previous_tag": "unverified"}
```

## 7. The fingerprint and the closed details

**Fingerprint**, in `tools/_lib.py`:
- `normalize_command(cell)`: Unicode NFC, remove every backtick, split on whitespace, join with one space. (The backtick rule of `tools/check-man`; `tools/validate.py` strips only edge backticks for another purpose and keeps doing so.)
- `command_text(cell)`: the text to execute: trimmed, one surrounding backtick pair removed, nothing else changed.
- `row_fingerprint(family_cell, command_cell)`: sha256 hex of `"lab-fp1\n" + family_cell.strip().lower() + "\n" + normalize_command(command_cell)` in UTF-8. The Verified cell is not part of it. Placeholders stay as written (`<PID>`).

The tool and `tools/validate.py` call these functions and `lib.lab_coverage`, `lib.load_lab_result`, so they cannot disagree.

**(a) `lab_record`.** An inline list of run ids: `lab_record: [20261206-3fa9c1d2, 20261206-a01b77e4]`. Each item matches `^[0-9]{8}-[0-9a-f]{8}$`; no repeats; no commas inside an item. A row needs no key: the validator loads each result and groups by `row.fingerprint`. About 6 tokens per item; an `all` row costs three items (one per family), written by `apply`.

**Coverage** (`lib.lab_coverage`). A row's cell names the families it needs: `all` = rhel, sles, debian; a family cell = that family; a release cell = that release; `ubuntu` = an ubuntu release. A result counts when its fingerprint equals the row's, `goal` is `command`, `outcome` is `pass`, `tag_eligible` is true, `target.release` is in the card's `releases` (any if `[all]`) and fits the cell, and it is the newest such result for that family. The row is `lab` only when every needed family has one. One release per family is the minimum; requiring every release (8 runs per `all` row) is deferred and is one constant.

**(b) Previous tag, drop-back.** The previous tag is kept in the result file (`previous_tag`). A stale `lab` row (fingerprint mismatch, missing or unreadable result, lost coverage) is a validator **error**: a `lab` tag without evidence is an error under ADR decision 3. `tools/lab apply --refresh` performs the drop-back offline: each stale row becomes `unverified`, unused ids leave `lab_record` (the key goes when no `lab` row remains), `verified` is recomputed (by the rule of ADR 0015). It only lowers. `tools/check-man` stays unchanged (it keeps an existing `lab`, lines ~607 and ~823); the validator catches a changed row, and LB2-1 proves it by a test. Deviation: the drop goes to `unverified`, not `previous_tag` (see Problems); the next `tools/check-man --apply` earns `man` again.

**(c) Hand-recorded run.** A verb: `tools/lab record CARD --row N --release R --image-name TEXT --kernel TEXT --date YYYY-MM-DD --note TEXT [--stand-in]`. `N` counts non-`n/a` Commands rows as `tools/check-man` does. It writes `mode = "hand"`, `scenario = null`, one check `{form: "note", spec: <note of at least 20 characters stating what was observed>}`, `outcome = pass`, `tag_eligible = true`. It refuses (exit 1) unless stdin and stdout are terminals and the person types `yes`, so an unattended agent cannot call it; the Hard stops rule forbids workers anyway. It writes no tag; the person then runs `apply`. The validator accepts `mode` `lab` and `hand`.

**(d) Stand-in.** A stand-in run earns the same tag; a reader sees it only in the result (`target.stand_in`, `stand_in_for`), as the ADR decides. AlmaLinux 8, 9, 10 results carry `release` `rhel8`, `rhel9`, `rhel10`; openSUSE Leap 15.6, 15.7, 16.0 carry `sles15sp6`, `sles15sp7`, `sles16`. They count only through the coverage rule, which compares `target.release` with the cell and the card's `releases`, so a stand-in never counts for another release. `verify` lists rows resting on one.

**(e) `updated`.** Writing a tag does **not** change `updated`: that date marks a change of content; the tag's date is in the result.

**(f) Caps and guard.**

| Cap | Value |
| - | - |
| per scenario, boot to destroy (a boot takes 1 to 3 minutes) | 30 minutes |
| per step (one hung command must not eat the budget) | 60 s, max 600 |
| whole `run` | `--max-hours`, default 8 |
| `dev/cache/lab/` (112 GiB free; a base is 0.5 to 3 GB) | 20 GB |
| per image download (cloud images are under 1.5 GB) | 3072 MiB or the row's `max_mib` |
| overlay actual size (stops runaway writes): allocated bytes, `st_blocks` × 512 of `overlay.qcow2`, no link followed; checked after every step | 4 GiB |
| console log | 16 MiB live, last 256 KiB kept |
| step output | 64 KiB kept per stream; the rest is read, counted and dropped; 64 MiB read in all kills the command (`output cap`); 512 bytes in the result |
| result file (tracked in git) | 16 KiB |
| free disk, checked before each scenario (ADR decision 9) and after every step | 20 GB |

**Reading a command's output.** Every process call reads stdout and stderr in chunks of at most 64 KiB, so a command that prints fast cannot fill memory. Each stream keeps its first bytes up to the call's cap: 64 KiB for a step (marked `truncated` when more came), 1 MiB for the tool's own calls (`qemu-img info` JSON, `podman image inspect`, and `collect`, which asks for 1 MiB plus one byte to see an oversize file); the rest is read, counted and dropped. The child runs in its own session. When the bytes read in all pass 64 MiB, or the step timeout passes (wall-clock from the start), the tool sends SIGKILL to the child's whole process group: at the ceiling the step fails with class `environment`, reason `output cap`, keeping the 64 KiB read so far and `truncated`; at the timeout the reason stays `step timeout`. For a container step the client is killed and then the container is killed and removed. The script on stdin is written without blocking, inside the same deadline.

**Caps between steps.** After every step run_step (VM) and run_container_step (container) check the free-disk floor; a VM step also checks the overlay. The overlay over 4 GiB ends the scenario: class `environment`, reason `overlay cap`, the guest is stopped, no revert is made, and the cleanup below runs as usual. Free disk under the floor is a whole-run `STOP budget`: the guest is stopped first, then the cleanup, then the run ends. The cache cap is checked before each scenario.

**Cleanup order**, at a cap or at the end: stale pid dirs and temp files; overlays and snapshots of finished runs; logs, oldest first; downloads already turned into a base, oldest first; unprotected bases unused for 14 days. Never removed: protected bases, the pristine copy, result files, anything outside `dev/cache/lab/`. Still over: exit 3.

**Base write guard.** `base` ends with each base `0444` and a line in `dev/cache/lab/protected.txt`: `<path>  <size>  <mtime_ns>  <sha256>  plain|registered|pristine`. Every `qemu-img` and `qemu` call is built by one function, `guarded_argv`. For a protected path it allows only `qemu-img info`, `check` (no `-r`), `compare`, `map`, `create -f qcow2 -b <path> -F qcow2 <overlay>` (the path only as backing value) and a `-drive` of an overlay. Any other use of a protected path (`snapshot`, `commit`, `convert`, `resize`, `rebase`, `amend`, an operand) stops the whole run: exit 1, `STOP protected: <path> <subcommand>`. Before each scenario the tool compares size, mtime and inode with the registry; a change is the same stop. `verify --bases` and `doctor --deep` check the sha256.

**Registered SLES.** `base --protect` makes one untouched copy, `<name>.pristine.qcow2` (listed `pristine`); no cleanup, `destroy` or other path deletes it. At most one overlay of a `registered` base exists: `up` takes `registered.lock` (vm id, owner pid) and refuses (exit 1) while the owner lives. The tool makes no other copy, since SUSE's clone terms are unknown (ADR decision 8).

**(g) KVM without root, convention exception.** `doctor` checks `/dev/kvm` access (group `kvm`); nothing runs as root. Paragraph for `dev/workflow-v4.md` (pasted by LB2-2):

> `tools/lab` is the one tool that starts subprocesses (`qemu-system-x86_64`, `qemu-img`, `xorriso`, `ssh`, `ssh-keygen`, `podman`) and uses the network, and it still runs without root: QEMU uses KVM through `/dev/kvm` (group `kvm`), user-mode networking and a forwarded loopback port. The network is used only by `fetch` and `podman pull` on the host, and by package installs inside a lab VM or container, only for approved items of `dev/lab/sources.txt`. Card commands run only inside a container or a VM, never on the workstation. Its tests stub every subprocess, network and VM call.

## 8. VM model

**Pipeline.** Base (read-only qcow2) → overlay `vms/<vm>/overlay.qcow2` (`qemu-img create -f qcow2 -b <base> -F qcow2`) → internal snapshots in the overlay. The vm dir holds `overlay.qcow2`, `seed.iso`, `key`, `key.pub`, `console.log`, `pid` (QEMU `-pidfile`), `owner.pid` (the tool), `meta.json`.

**Boot.** `qemu-system-x86_64 -machine q35,accel=kvm -cpu host -smp 2 -m 2048 -display none -no-reboot -serial file:console.log -pidfile pid`, the overlay as virtio disk, `seed.iso` as read-only CD, `-netdev user,id=n0,hostfwd=tcp:127.0.0.1:<port>-:22[,restrict=on]` with a virtio NIC. The port is a free loopback port; no other forward.

**UEFI fallback** (human decision 2026-12-07). Every image boots BIOS first. Only when that boot fails because QEMU exited early or ssh never answered within its limit does the tool stop the VM, destroy its vm dir, and boot the same base once more on a new overlay (vm id `<vm>-uefi`) with `-bios` and the firmware file that the host's QEMU package already ships (`/usr/share/qemu/ovmf-x86_64-4m.bin`; `guarded_argv` accepts no other firmware path). No firmware file: `environment`, "no UEFI firmware file found; the human decides". A second failure: `environment`, "boot failed with BIOS and UEFI". Any other failure (cloud-init, setup, a step) is never retried. After a UEFI success the image name is appended to `dev/cache/lab/uefi-needed.txt`; an image listed there boots UEFI directly. The result field `firmware` records which firmware booted.

**Seed.** `xorriso -as mkisofs -o seed.iso -V cidata -J -r user-data meta-data`. `user-data` is `#cloud-config`: user `lab`, passwordless sudo, the per-run public key, `ssh_pwauth: false`. `meta-data`: instance id and hostname. Nothing else.

**Readiness and ssh.** Poll `ssh ... true` every 3 s for 180 s, then `cloud-init status --wait` (if present) for 120 s; failure is `environment`. Options: `-i <key> -p <port> -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 lab@127.0.0.1`. The key pair is made per run (`ssh-keygen -t ed25519 -N ""`, mode 0600) in the vm dir, used for nothing else, and deleted by `destroy`.

**Network, honestly.** Phase 1 (setup), only when the target has packages: QEMU runs without `restrict`, so the guest reaches the internet, and the only thing run is the fixed install script for the approved package names plus the package manager log read. The sles script refreshes repository metadata first, because a registered SLES base ships with pool autorefresh disabled (the same role as `apt-get update` for debian). User-mode networking cannot filter by host name; the limit is policy plus logging (only approved package names, only the family's repositories, the package manager log kept). Phase 2 (steps): the tool shuts the VM down, takes `lab-base`, and boots again with `restrict=on`: no outbound path and no route to the host, enforced by QEMU; the ssh forward still works. Setup commands run in phase 2, before the rows, never with network. A target without packages runs phase 2 only. This relies on QEMU leaving `hostfwd` rules alone under `restrict=on` (recalled, not checked here): LB1-4 reads the QEMU manual first; if it is wrong, phase 2 instead removes the guest default route and the result records `network = "route-cut"`.

**Snapshots.** Offline, disk only: `snapshot` shuts the guest down (`systemctl poweroff` over ssh, SIGTERM after 60 s, SIGKILL 30 s later), runs `qemu-img snapshot -c <name> overlay.qcow2`, boots again; `revert` shuts down, runs `snapshot -a <name>`, boots. Reason: it restores exactly what the disk holds, needs no QMP code or vmstate compatibility, and costs one reboot. Names: `lab-base`, `pre-<row-index>`. State outside the disk is not restored (the ADR risk).

**Shutdown and cleanup.** After a scenario (also a failed one) the VM is stopped as above, `destroy` removes the vm dir, and `console.log` moves to `logs/<run>/`. `up --keep` writes a `keep` file so no cleanup removes the dir: `down VM` stops the guest (the ordered shutdown above) and `destroy VM` then removes the dir. **Registered SLES.** `base NAME --register` boots the staging file with the guest console on the human's terminal: no ssh (outbound user-mode network only and no host forward, because registration needs the registration server), no log, refused without a terminal, no credential passed. The human registers inside and powers off; `base NAME --protect` hashes, sets `0444`, writes the registry and the pristine copy. The tool never reads or stores a registration code. The staging file is the only base path the tool writes, only in `--register`, only before it is in `protected.txt`.

## 9. Stop rules and the morning report

| Stop | Scope | Exit | Report line |
| - | - | - | - |
| refusal, failed check, bad scenario | scenario | 1 | `FAIL  <card> row <n> <target>  class <class>  <reason>` |
| unlisted or unapproved source | scenario | 4 | `STOP  <scenario>  needs approval: <item>` |
| scenario over 30 minutes, step timeout, step output past the read ceiling, overlay cap | scenario | 3 | `FAIL ... class environment  time cap`, `step timeout`, `output cap` or `overlay cap` |
| qemu cannot start, `/dev/kvm` lost, spawn fails | whole run | 1 | `STOP host: <reason>` |
| free disk under 20 GB (before each scenario and after every step), `--max-hours`, cache over cap | whole run | 3 | `STOP budget: <reason>` |
| write to a protected path | whole run | 1 | `STOP protected: <path>` |

Exit of `run`: the first of: 2; a whole-run stop (1 or 3); 4; scenario failures (1); else 0. Classes: **scenario bug** (bad scenario, placeholder without value, failed setup, a failed check with no sign of a card error); **card disagreement** (a contradicted claim, exit 127 or a rejected-option message, `changes_state` against a read-only card); **environment** (boot, ssh, qemu, caps); **refused** (classifier). The class is a heuristic: a human reads the log before a card changes.

The report (stdout and `reports/<session>.md`; sections in this order: ran, failed with class, refused requests from `requests.txt`, tags written):

```
lab report 2026-12-06 session 20261206-1f3a9c02
PASS  core-file-not-written-checklist row 2 deb13 run 20261206-3fa9c1d2
FAIL  nfs-hang-d-state-and-killable-waits row 1 alma9 class scenario bug  check regex did not match
STOP  dev/lab/scenarios/packages/x.toml needs approval: package:rhel:pciutils  answer with: approved  package:rhel:pciutils  <date>
TAGS  core-file-not-written-checklist row 2 unverified -> lab
ASSESS rows_with_check=12 rows_without_check=3 tag_drops=0 elapsed_s=2410
--- lab: ran 15, pass 12, fail 3 (scenario bug 2, card disagreement 1, environment 0, refused 0), needs approval 1, tags written 4
```

With `run --apply` the loop calls the `apply` code itself after the end-of-run cleanup and before the report, only for the cards that got a result file in this session, so the `TAGS` lines and `tags written <n>` show what it wrote; without the flag nothing is written to a card and the report says `tags written 0`. It never refreshes, so `tag_drops` stays 0. After a host or protected stop it writes nothing; after a budget stop it applies the results already written; each of these, and an error inside apply, is a `NOTE  apply: <reason>` line after the `TAGS` lines and never changes the exit code.

Self-assessment inputs are the `ASSESS` counts: rows with a positive check versus without, tag drops (rows `--refresh` lowered), elapsed time.

## 10. Safety

- Command text, card text, scenario text and guest output are **data**: never acted on, shown only through `lib.printable`; at most 64 KiB of each stream is kept per step; the rest is read and dropped up to a ceiling, and the step is marked `truncated` (see 7(f), *Reading a command's output*).
- No secrets: the tool holds no credential, the key is throwaway, excerpts are masked, the registration console has no log.
- Temp files live in the vm dir, `dev/cache/lab/` or `/tmp/opencode/` and are removed at the end of the run. No bytecode (tests run with `-B`).
- Crash safety: every QEMU runs with `-pidfile` in its own session beside an `owner.pid`. The one exception is the registration console of `base --register`: it stays in the human's session, with `-pidfile dev/cache/lab/register-<name>.pid` and no `owner.pid`. **Ownership before visibility:** a vm or ct dir is made as `vms/.new-<pid>-<name>`, a name `destroy --stale` never lists, gets its `owner.pid` (exclusive create, no link followed) inside, and is renamed to its final name last (the name must not exist), so a second tool process can never see a dir without its owner; a `.new-` dir left by a process that died is removed by `destroy --stale` once the pid in its name is dead. **Signals:** `run` and `up` (no other verb) install handlers for SIGTERM, SIGHUP and SIGINT. A handler only records the first signal; the main flow raises `Interrupted` once at its next safe point (between rows and scenarios, in the wait loops, and at least once a second in the read loop of every child process, which kills that child's process group), and the existing cleanups run as for any failure: the guest is stopped (`stop_vm`, no revert boot), the container killed and removed, the console copied, the vm dir destroyed, `registered.lock` of this process released. Then the session file is written with what finished and the report is printed and written with `STOP interrupted: signal <NAME>` first in the failed section; exit 1 (`up`: a line on stderr, exit 1; `run --apply` applies nothing). A later signal only counts: it starts no second cleanup and cuts none short. The old handlers come back at exit. A SIGHUP inherited as `SIG_IGN` (`nohup`) is kept ignored, so closing the terminal does not stop a `nohup`'d run, while SIGTERM and SIGINT are always handled. **Stale cleanup:** after SIGKILL or power loss, `destroy --stale` (also run first by `up` and `run`) finds vm dirs whose owner is dead, kills the QEMU only when the `pid` file holds its pid, argv[0] of its command line is `qemu-system-x86_64` (alone or after a directory) and an argument holds the vm dir path followed by `/` (at the start of the argument or after `=`, `:` or `,`; any other process, a shell or `sleep` that merely mentions the dir, is never signalled), and removes the dir. `--dry-run` never starts a process.

## 11. Test plan and task split

**Stubs.** Module-level seams that `tools/test_lab.py` replaces (loaded with `SourceFileLoader` as `tools/test_man.py` does): `RUN(argv, timeout, input)` for every subprocess, `OPEN_URL`, `SLEEP`, `NOW`, `FREE_BYTES`, `WHICH`, `ISATTY`, `PORT_FREE`. The `RUN` stub returns scripted results and records every argv. No test starts a VM or container or opens a socket.

**Must-fail cases:** (1) `container` row with `changes_state = true`: exit 1, no `RUN` call; (2) `container` row on a card with a `CONFIRM WITH HUMAN:` line; (3) unlisted source: exit 4, one `requests.txt` line, no `OPEN_URL` call; (4) `qemu-img snapshot` on a protected path: `STOP protected`, exit 1; (5) a changed command cell: a different fingerprint, and the validator errors; (6) no positive check: the row runs, the tag stays, the report says `no output check`; (7) approval missing: exit 4, and `approvals.txt` is byte-identical afterwards; (8) every recorded argv that carries a card command starts with `podman run` or is an ssh call.

**LB1-2 (medium): parsing, result, guard, classifier.** Files: `tools/lab` (new), `tools/_lib.py`, `tools/test_lab.py` (new). Build in `_lib`: `normalize_command`, `command_text`, `row_fingerprint`, `RUN_ID_RE`, `lab_coverage`, `load_lab_result`. In `tools/lab`: the scenario loader and validator (section 5; errors exit 2 with the file), card row lookup by fingerprint, the check engine and guard, the classifier (section 1), the result builder and schema check (section 6), `verify` for results. Acceptance: golden fingerprints (backticks and double spaces and a family-cell case change give equal hashes; any other change differs); one test per classifier row; guard tests (`.*` rejected, only `exit_code`, only `absent`, no checks); a result passes its own schema check; the 16 KiB cap and the overwrite refusal; no subprocess.

**LB1-3 (medium): doctor, sources, approvals, fetch, overlays, protection, caps.** Files: `tools/lab`, `tools/test_lab.py`. Build `doctor`, the `sources.txt` parser (exit 2 with `FILE:LINE`), the approval rule and `requests.txt`, `fetch` (https and `oci://`, digest forms, size cap while reading, `downloads.log`), `base` (`--register`, `--protect`), `guarded_argv` and the registry, overlay creation, `snapshot` and `revert` argv, caps and cleanup order, `list`, `destroy` without pid logic. Acceptance: one test per row of the cap table (stubbed sizes); cleanup order asserted from recorded removals; the approval truth table (yes; no; denied after yes; approved after no; no row); an unlisted `fetch` is exit 4 without `OPEN_URL`; a digest mismatch deletes the file, exit 1; each forbidden `qemu-img` subcommand on a protected path stops the run; `doctor` lists missing tools from a stubbed `WHICH` and calls no installer.

**LB1-4 (medium): VM start, seed, ssh, console, container runner, timeouts.** Files: `tools/lab`, `tools/test_lab.py`. Build the QEMU argv (both phases), the seed (xorriso argv, user-data text), the key pair, readiness polling, the script-upload step runner, console capture and its cut, the ordered shutdown, the container runner (isolation flags, prep container), per-step and per-scenario timeouts, pid files, `registered.lock`, `destroy --stale`. Acceptance: the QEMU argv equals a golden list for phase 1 and 2 (`restrict=on` only in phase 2); user-data holds the public key and nothing else secret; a boot that never answers ends as `environment` after the stubbed 180 s; a step timeout kills and reports; `destroy --stale` kills only a pid whose command line holds the vm dir; a second overlay of a `registered` base is refused while the lock owner lives; container argv holds `--network=none --read-only --cap-drop=all`.

**LB1-5 (medium): run loop, stop rules, report, apply.** Files: `tools/lab`, `tools/test_lab.py`. Build the `run` loop (one VM at a time; snapshot before and revert after each `changes_state` row), the stop table and exit precedence, the session file, `report`, `apply` (coverage, `lab_record`, `verified`, `--dry-run`, `--refresh`, `updated` untouched), `record`. Acceptance: a scripted run of two scenarios (one pass, one approval stop) gives exit 4 and the golden report; a protected write ends the run at once with exit 1; free disk under 20 GB (stub) stops before the next scenario; `apply` on an `all` row with results for rhel and debian only changes nothing, and with sles added writes `lab` and three ids; `--refresh` lowers a changed row, prunes ids and never raises; `record` refuses without a terminal and writes `mode = "hand"` with one; `apply` is the only code path that opens a card for writing (asserted through a stub).

**LB2-1 (medium): validator.** Files: `tools/validate.py`, `tools/_lib.py` (use of the LB1-2 helpers only), `tools/test_validate.py`. Replace the `lab_record` string rule (about line 365) by the list rule of 7(a); for each `lab` row call `lib.lab_coverage` (missing file, bad JSON, wrong card, fingerprint mismatch, lost coverage: error ending "run `tools/lab apply --refresh`"); an id used by no `lab` row, or `lab_record` without a `lab` row: warning. `tools/check-man` lines ~607 and ~823 stay unchanged. Acceptance: tests for a good card; a changed command cell; a hand-set `lab` without a result; a result with another fingerprint; stand-in coverage by release; an unused id; a malformed id; an `all` row with two of three families; the changed-row case on a card that check-man would keep as `lab` is still an error; no deck card changes.

## 12. First targets

1. `dev/lab-sheet.md`, 13 cards. Plain rows (`cat /proc/...`, `ps`, `df`, `journalctl -k -g`, `lspci -vvv`, `ulimit -c`, `kdumpctl status`) are VM scenarios; `crash> ` and `gdb> ` rows are deferred. Hardware-fault `journalctl -k -g` rows (DRHD, IO_PAGE_FAULT, nvme, PCIe Bus Error, block errors) need `fixture = "injected"` (a line written to `/dev/kmsg` in `pre`); that tag proves only that the grep finds a kernel line. The human decides whether injected fixtures may earn `lab`; until then `apply` skips them. Decided 2026-12-05: skip them for now.
2. Trial topics `process-core` and `packages` on Debian 13 and AlmaLinux 9 (stand-in for `rhel9`): `process-core` rows are mostly VM scenarios; read-only package queries (`rpm -qf`, `dpkg -S`) are container rows. SLES waits for the human's registration. LB1-3 fills the image rows from the publishers' checksum files, not from memory.

## Closure of the open details of ADR 0014

| Open detail | Closed in |
| - | - |
| `lab_record` encoding; fingerprint | 7(a), 7 |
| previous tag, who drops, error or warning | 7(b) |
| result file for a hand run | 7(c) |
| scenario format, checks, step kind, cross-check | 1, 5 |
| stand-in tag and visibility | 7(d) |
| install approval request; source rows and download log | 4, 9 |
| caps, cleanup, base guard | 7(f) |
| `updated` date | 7(e) |
| KVM without root | 2, 7(g) |

## Problems with ADR 0014

1. **Previous tag.** Decision 4 drops a stale tag to its previous value, but that value was earned by the old command text. Deviation: `previous_tag` is recorded as asked, the drop goes to `unverified`, and `tools/check-man --apply` re-earns `man`. The human should confirm; then a one-line ADR amendment. Confirmed by the human on 2026-12-05; ADR 0014 is amended.
2. **One run, one row, many families.** An `all` row needs several runs, and "that row's family and release" has no meaning for a family-wide cell; 7(a) defines coverage as one passing release per family.
3. **Allowlist.** User-mode networking cannot filter a guest's traffic by name, so decision 7 holds during setup by policy and logging only; QEMU enforces "no network" in the step phase.
4. **CONFIRM is per section**, not per row, so the cross-check is conservative: such a card has no container rows.
5. **"Snapshot" of the registered state** is a read-only file copy, because the base must never be written.
6. **`validate.py` today** requires `lab_record` to be a string; LB2-1 changes it to the list form.
7. **Setup commands run offline** (human decision 2026-12-07): phase 1 is only for packages, so `setup` cannot bypass the source list.

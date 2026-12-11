# LB4-S3: SLES targets mapping for the 13 trial scenarios
> Final state: after the Development_Tools re-bake, the sles image row was renamed to sles15sp7-devtools (same source file); every sles target in the scenarios uses image = "sles15sp7-devtools".

Date: 2026-12-10. Output of task M1 (epic LB4). Nothing was run and no scenario, card or sources file was edited; this file only tells later tasks what to add.

Input:
- Image row (approved, protected base): `sles15sp7-minimal-cloud` (family sles, release sles15sp7).
- Approved sles package rows, exactly six, all `distro`: `gcc`, `binutils`, `strace`, `psmisc`, `valgrind`, `systemd-coredump`.
- No sles container image row: sles targets are VM-only.

Fixed rules (given, not decided here). Every scenario with a sles-relevant row gets one new target `name = "sles15sp7"`, `family = "sles"`, `release = "sles15sp7"`, `image = "sles15sp7-minimal-cloud"`, with `packages` limited to the six rows above. Every existing `[[row]]` of family `all` or `sles` gains `sles15sp7` in `targets`, except rows that run in a container: sles cannot join those and they are flagged. A card Commands row of family `sles` (or `all`) that the scenario has no `[[row]]` for gets a complete new `[[row]]` block below. A scenario with no sles-relevant card row is marked SKIP with evidence.

How to read the TOML blocks: each block is a paste kit, not one parseable file. Part (a) is pasted after the scenario's last `[[target]]`. Part (b) lines replace the `targets = [...]` line of the numbered row (1-based over the scenario's `[[row]]` blocks). Part (c) rows are appended at the end of the file in the order shown. Commands in new rows were copied from the card Commands cells (backtick pair stripped).

Result: 11 scenarios get a sles target, 2 do not (container-only). No scenario is SKIP for lack of a sles card row.

## process-core

### 1. `dev/lab/scenarios/process-core/asan-report-decode.toml`

sles target: yes. Card rows: 2, both family `all`, both VM. Extended rows: 2. New rows: 0.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
packages = ["gcc"]

# (b) row 1 (gcc -g -O0 -fsanitize=address -o <BIN> <SRC>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (./<BIN>):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

Flags: libasan runtime package gap, glibc-devel unchecked (see flag list).

### 2. `dev/lab/scenarios/process-core/coredumpctl-find-and-extract-a-core.toml`

sles target: yes. Card rows: 4, all family `all`. Only card row 1 has a scenario row (the existing finding about the dynamic `<PID>` stays; rows 2-4 are not skipped for lack of a sles target). Extended rows: 1. New rows: 0.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
packages = ["gcc", "systemd-coredump"]

# (b) row 1 (coredumpctl list):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

The existing `pre` is reused unchanged (full nine-argument pipe, `ulimit -c unlimited`, `gcc` build, `; true`).

### 3. `dev/lab/scenarios/process-core/core-dump-gates-rlimit-and-core-pattern.toml`

sles target: yes. Card rows: 4, all `all`, all VM. Extended rows: 4. New rows: 0. No packages.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"

# (b) row 1 (cat /proc/sys/kernel/core_pattern):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (cat /proc/sys/kernel/core_uses_pid):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 3 (cat /proc/sys/kernel/core_pipe_limit):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 4 (bash -c 'ulimit -c'):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

### 4. `dev/lab/scenarios/process-core/core-file-not-written-checklist.toml`

sles target: yes. Card rows: 4, all `all`, all VM. Extended rows: 4. New rows: 0. No packages.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"

# (b) row 1 (bash -c 'ulimit -c'):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (cat /proc/sys/kernel/core_pattern):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 3 (df -h <CORE_DIR>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 4 (df -i <CORE_DIR>):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

The `df` checks (` /\S*$`) still hold for sles: the line ends with the mount point, `/` when `/tmp` is on the root file system. Judgment flag: `df -i` on btrfs prints `0` and `-` in the inode columns but the line still ends with the mount point.

### 5. `dev/lab/scenarios/process-core/glibc-malloc-abort-messages-decode.toml`

sles target: no. SKIP: container-only, sles cannot join. Evidence: card has one row, family `all` (`strings -a <LIBC>`); the scenario's two rows (deb13, alma9) are `kind = "container"` on `debian13-container` and `alma9-container`; there is no sles container image row. Extended rows: 0. New rows: 0. No target block.

### 6. `dev/lab/scenarios/process-core/strace-last-syscalls-before-a-crash.toml`

sles target: yes. Card rows: 3, all `all`, all VM. Extended rows: 3. New rows: 0.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
packages = ["strace"]

# (b) row 1 (strace -c -o <SUMMARY_FILE> <PROG> <ARGS>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (strace -ff -o <PREFIX> -tt -y <PROG> <ARGS>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 3 (tail -n 30 <TRACE>):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

Flag: placeholder `PROG = "/usr/bin/sleep"` is shared by all targets; see judgments.

### 7. `dev/lab/scenarios/process-core/strace-output-line-formats.toml`

sles target: yes. Card rows: 3, all `all`, all VM, all `fixture = "injected"`. Extended rows: 3. New rows: 0.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
packages = ["strace"]

# (b) row 1 (grep -n "^--- " <TRACE>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (grep -n "^+++ " <TRACE>):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 3 (grep -n "= -1 " <TRACE>):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

### 8. `dev/lab/scenarios/process-core/valgrind-memcheck-report-decode.toml`

sles target: yes. Card rows: 1, family `all`, VM. Extended rows: 1. New rows: 0.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
packages = ["gcc", "valgrind"]

# (b) row 1 (valgrind -q --leak-check=full --track-origins=yes --error-exitcode=9 ./<BIN>):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

Flags: glibc-devel unchecked, ld.so debug symbols possibly needed by valgrind (see flag list).

## packages

### 9. `dev/lab/scenarios/packages/livepatch-state-sysfs-directory-modules-and-taint.toml`

sles target: yes. Card rows: 3 `all` plus two `n/a` (rhel kpatch, debian canonical-livepatch; no sles row). Extended rows: 3. New rows: 0. No packages.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"

# (b) row 1 (ls -la /sys/kernel/livepatch):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 2 (lsmod):
targets = ["deb13", "alma9", "sles15sp7"]
# (b) row 3 (cat /proc/sys/kernel/tainted):
targets = ["deb13", "alma9", "sles15sp7"]

# (c) no new rows
```

Flag: row 1 passes only if the sles guest kernel has `/sys/kernel/livepatch`; a failure would be a real finding about the card claim, not a scenario bug.

### 10. `dev/lab/scenarios/packages/package-history-sources-rpm-zypp-dnf-and-dpkg.toml`

sles target: yes. Card rows: 5; two are family `sles` (`rpm -qa --last`, `zypper-log`), none is `all`. Extended rows: 0 (none of the five existing rows is `all` or `sles`). New rows: 2. Housekeeping: delete the "Skipped card rows (no SLES target in this scenario)" comment block at the top, and extend the top comment so it says the two sles rows run on the VM target `sles15sp7`.

```toml
# (a) new target, after the deb13-vm target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"

# (b) no existing row extends

# (c) new rows, appended at the end of the file
# Card row 2 (sles). Details: "`rpm -qa --last` orders the package listing by
# install time, latest first (man rpm)." glibc is always installed. The rhel
# analog is a container row; sles has no container image, and a VM query
# needs nothing the container gave, so this row is kind vm.
[[row]]
family = "sles"
command = "rpm -qa --last"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false

[[row.check]]
form = "regex"
pattern = '^glibc-'

# Card row 3 (sles). Details: "`zypper-log` reads `/var/log/zypper.log` by
# default, not the history log, and lists zypper invocations (man zypper-log)."
# The zypper-log(8) page shows a table whose header is `TIME PID VER CMD`; the
# regex anchors on that header. The pre makes one zypper invocation (offline,
# lists repositories only) so that /var/log/zypper.log certainly holds a line
# that zypper-log can list; the pre is a real zypper run, so fixture is natural.
[[row]]
family = "sles"
command = "zypper-log"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
pre = ["zypper --non-interactive lr"]
fixture = "natural"

[[row.check]]
form = "regex"
stream = "both"
pattern = '^TIME +PID +VER +CMD'
```

Flags: `zypper-log` package gap risk; header anchor taken from zypper-log(8) of another host (see flag list).

### 11. `dev/lab/scenarios/packages/package-manager-lock-holder-before-any-delete.toml`

sles target: no. SKIP: container-only, sles cannot join. Evidence: card has two rows, both family `all` (`fuser -v <LOCKFILE>`, `ls -l <LOCKFILE>`); all four scenario rows (two per target) are `kind = "container"` on `debian13-container` and `alma9-container`; no sles container image row. Extended rows: 0. New rows: 0. No target block.

### 12. `dev/lab/scenarios/packages/rpm-database-check-on-a-copy-before-rebuild.toml`

sles target: yes. Card rows: 11; five are family `sles`, five are the rhel twins, one debian. Extended rows: 0 (existing rows are rhel or debian). New rows: 5. Housekeeping: replace the "Skipped card rows" lines at the top (the five sles rows are no longer skipped) and update the snapshot-cost comment: sles15sp7 has two state-changing rows too (`cp -a`, `rpmdb --rebuilddb`), so the scenario now has four snapshot/revert cycles (four reboots) across alma9 and sles15sp7 against the 30-minute cap.

```toml
# (a) new target, after the deb13 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"

# (b) no existing row extends

# (c) new rows, appended after the dpkg --audit row, in card order
# Card row 2 (sles). Details: "rpm(8) names the default path `/var/lib/rpm`;
# `rpm --eval '%_dbpath %_db_backend'` printed `/usr/lib/sysimage/rpm ndb` on
# one host". Both paths are promised by the Details, so the regex accepts
# either, followed by the space before the backend word.
[[row]]
family = "sles"
command = "rpm --eval '%_dbpath %_db_backend'"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
[[row.check]]
form = "regex"
pattern = '^/(?:var/lib|usr/lib/sysimage)/rpm '

# Card row 4 (sles). Copies the live database directory; the revert after the
# row removes the copy. DBDIR is the real directory named by the Details, not
# /var/lib/rpm, which may be a symlink on sles: `cp -a` would copy the link.
[[row]]
family = "sles"
command = "cp -a <DBDIR> <COPY>"
targets = ["sles15sp7"]
kind = "vm"
changes_state = true
kernel_dependent = false
placeholders = { DBDIR = "/usr/lib/sysimage/rpm", COPY = "/tmp/rpmdb.copy" }
[[row.check]]
# cp prints nothing on success: only the exit code is checked, tag-ineligible
# on purpose, as in the rhel twin.
form = "exit_code"
equals = 0

# Card row 6 (sles). The previous row's revert removed the copy, so it is
# made again in the pre.
[[row]]
family = "sles"
command = "rpmdb --verifydb --dbpath <COPY>"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
placeholders = { COPY = "/tmp/rpmdb.copy" }
pre = ["cp -a /usr/lib/sysimage/rpm /tmp/rpmdb.copy"]
[[row.check]]
# Details: "if `--verifydb` exits 0 with no output -> it reported no integrity error on that directory."
# Silent on success: exit code only, tag-ineligible on purpose.
form = "exit_code"
equals = 0

# Card row 8 (sles). The verifydb row does not change state, so its copy
# persists; the rm makes the re-copy idempotent.
[[row]]
family = "sles"
command = "rpm --dbpath <COPY> -qa"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
placeholders = { COPY = "/tmp/rpmdb.copy" }
pre = ["rm -rf /tmp/rpmdb.copy && cp -a /usr/lib/sysimage/rpm /tmp/rpmdb.copy"]
[[row.check]]
# Details: "if the copy lists fewer packages than the live database -> copy again"
# glibc is always installed on a sles guest.
form = "regex"
pattern = '^glibc-'

# Card row 11 (sles). Rebuilds the indices of the LIVE database; the snapshot
# revert after the row restores it.
[[row]]
family = "sles"
command = "rpmdb --rebuilddb"
targets = ["sles15sp7"]
kind = "vm"
changes_state = true
kernel_dependent = false
[[row.check]]
# Details: "`--rebuilddb` rebuilds the indices from the installed package headers (man rpmdb)."
# A successful rebuild is silent: exit code only, tag-ineligible on purpose.
form = "exit_code"
equals = 0
```

Flags: `DBDIR` value is a judgment; the regex alternation is a judgment; the extra snapshot cycles.

### 13. `dev/lab/scenarios/packages/solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver.toml`

sles target: yes. Card rows: 5; three are family `sles` (`zypper verify --dry-run`, `zypper verify --dry-run --debug-solver`, `zypper verify`), none is `all`. Extended rows: 0 (existing rows are rhel and debian). New rows: 3. Housekeeping: delete the "Skipped card rows (no SLES target in this scenario)" comment block.

The target carries a `setup`. Reason: phase 2 has no outbound network, and a registered sles system has auto-refreshing repositories and services; zypper would fail to refresh, skip those repositories, and end with exit code 106 (`ZYPPER_EXIT_INF_REPOS_SKIPPED`, zypper(8) EXIT CODES), which would fail an exit-code check. Switching auto-refresh off in `setup` (guest scaffolding, runs offline, never tagged) makes zypper use the cached repository data. The card command itself stays untouched.

```toml
# (a) new target, after the alma9 target
[[target]]
name = "sles15sp7"
family = "sles"
release = "sles15sp7"
image = "sles15sp7-minimal-cloud"
setup = [
"zypper --non-interactive modifyservice --all --no-refresh",
"zypper --non-interactive modifyrepo --all --no-refresh",
]

# (b) no existing row extends

# (c) new rows, appended after the dpkg --audit row, in card order
# Card row 1 (sles). Details: "`--dry-run` tests the repair without doing
# anything to the system (man zypper); start here." The Details quote no
# output, so only the exit code is checked: tag-ineligible on purpose, as for
# dnf check and dpkg --audit. timeout_s is raised because loading the
# repository data of a registered system can exceed the 60 s default.
[[row]]
family = "sles"
command = "zypper verify --dry-run"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
timeout_s = 180

[[row.check]]
form = "exit_code"
equals = 0

# Card row 2 (sles). Details: "`--debug-solver` writes a solver test case to
# `/var/log/zypper.solverTestCase` and installs nothing (man zypper)."
# changes_state stays false: no package is installed or removed; the only
# write is the test case file under /var/log.
# The regex anchors on the path the Details name, in the command's output.
[[row]]
family = "sles"
command = "zypper verify --dry-run --debug-solver"
targets = ["sles15sp7"]
kind = "vm"
changes_state = false
kernel_dependent = false
timeout_s = 180

[[row.check]]
form = "exit_code"
equals = 0
[[row.check]]
form = "regex"
stream = "both"
pattern = '/var/log/zypper\.solverTestCase'

# Card row 5 (sles). The card's CONFIRM WITH HUMAN line: `zypper verify` without
# --dry-run installs and removes packages to repair dependencies, so it
# changes state (snapshot and revert). On the healthy base it has nothing to
# repair. Details quote no output: exit code only, tag-ineligible on purpose.
[[row]]
family = "sles"
command = "zypper verify"
targets = ["sles15sp7"]
kind = "vm"
changes_state = true
kernel_dependent = false
timeout_s = 180

[[row.check]]
form = "exit_code"
equals = 0
```

Flags: the `setup` lines and the debug-solver regex are judgments (see flag list).

## Flags

### (a) Package gaps (needs not covered by the six approved sles rows)

All names below are recalled, not checked; nothing was looked up in a sles repository.
- Row 1 of `asan-report-decode` (`gcc -g -O0 -fsanitize=address ...`): the AddressSanitizer runtime library for the guest's gcc (a `libasan<N>` package; rhel has its own `libasan` row, sles has none). If the `gcc` package does not pull it in, the link step fails and row 2 fails with it. Fix if it fails: a human requests a sles package row for that runtime.
- Rows 1 and 2 of `asan-report-decode` and row 1 of `valgrind-memcheck-report-decode`: the C library development files (`glibc-devel`, the analog of debian's approved `libc6-dev`). Expected to arrive as a dependency of `gcc`; not verified. Same fix path if `#include <stdlib.h>` fails.
- Row 1 of `valgrind-memcheck-report-decode`: valgrind on some distributions refuses to start without debug symbols for the dynamic loader (a debuginfo package, not among the six). alma9 and deb13 run without one, so it is probably fine; if the first sles run reports a mandatory redirect error at startup, that is a gap.
- Row 3 of the `package-history-sources-rpm-zypp-dnf-and-dpkg` mapping (`zypper-log`): the command may live in its own package `zypper-log`, which is not among the six. The card's own Pitfalls say whether sles ships it is not checked. If the minimal image lacks it, the row fails with command not found: a human decides about a package row.
- Base question, not a row gap: `gcc` and `valgrind` on SLES 15 come from add-on modules (recalled: Development Tools). Whether the registered base has that module active is unknown; if not, the phase-1 install of `gcc` and `valgrind` fails and scenarios 1, 2 and 8 stop at setup.

### (b) Container-only `all` rows sles cannot join

- `glibc-malloc-abort-messages-decode`: rows 1 and 2 (`strings -a <LIBC>`, one per target deb13 and alma9).
- `package-manager-lock-holder-before-any-delete`: rows 1 to 4 (`fuser -v <LOCKFILE>` and `ls -l <LOCKFILE>`, each for deb13 and alma9).

Both scenarios therefore get no sles target. Outside the fixed rules, a later task could decide to give these commands VM rows for sles; this mapping does not do that.

### (c) Judgments

1. `package-history` row `rpm -qa --last` (sles): the rhel twin is a container row. Since sles has no container image, the new row is `kind = "vm"`; the command needs nothing a container gave. Not flagged container-only.
2. `package-history` row `zypper-log`: Details only say it "lists zypper invocations", too vague for a regex. The strongest anchor is the table header `TIME PID VER CMD` shown in the zypper-log(8) example (read on this workstation, a newer zypper than SLES 15 SP7; the header is expected but not checked on the guest). `stream = "both"` is used because the progress line and the table may land on different streams. The `pre` is a judgment: it makes sure `/var/log/zypper.log` holds a line without installing a package (the dpkg row in the same scenario needs a package install for the same reason). `fixture = "natural"` because the pre is a genuine zypper run.
3. `rpm-database` row 1 regex: Details name two paths, rpm(8)'s `/var/lib/rpm` and the host's `/usr/lib/sysimage/rpm`. Which one a SLES 15 SP7 guest prints is not known to this task, so the pattern accepts either followed by a space; it does not check the backend word.
4. `rpm-database` `DBDIR = "/usr/lib/sysimage/rpm"` for the three rows that read it: `/var/lib/rpm` may be a symlink on sles, and `cp -a` copies a symlink as a symlink, so the copy would point back at the live database. The real directory is taken from the Details. The first sles run must confirm it with the `rpm --eval` row; if the real directory differs, edit the placeholder and the three `pre` strings together.
5. `rpm-database`: four snapshot/revert cycles in one scenario now (two on alma9, two on sles15sp7), each with a reboot; check against the 30-minute cap on the first run. `rpmdb --verifydb` on a copy and `rpmdb --rebuilddb` are checked by exit code only, like their rhel twins; no Details line quotes output for them.
6. `solver-conflict` `setup`: the two `zypper --non-interactive modify...` lines come from the `-F, --no-refresh` option of `modifyrepo` and `modifyservice` in the zypper man page read on this workstation (zypper 1.14.102; the SP7 zypper is older, so the long option name should be confirmed there). `modifyservice --all` may fail if the registration left no service (a repository-only registration); `setup` then fails and shows it. Drop that one line in that case.
7. `solver-conflict` row 2: the regex on `/var/log/zypper.solverTestCase` assumes zypper prints that path in its output when it writes the test case. The man page says the test case is written there but not that the path is printed. If the first run shows no such text, remove the regex check and keep `exit_code` (the row becomes tag-ineligible). Row 2 keeps `changes_state = false` (the card says it installs nothing).
8. `solver-conflict` rows 1, 2, 5: `timeout_s = 180` is a guess for repository loading on a registered system; the range allowed is up to 600.
9. `strace-last-syscalls-before-a-crash`: `PROG = "/usr/bin/sleep"` is one placeholder for all targets. Whether SLES 15 SP7 has `sleep` at that path is not verified. If it does not, split rows 1 to 3 per target as the glibc scenario does, with `/bin/sleep` for sles. The `tail` row's header regex (`% time ... syscall`) is strace 6.x/7.x format and should hold for the strace shipped with SP7.
10. `core-file-not-written-checklist` rows 3 and 4: on btrfs (the usual SLES root file system, not checked) `df -i` reports zero inodes but still ends with the mount point, so the existing regex holds.
11. `livepatch` row 1: kernel-dependent; sles kernels are expected to be built with livepatch support, so `/sys/kernel/livepatch` should exist. Not checked; a missing directory is a finding to report, not a scenario bug.
12. `coredumpctl` and `valgrind`/`asan` pre scripts are reused unchanged for sles. The `coredumpctl` pre sets the nine-argument pipe including `%F`; a kernel that does not know `%F` drops it, and the alma9 capture on kernel 5.14 already ran with it.

## Smoke scenario

Smoke scenario: `dev/lab/scenarios/process-core/core-dump-gates-rlimit-and-core-pattern.toml` - no packages (no phase-1 network at all), four `all` VM rows that only read `/proc` and the shell limit, and nothing in them depends on what SLES ships, so a failure points at the boot, not at the content.

## Coverage note

Coverage note: these additions cover `sles15sp7` only; `sles16` stays deferred (its image row exists but no scenario target is added here).

### Base size note (2026-12-10)

The SLES 15 SP7 Minimal-VM base has a root partition of about 1.5 GiB, which cannot hold the gcc toolchain that `asan-report-decode`, `coredumpctl-find-and-extract-a-core` and `valgrind-memcheck-report-decode` install (25 packages, 167.8 MiB install size; proven on 2026-12-10 by a timed in-guest install that failed with "needs 80KB on the / filesystem"). A grown copy of the registered `sles15sp7-devtools` base (virtual disk 8 GiB, root partition and file system extended) is built as a separate base `sles15sp7-lg` (a new `manual:` image row in `sources.txt`, file `sles15sp7-lg.qcow2`). The sles target of those three scenarios is retargeted to `image = "sles15sp7-lg"`; the other eight sles scenarios stay on `sles15sp7-devtools`. The original `SLES15-SP7-Minimal-VM` download is unchanged.

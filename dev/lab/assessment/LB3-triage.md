# LB3-6 T1: triage of the 19 failed rows of the first unattended lab run (2026-12-09)

Session `20261209-e1703b89`: `tools/lab run --all --max-hours 12`, 13 scenarios, 59 rows, 28 PASS, 12 NOCHECK, 19 FAIL (all classed `scenario bug`). Read-only triage: no guest was touched, `tools/lab` was not invoked, nothing but this file changed. Evidence: `/tmp/opencode/lb3-5-run.log`, `dev/cache/lab/sessions/20261209-e1703b89.json`, the 40 result files `dev/lab/results/20261209-*.json`, the nine scenarios, the nine cards, `dev/lab.md`, `dev/lab/g3-proposal.md`, `tools/lab`.

Honest limit. A failed command step leaves no result file (`dev/lab.md` line 164: a file is written for passes and for `card disagreement` only) and the session file keeps only the one-line reason. So the real guest output of the 18 failed command steps is not on disk; only the asan row 2 pre failure keeps text (see 2.5). Where a fix needs that output the row is in CAPTURE (section 3); nothing in this file is a guess about output text.

## 1. Summary

Groups by root cause (pairs = one row on one target):

| Group | Pairs | Rows | Handling |
| - | - | - | - |
| A. Scenario bug, cause and fix determined now | 6 | asan row 1 and row 2 on alma9 (missing `libasan`); strace-output-line-formats rows 1 and 2 on deb13 and alma9 (fixture lines carry a pid and time prefix, the card's `grep "^--- "` is anchored) | F1, F2 in section 6; LB3-7 re-run verifies |
| B. Scenario bug (provisional), real VM output needed | 9 | livepatch row 1 (2 pairs); solver-conflict row 3 alma9 (1); core-file-not-written rows 3 and 4 alma9 (2); coredumpctl row 1 (2); strace-last-syscalls row 1 (2) | CAPTURE C1 to C5, then F3 to F7 |
| C. Container row, real output needed, VM equivalent proposed | 4 | package-history rows 4 (alma9) and 5 (deb13); glibc-malloc row 1 on deb13 and alma9 | CAPTURE C6, C7, then F8, F9 (re-target or reshape) |
| Card disagreement | 0 | none found | |
| Environment | 0 | none | |
| No-fix, intentional | 0 | none outright; glibc-malloc may become one (output cap, see 2.8 and Open question 2) | |

Total 19 = 6 + 9 + 4. Counts per class as the tool printed them: scenario bug 19, card disagreement 0, environment 0, refused 0. The tool's class is a heuristic (`tools/lab` line 5284): `card disagreement` needs exit 127 or an `invalid/unrecognized/unknown/illegal option` message (line 5101), anything else failing a check is `scenario bug`. So "scenario bug 19" says only that neither sign appeared; it is no evidence that the cards are right. Section 2 reads each card sentence against the row.

## 2. Per-row triage

Tool facts used below (all in `tools/lab`):

- T1. A check reads `stdout` unless the row names `stream` (`_stream_text` line 916, `run_check` line 940; `dev/lab.md` section 5: `stdout` is the default). The failure reason text is `check <form> <detail>` joined by `; ` (`_failed_checks` line 5298); for `exit_code` the detail is the actual exit code (line 946), for a regex the detail is `no match`.
- T2. A step passes when every check passes and, unless an `exit_code` check is declared, the exit code is 0 (`evaluate` line 984 and its `clean` rule).
- T3. A result step keeps stdout only: `make_step` (line 1023) is fed `output` (lines 3863, 3886, 4444 build it from stdout; stderr goes to `StepOutcome.stderr` and is not stored). So the excerpts below never show stderr, even for passes (example: asan row 2 deb13 has `stdout_bytes` 0 and its stderr regex still matched at line 2).
- T4. A step keeps at most 64 KiB per stream (`STEP_READ_MAX_BYTES` line 69, `make_step` line 1025: more is cut and `truncated` set); the read ceiling that stops a step with class `environment` is 64 MiB (`RUN_CEILING_BYTES` line 71).
- T5. A failed `pre` or setup step keeps the first 200 printable characters of stdout excerpt plus stderr excerpt as the reason (`_setup_failure` line 4045, `SETUP_REASON_CHARS` line 4013).
- T6. A container step runs `--network=none --read-only --cap-drop=all` with only `/tmp` as a 64 MiB tmpfs (`CT_ISOLATION` line 4235). A row's `kind` must equal the target's image kind or the pair fails as `scenario bug` (lines 5718 to 5720).
- T7. `tools/lab up` boots VM targets only, installs the target's `packages`, runs the target's `setup`, and does not run any row `pre` (`up` line 5002, `dev/lab.md` section 2).

### 2.1 livepatch-state-sysfs-directory-modules-and-taint, row 1, both targets

```
FAIL  livepatch-state-sysfs-directory-modules-and-taint row 1 deb13  class scenario bug  check exit_code exit code 0; check regex no match
FAIL  livepatch-state-sysfs-directory-modules-and-taint row 1 alma9  class scenario bug  check exit_code exit code 0; check regex no match
```

Evidence.
- Reason (T1): the `exit_code` check (`equals = 2`) saw exit code 0, and the stderr regex `^ls: cannot access '/sys/kernel/livepatch'` found nothing. Exit 0 from `ls -la /sys/kernel/livepatch` means the path exists on both guests (kernels `6.12.118+deb13-cloud-amd64` and `5.14.0-741.27.1.el9_9.x86_64`, taken from the passing rows 2 and 3 of the same scenario).
- Scenario comment, row 1: "A stock kernel has no livepatch directory, so the expected real outcome is an ls error (exit 2); the checks record that finding." That assumption is what the run contradicts. `dev/lab/g3-proposal.md` (Other notes) had flagged it: "Whether the Debian 13 cloud kernel and the AlmaLinux 9 kernel have that directory is unverified ... the check should expect either outcome or the row stays untagged."
- Card sentence: "`/sys/kernel/livepatch` existed on one host (kernel 7.3.5) and was empty; what its entries mean is not checked." and Pitfall "One host only; other kernels are not checked." The card claims nothing about other kernels, so there is no disagreement.
- What `ls -la` printed on the guests is unknown (T3, no result file).

Diagnosis: `scenario bug` (provisional until C1): wrong expectation in the scenario.

Fix: CAPTURE C1, then F3 (section 6).

### 2.2 package-history-sources-rpm-zypp-dnf-and-dpkg, row 4, alma9 (container)

```
FAIL  package-history-sources-rpm-zypp-dnf-and-dpkg row 4 alma9  class scenario bug  check regex no match
```

Evidence.
- Reason: only the regex `^No transaction history` (stdout) did not match. Exit code and text of `dnf history` are unknown; the step was not a card disagreement (exit was not 127 and no rejected-option text), so `dnf` exists in the image.
- The row ran in `alma9-container`, i.e. `--read-only` with only `/tmp` writable (T6). Whether `dnf` can run its logging and cache there, and what it prints with an empty or absent history, is not in the cache. The pass of row 1 on the same target (`rpm -qa --last`, run `20261209-fa0724b8`) lists `yum-4.14.0-37.el9.alma.1.noarch` in its excerpt, which fits a dnf 4 stack, and shows nothing about history.
- Scenario comment: "A slim image has no history; a populated history is a legitimate alternative outcome the real run will show." The message text `No transaction history` was the author's expectation, not copied from `dnf`.
- Card sentence: "`dnf history` displays or uses the transaction history (cache: almalinux_9 dnf help)." It claims no message text.
- A container cannot be captured by T2 (`up` refuses container targets, lines 5011 to 5013).

Diagnosis: `scenario bug` (provisional): expected text invented in the scenario, and a container fixture that has no package history is the wrong place to check a history command.

Fix: CAPTURE C6 on a VM of the same image, then F8: re-target the row to a VM target and take the check from the capture.

### 2.3 package-history-sources-rpm-zypp-dnf-and-dpkg, row 5, deb13 (container)

T2: corrected - see T2 captures (the VM image has no `/var/log/dpkg.log` either; F8's "check stays" branch is wrong, entry 3 of the final list replaces it).

```
FAIL  package-history-sources-rpm-zypp-dnf-and-dpkg row 5 deb13  class scenario bug  check regex no match
```

Evidence.
- Reason: the regex ` install ` found nothing in stdout of `grep " install " /var/log/dpkg.log`. Either the file is missing (grep prints its error on stderr, stdout empty), or it has no install lines, or it differs; unknown.
- `dev/lab/g3-proposal.md` (section 2 table, Other notes): "Whether `/var/log/dpkg.log` exists in the slim image is unverified" and "that `/var/log/dpkg.log` exists in `debian:trixie-slim`" is listed as not verified.
- Scenario comment: "If the slim image has no dpkg.log the row fails, and that is the finding."
- Card sentence: "dpkg logs to `/var/log/dpkg.log` by default; `--log=<FILE>` sets another file. Install actions read `date time install pkg installed-version available-version` (cache: debian_13 dpkg man)." That is a statement about dpkg's default, and the card's Pitfall adds "The zypp and dpkg paths are defaults from their pages; whether a release changes them ... is not checked." A slim container that ships without the log does not contradict it.

Diagnosis: `scenario bug` (provisional): container fixture without package history (same shape as 2.2).

Fix: CAPTURE C6 (deb13 VM), then F8.

### 2.4 solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver, row 3, alma9 (VM)

```
FAIL  solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver row 3 alma9  class scenario bug  check regex no match
```

Evidence.
- Reason: the regex `^No problems found` (stdout) did not match `dnf check`. Exit code, stream and text unknown.
- Scenario comment: "A clean database prints that line." The line is the author's expectation, not copied from the tool.
- Card sentence: "`dnf check` looks for problems in the package database and `dpkg --audit` for broken packages (cache: dnf and dpkg help); they are not the same test as `zypper verify`." No output text is claimed.
- Twin: the debian row 4 (`dpkg --audit`, exit_code only) is a NOCHECK on purpose and ran clean.

Diagnosis: `scenario bug` (provisional): expected text not taken from the tool.

Fix: CAPTURE C2, then F4.

### 2.5 asan-report-decode, rows 1 and 2, alma9 (VM)

```
FAIL  asan-report-decode row 1 alma9  class scenario bug  check exit_code exit code 1
FAIL  asan-report-decode row 2 alma9  class scenario bug  /bin/ld: cannot find /usr/lib64/libasan.so.6.0.0 collect2: error: ld returned 1 exit status
```

Evidence.
- Row 2 reason is the first 200 characters of a failed `pre` (T5): the pre of row 2 runs `gcc -g -O0 -fsanitize=address -o repro /tmp/repro.c` and the linker says `/bin/ld: cannot find /usr/lib64/libasan.so.6.0.0`. Row 1 is that same `gcc` command as the row itself and its `exit_code` check (`equals 0`) saw exit code 1. One cause for both.
- Scenario target `alma9`: `packages = ["gcc"]`. The deb13 target installs `gcc`, `libc6-dev` and both asan rows passed there (runs `20261209-e1d01fe6`, `20261209-aee3e5e2`; the Debian gcc pulls `libasan8` through `libgcc-14-dev`).
- `dev/lab/g3-proposal.md` section 3 table: "none (`libgcc-14-dev` pulls `libasan8`), `libasan` | asan-report-decode | `-fsanitize=address` needs the runtime; ... the AlmaLinux `gcc` does not require `libasan` (checked in the 9 repodata requires)". The `libasan` rhel package row is approved (`dev/lab/sources.txt`: `package | libasan | rhel | - | distro | ... | yes`). The proposal's own caveat: it was "recalled from the RHEL 8 packaging" that gcc finds `libasan.so` once `libasan` is installed.
- The card is not involved: its commands are `gcc -g -O0 -fsanitize=address -o <BIN> <SRC>` and `./<BIN>`, and its Details say "Lines came from gcc 16.2.1 and its libasan, one host; other runtimes and families: not checked."

Diagnosis: `scenario bug`: the alma9 target lacks the approved package `libasan`. The linker names the missing runtime file.

Fix: F1 (apply now; the LB3-7 re-run is the verification of the caveat above).

### 2.6 core-file-not-written-checklist, rows 3 and 4, alma9 (VM)

```
FAIL  core-file-not-written-checklist row 3 alma9  class scenario bug  check regex no match
FAIL  core-file-not-written-checklist row 4 alma9  class scenario bug  check regex no match
```

Evidence.
- Rows: `df -h /tmp` and `df -i /tmp` (placeholder `CORE_DIR = "/tmp"`), check regex ` /tmp$`. The deb13 twins passed: `Filesystem      Size  Used Avail Use% Mounted on` then `tmpfs           988M  4.0K  988M   1% /tmp` (run `20261209-e150e4ff`, check matched at line 2) and the inode form (`20261209-ae34f54c`). So on deb13, `/tmp` is its own tmpfs mount and the line ends with `/tmp`.
- On alma9 the pattern failed; the actual `df` line is unknown. A line that ends with the mount point of the filesystem holding `/tmp` would end with another mount point if `/tmp` is not a separate mount there. That is a hypothesis; the passes of rows 1 and 2 on alma9 (runs `20261209-13033ba7`, `20261209-fec1a09e`) show nothing about mounts.
- Scenario comment: "The df line for /tmp ends with its mount point." The scenario then hard-codes the mount point as `/tmp`.
- Card sentence: "if `<CORE_DIR>` is missing, not writable, full, out of inodes, read-only, or over quota -> the write fails." The card claims nothing about which mount a directory is on.

Diagnosis: `scenario bug` (provisional until C3): the check asserts a mount point (`/tmp`) that is a per-image property, not a property of the card's command.

Fix: CAPTURE C3, then F5 (the new pattern is given; it is checked here against the deb13 text only).

### 2.7 coredumpctl-find-and-extract-a-core, row 1, both targets (VM)

```
FAIL  coredumpctl-find-and-extract-a-core row 1 deb13  class scenario bug  check regex no match
FAIL  coredumpctl-find-and-extract-a-core row 1 alma9  class scenario bug  check regex no match
```

Evidence.
- Reason: the regex `^TIME +PID +UID` did not match stdout of `coredumpctl list`. The pre steps both exited 0 (otherwise the reason would be the pre text, T5); `coredumpctl` exists (no exit 127 class).
- Scenario pre, decoded: line 1 `printf 'int main(void){volatile int*p=(int*)0;return*p;}\n' > /tmp/crash.c`; line 2 `sysctl -w 'kernel.core_pattern=|/usr/lib/systemd/systemd-coredump %P' ; bash -c 'ulimit -c unlimited; gcc -g -O0 -o /tmp/crash /tmp/crash.c; /tmp/crash; true'`.
- Passing twin evidence on the stock pattern: alma9 `cat /proc/sys/kernel/core_pattern` printed `|/usr/lib/systemd/systemd-coredump %P %u %g %s %t %c %h %d %F` (run `20261209-a4810f95`, 62 bytes, complete); deb13 printed `core` (run `20261209-1ca4857e`). The scenario's pre sets a pattern with one argument, `%P`, on both guests, where the alma9 stock pipe has nine. The scenario comment calls that on alma9 "the same line is harmless". Whether the handler accepts a one-argument call is not in any local source here; it is one of three candidate causes below.
- Candidate causes the capture must separate: (H1) the handler rejected the short argument list, so no entry exists; (H2) the entry was created after `coredumpctl list` ran (the handler is asynchronous, a race between pre and command); (H3) the header text differs from the regex. Output of `coredumpctl list` is unknown, so none can be ruled out.
- Card sentences: "`list` header on systemd 262: TIME PID UID GID SIG COREFILE EXE SIZE." and the Pitfall "Defaults are from systemd 262; releases not checked." The claim is version-qualified; guests run other systemd versions, so a different header would not make the card wrong. It would go into `Pitfalls` only.

Diagnosis: `scenario bug` (provisional until C4).

Fix: CAPTURE C4, then F6 (a decision table, no text before the capture).

### 2.8 glibc-malloc-abort-messages-decode, row 1, both targets (container)

```
FAIL  glibc-malloc-abort-messages-decode row 1 deb13  class scenario bug  check regex no match
FAIL  glibc-malloc-abort-messages-decode row 1 alma9  class scenario bug  check regex no match
```

Evidence.
- Rows: `strings -a /lib/x86_64-linux-gnu/libc.so.6` (deb13) and `strings -a /lib64/libc.so.6` (alma9); check regex `^free\(\): ` on stdout. The step ran (no exit 127), so `strings` exists; the packages `binutils` installed in the prep container (no setup failure).
- A step keeps only its first 64 KiB of stdout (T4) and checks run on the kept bytes only (T1 and `run_check` line 940). `strings -a` of a C library prints a long list; whether the allocator messages lie in the first 64 KiB is unknown. Both targets failing the same way with the same check is consistent with that, and equally with a message text difference; the evidence cannot tell them apart. The card says the file "holds 24 such messages here" (glibc 2.44, "one host; other versions and families: not checked"), so the card makes no claim for the guests' glibc.
- Card sentence: "`<LIBC>` is the C library, `/lib64/libc.so.6` here; other layouts not checked. It holds 24 such messages here; filter for `free():`, `malloc():`, `munmap_chunk():` or `realloc():`. Listed does not mean printed."
- Containers cannot be captured by T2; a VM that has `strings` shows the same libc facts (same distribution libc, point-release differences only).

Diagnosis: `scenario bug` (provisional until C7); may end as `no-fix, intentional` if the cap is the cause (the card's command is fixed and cannot be shortened by the scenario).

Fix: CAPTURE C7, then F9 (decision table).

### 2.9 strace-last-syscalls-before-a-crash, row 1, both targets (VM)

```
FAIL  strace-last-syscalls-before-a-crash row 1 deb13  class scenario bug  check regex no match
FAIL  strace-last-syscalls-before-a-crash row 1 alma9  class scenario bug  check regex no match
```

Evidence.
- Row: `tail -n 30 /tmp/summary.out`, pre `strace -c -o /tmp/summary.out /usr/bin/sleep 1 ; true` (a pre that cannot fail), check regex `^percent` on stdout, commented "The header line of the `-c` summary table."
- The sibling rows 2 and 3 of this scenario ran `strace` on the same guests with exit 0 (NOCHECK runs `20261209-405238d4`, `20261209-2d2bf06b`, `20261209-5224cb6e`, `20261209-e68ca803`), so `strace` works and the file normally exists.
- The text `percent` is not taken from strace output and the first line the guests print is unknown here; the exact header text is the thing to copy (T3: no output of a failed step is stored).
- Card sentence for the row: Summary "Read a saved trace from its end: the closing line gives the exit status or the signal, and the lines above it are the program's last calls." and Details "`-c` counts calls, time and errors per syscall (aggregate totals under `-f`) and cannot be combined with `-ff`." The card does not describe the `-c` table header.

Diagnosis: `scenario bug` (provisional until C5): header text of the `-c` table written from expectation.

Fix: CAPTURE C5, then F7.

### 2.10 strace-output-line-formats, rows 1 and 2, both targets (VM)

```
FAIL  strace-output-line-formats row 1 deb13  class scenario bug  check regex no match
FAIL  strace-output-line-formats row 1 alma9  class scenario bug  check regex no match
FAIL  strace-output-line-formats row 2 deb13  class scenario bug  check regex no match
FAIL  strace-output-line-formats row 2 alma9  class scenario bug  check regex no match
```

Evidence.
- Rows: `grep -n "^--- " /tmp/trace.out` (row 1, check `--- SIGTERM`) and `grep -n "^+++ " /tmp/trace.out` (row 2, check `killed by SIGTERM`). The pre of all three rows is `strace -f -o /tmp/trace.out -tt -y timeout 2 sh -c 'cat /does-not-exist-xyz; sleep 60' ; true`.
- The passing row 3 of the same scenario (`grep -n "= -1 "`, runs `20261209-316daec1` deb13 and `20261209-f3c3b8a5` alma9) shows what the fixture file looks like. deb13 output begins `4:903   07:41:52.156080 access("/etc/ld.so.preload", R_OK) = -1 ENOENT (No such file or directory)` and alma9 `3:1668  07:42:58.837453 arch_prctl(...) = -1 EINVAL (Invalid argument)`. After the `grep -n` line number there is a pid, then a time stamp, then the call: every line of this fixture starts with a pid.
- Card sentence: "with `-f` to stderr, other processes' lines carry a `[pid <PID>]` prefix and the traced command's own do not; `-f` with `-o` puts the bare pid number in front of every line." and "`-tt` stamps each line with wall-clock time". So with `-f -o ... -tt` no line can start with `--- ` or `+++ `, and `grep -n "^--- "` / `grep -n "^+++ "` print nothing, which is exactly "regex no match" for both rows and both targets. The card's two commands assume a trace without pid and time prefix. Row 3 passes only because its pattern `= -1 ` is not anchored.
- The card claim is right and the scenario fixture contradicts it: the fixture does not have the shape that the card's grep rows are written for.

Diagnosis: `scenario bug`: the fixture's options (`-f`, `-o` with `-f`, `-tt`) put a prefix before every line.

Fix: F2 (apply now). The signal and closing lines of the replacement fixture are standard `strace` behaviour but have not been seen here; the LB3-7 re-run verifies them (a second FAIL on these rows means: re-triage with C8, section 3 optional capture).

## 3. CAPTURE

For T2. All captures use `./tools/lab up <scenario> --keep --target <T>` on VM targets only (T7: `up` installs the target's `packages` and runs the target's `setup`, but never a row `pre`). The shell on the guest is bash; commands run as root (`sudo` on the `lab` user, passwordless per `dev/lab.md` section 8). The idiom `<cmd> 2>/dev/null | cat -A; echo "rc=${PIPESTATUS[0]}"` shows stdout alone with control characters visible plus the exit code; `<cmd> 2>&1 >/dev/null | cat -A` shows stderr alone. `cat -A` marks line ends with `$`, so exact header text and trailing spaces are visible. A command that appears below with the label "scenario's own pre" is copied from the scenario (decoded TOML) and is the only state change in the list (files in `/tmp`, one sysctl); nothing else writes to the guest except `dnf`'s own log and cache when `dnf` runs. T2 pastes the outputs verbatim into the file the orchestrator names and does not interpret them.

Boot sharing. Commands that read an image or kernel property only (C1, C2, C3, C6) do not depend on the scenario's packages or pre, so rows on the same image may share one boot: one `alma9-genericcloud` VM (suggested scenario `solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver`, target `alma9`, no packages) serves C1, C2, C3, C6 alma9; one `debian13-genericcloud` VM (same scenario, target `deb13`) serves C1, C6 deb13. C4, C5, C7 need the target's own packages (and C4, C5 their pre) and use their own scenario.

| Capture | Scenario (target) | Kind | Commands | Decides |
| - | - | - | - | - |
| C1 | livepatch-state-sysfs-directory-modules-and-taint (deb13, alma9) | vm | 3 | F3 pattern for row 1 |
| C2 | solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver (alma9) | vm | 3 | F4 check for row 3 |
| C3 | core-file-not-written-checklist (alma9) | vm | 3 | whether F5 applies as written |
| C4 | coredumpctl-find-and-extract-a-core (deb13, alma9) | vm | 2 pre + 7 | F6 branch |
| C5 | strace-last-syscalls-before-a-crash (deb13, alma9) | vm | 1 pre + 4 | F7 pattern |
| C6 | solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver (alma9 for dnf, deb13 for dpkg), VM equivalent of the container rows | vm | 3 (alma9) and 3 (deb13) | F8 target and check |
| C7 | asan-report-decode (deb13, alma9), VM equivalent of the container rows | vm | 6 each | F9 branch |
| C8 (optional) | strace-output-line-formats (deb13, alma9) | vm | 1 pre + 3 | only if the LB3-7 re-run of F2 fails |

The commands, in order.

C1 (each of deb13 and alma9):
1. `ls -la /sys/kernel/livepatch 2>&1 | cat -A; echo "rc=${PIPESTATUS[0]}"`: exact text and exit code of the card row; decides the regex.
2. `ls -A /sys/kernel/livepatch | wc -l`: whether the directory is empty (matches the card's "was empty" case).
3. `uname -r`: ties the finding to a kernel.

C2 (alma9):
1. `dnf check 2>/dev/null | cat -A; echo "rc=${PIPESTATUS[0]}"`: stdout text and exit code.
2. `dnf check 2>&1 >/dev/null | cat -A`: whether anything goes to stderr.
3. `dnf --version | head -n 2`: dnf version for the scenario comment.
Decides: if stdout is empty and rc is 0, the row becomes `exit_code` only (as the debian `dpkg --audit` row); if a line is printed, the regex is that line.

C3 (alma9; the same commands on deb13 are not needed, its rows passed):
1. `df -h /tmp 2>&1 | cat -A`
2. `df -i /tmp 2>&1 | cat -A`
3. `findmnt -T /tmp 2>&1 | cat -A`: the mount holding `/tmp`.
Decides: F5 applies if the second line of the outputs of commands 1 and 2 ends with a mount point (a word starting with `/`) and the entry is not wrapped over two lines; any other shape: re-triage.

C4 (each of deb13 and alma9). Scenario's own pre, in order:
- pre 1: `printf 'int main(void){volatile int*p=(int*)0;return*p;}\n' > /tmp/crash.c`
- pre 2: `sysctl -w 'kernel.core_pattern=|/usr/lib/systemd/systemd-coredump %P' ; bash -c 'ulimit -c unlimited; gcc -g -O0 -o /tmp/crash /tmp/crash.c; /tmp/crash; true'`
Then:
1. `cat /proc/sys/kernel/core_pattern`: confirms the pattern in force.
2. `coredumpctl list 2>&1 | cat -A; echo "rc=${PIPESTATUS[0]}"`: the row as the scenario ran it, straight after the pre.
3. `sleep 5; coredumpctl list 2>&1 | cat -A; echo "rc=${PIPESTATUS[0]}"`: separates the race (H2) from H1.
4. `journalctl -b --no-pager 2>&1 | grep -i coredump | tail -n 20`: whether the handler logged an error such as a rejected argument list.
5. `ls -l /var/lib/systemd/coredump/ 2>&1`: whether a core file was stored.
6. `systemctl --version | head -n 1`: systemd version for the card Pitfalls.
7. `bash -c 'ulimit -Hc'`: the hard core limit (rules out a limit that blocks the pre's `ulimit -c unlimited`).

C5 (each of deb13 and alma9). Scenario's own pre:
- pre: `strace -c -o /tmp/summary.out /usr/bin/sleep 1 ; true`
Then:
1. `tail -n 30 /tmp/summary.out | cat -A; echo "rc=${PIPESTATUS[0]}"`: the row's exact output; the header line gives F7 its pattern.
2. `ls -l /tmp/summary.out 2>&1`: confirms the file exists.
3. `strace --version | head -n 1`: strace version for the scenario comment.

C6 (alma9 for `dnf history`, deb13 for `dpkg.log`). VM equivalent of the container rows; outputs describe the VM image, not the container.
alma9:
1. `dnf history 2>/dev/null | cat -A; echo "rc=${PIPESTATUS[0]}"`
2. `dnf history 2>&1 >/dev/null | cat -A`
3. `dnf --version | head -n 2`
deb13:
1. `ls -l /var/log/dpkg.log* 2>&1`
2. `grep " install " /var/log/dpkg.log 2>/dev/null | head -n 3 | cat -A; echo "rc=${PIPESTATUS[0]}"`: the card row (first lines only).
3. `grep " install " /var/log/dpkg.log 2>&1 >/dev/null | head -n 3`: its error text, if any.

C7 (asan scenario, each target; `LIBC` is `/lib/x86_64-linux-gnu/libc.so.6` on deb13 and `/lib64/libc.so.6` on alma9, the paths of the failed scenario). The asan targets carry `gcc`, which depends on `binutils` on both families; if `strings` is absent command 1 says so.
1. `command -v strings`
2. `strings -a LIBC | wc -c`: total size of the output (compare with 65536).
3. `strings -a LIBC | grep -b -n -m 3 '^free(): '`: line number and byte offset (`-b`) in the output of the first three allocator lines; an offset above 65536 is the cap.
4. `strings -a LIBC | head -c 65536 | grep -c '^free(): '`: how many are inside the first 64 KiB the step keeps.
5. `strings -a LIBC | head -c 65536 | grep -c '^GLIBC_'`: whether version strings (a weaker positive pattern for F9 option C) fall inside the first 64 KiB.
6. `strings -a LIBC | grep -b -n -m 5 'free()'`: only if command 3 printed nothing (the message text differs).

C8 (optional, deb13 and alma9, only after a failed LB3-7 re-run of F2). Scenario's own pre:
- pre: `strace -f -o /tmp/trace.out -tt -y timeout 2 sh -c 'cat /does-not-exist-xyz; sleep 60' ; true`
Then: `head -n 5 /tmp/trace.out | cat -A`, `grep -n -c '^--- ' /tmp/trace.out`, `grep -n -c '^+++ ' /tmp/trace.out`. Confirms the prefix finding of 2.10. The F2 replacement fixture itself is not part of this list (it is not the scenario's own pre).

## 4. NOCHECK and count reconciliation

The 12 NOCHECK lines, each an intentional `exit_code`-only check (the scenario comment says so; all 12 ran clean):

- package-manager-lock-holder-before-any-delete row 1 deb13 and alma9 (`fuser -v`): comment "the exit_code check declares that expectation. exit_code is not a positive check, so the row stays tag-ineligible ("no output check")".
- rpm-database-check-on-a-copy-before-rebuild alma9 rows 3 (`cp -a`, "only the exit code is checked, so the row is tag-ineligible on purpose"), 5 (`rpmdb --verifydb`, "tag-ineligible on purpose") and 10 (`rpmdb --rebuilddb`, "tag-ineligible on purpose"); deb13 row 9 (`dpkg --audit`, "tag-ineligible on purpose").
- solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver row 4 deb13 (`dpkg --audit`): "only the exit code is checked: tag-ineligible on purpose".
- asan-report-decode row 1 deb13 (`gcc ...`): "the only check is exit_code (not positive); the row stays tag-ineligible on purpose".
- strace-last-syscalls-before-a-crash rows 2 and 3 on deb13 and alma9 (four lines): "only the exit code is checked: tag-ineligible on purpose" (both rows).

ASSESS `rows_without_check=13` against 12 NOCHECK lines. The session file's per-scenario counts are lock-holder 2, rpm-database 4, solver 1, asan 2, strace-last 4 = 13. The 13th is asan row 1 alma9, whose only check is `exit_code` and which went FAIL (exit 1, section 2.5), so it counts as "without a positive check" in the ASSESS line but prints as FAIL. The 46 rows with a check (6+3+2+2+1+2+8+8+2+2+2+6+2 across the 13 scenarios in run order) plus 13 equal the 59 rows.

41 run ids against 40 result files. The log has 28 PASS and 12 NOCHECK lines, each with a run id: 40. The session file holds 58 distinct non-null run ids in all (40 for PASS or NOCHECK plus 18 for FAIL pairs; asan row 2 alma9 failed in its pre and has `run_id` null); the set of the 40 PASS or NOCHECK ids is identical to the 40 file names `dev/lab/results/20261209-*.json` (checked with python), and no FAIL id has a file (as `dev/lab.md` line 164 says). So no 41st id exists; the figure 41 was a miscount (`ls dev/lab/results` also lists 14 files of 2026-12-08 from earlier sessions, 54 in all).

## 5. Open questions for the human

1. Persist failed-step output. Everything in CAPTURE exists because a failed step's stdout and stderr are dropped (T3, `dev/lab.md` line 164). A tool change (keep at most 512 bytes of stdout and stderr of a failed command step in the session file, behind the same `lib.printable` and secret masking as an excerpt) would make a re-run diagnose itself, and container rows could then be diagnosed without a VM. It touches `tools/lab` and the session file format, so it is outside LB3-6 T1; it needs a task and the human's go-ahead.
2. glibc-malloc: if C7 shows the allocator lines lie past the first 64 KiB of `strings -a` output (F9 options), which result is wanted: (A) accept the row as `exit_code`-only (tag-ineligible, no card claim checked), (B) raise or make per-row the 64 KiB step cap (a tool and `dev/lab.md` change), or (C) keep a weaker positive check (`^GLIBC_`) that proves only that `strings` ran. The orchestrator can pick A or C inside the LB3-7 scope; B needs a decision.
3. package-history rows 4 and 5: F8 re-targets two rows from the container to a VM target, which adds two `[[target]]` blocks to that scenario. The scenario is in `dev/lab/scenarios`, not on the human-approval list in `AGENTS.md`, so the orchestrator may do it; it is named here because it changes the scenario's shape. If C6 shows the VM image also lacks the thing the row reads (no `dpkg.log`, or `dnf history` empty), the row cannot earn a tag on the images the lab has: say whether it stays as a recorded finding in the scenario comment (the scenario's own wording: "that is the finding") or is dropped.
4. No card text is proposed for change. Possible Pitfalls additions (the systemd version of the guests for `coredumpctl list`, the strace version) depend on C4 and C5 and go through the review gate and `dev/AUDIT.md` only if they alter an existing claim; none does at present.

## 6. Fix list for LB3-7 (mechanical)

Order: F1 and F2 now; F3 to F9 after T2's captures. Every edit is in `dev/lab/scenarios/` only. The verification is the LB3-7 re-run of the nine scenarios.

F1. `dev/lab/scenarios/process-core/asan-report-decode.toml`, target `alma9`, field `packages`: replace `packages = ["gcc"]` with `packages = ["gcc", "libasan"]`. (`libasan` is an approved rhel package, `dev/lab/sources.txt`.) Fixes asan row 1 and row 2 on alma9. If the re-run still fails with a linker message, the message names the missing file: re-triage.

F2. `dev/lab/scenarios/process-core/strace-output-line-formats.toml`, row 1 (`grep -n "^--- " <TRACE>`) and row 2 (`grep -n "^+++ " <TRACE>`), field `pre`: replace the value with
`pre = ["strace -o /tmp/trace.out sh -c 'cat /does-not-exist-xyz; kill -TERM $$' ; true"]`
(no `-f`, no `-tt`, so no pid and no time stamp precede a line; the traced `sh` ends itself with SIGTERM, which gives a signal line and a `killed by SIGTERM` closing line). Row 3 keeps its current `pre` (it passes). Change the file's top comment sentence "Every row re-creates the same fixture in its pre" to say that rows 1 and 2 use a trace without pid and time prefix, because their commands anchor at the line start, and row 3 keeps the `-f -o -tt -y` trace. The checks (`--- SIGTERM`, `killed by SIGTERM`) and `fixture = "injected"` stay. Not yet seen on a guest: if the re-run fails, take C8.

F3. `dev/lab/scenarios/packages/livepatch-state-sysfs-directory-modules-and-taint.toml`, row 1, after C1. Replace both `[[row.check]]` blocks by one positive check on stdout, pattern copied from the first line of C1 command 1 stdout (expected: the `ls -l` `total` line, written as a regex such as `^total [0-9]+$`; use the real text), and rewrite the comment to say that the directory exists on both guest kernels (exit 0 in the LB3-5 run; kernels `6.12.118+deb13-cloud-amd64` and `5.14.0-741.27.1.el9_9.x86_64`). If C1 shows rc 0 and a non-empty directory, keep the same check and add the entry names to the comment only. Do not keep the `exit_code` check with `equals = 2`.

F4. `dev/lab/scenarios/packages/solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver.toml`, row 3 (`dnf check`), after C2. Branch by C2: (a) stdout empty and rc 0: replace the regex check with `form = "exit_code"`, `equals = 0`, and say in the comment "a clean dnf database prints nothing; only the exit code is checked: tag-ineligible on purpose" (the wording of the `dpkg --audit` row); (b) stdout has a line: regex from that line, stream `stdout`; (c) the message is on stderr: same with `stream = "stderr"`. Remove the sentence "A clean database prints that line."

F5. `dev/lab/scenarios/process-core/core-file-not-written-checklist.toml`, rows 3 (`df -h <CORE_DIR>`) and 4 (`df -i <CORE_DIR>`), after C3, only if C3 confirms the line for `/tmp` ends with a mount point: replace `pattern = ' /tmp$'` by `pattern = ' /\S*$'` in both rows and change the two comments from "ends with its mount point" to "ends with the mount point of the file system that holds <CORE_DIR>; the guest images differ in whether /tmp is a mount". The pattern matches the known deb13 lines (`tmpfs           988M  4.0K  988M   1% /tmp` and the inode line, checked with python `re`, MULTILINE) and not the header line; whether it matches the alma9 line is exactly what C3 shows (if the alma9 line is any other shape, re-triage).

F6. `dev/lab/scenarios/process-core/coredumpctl-find-and-extract-a-core.toml`, row 1 pre line 2, after C4, branch by what C4 shows:
- (H1) the journal shows the handler refused the short argument list, or `core_pattern` handler produced no entry: replace the pre's sysctl value with the full stock list, `sysctl -w 'kernel.core_pattern=|/usr/lib/systemd/systemd-coredump %P %u %g %s %t %c %h %d %F'` (this text is the alma9 stock pattern from result `20261209-a4810f95`); keep the rest of the line.
- (H2) the second `coredumpctl list` (after `sleep 5`) prints the entry and the first does not: append `; sleep 5` to the end of pre line 2.
- (H3) the entry is listed straight away and only the header differs: change the regex to the real header words and spacing copied from C4 and add the systemd version to the comment.
- None of these: re-triage.
In every case remove the comment sentence "so the same line is harmless" on alma9 unless C4 shows it true.

F7. `dev/lab/scenarios/process-core/strace-last-syscalls-before-a-crash.toml`, row 1 (`tail -n 30 <TRACE>`), check pattern `^percent`, after C5: replace by `^` plus the first characters of the header line exactly as C5 command 1 prints them (escape regex metacharacters with a backslash), and keep the comment line about the `-c` summary table header. Do not touch rows 2 and 3.

F8. `dev/lab/scenarios/packages/package-history-sources-rpm-zypp-dnf-and-dpkg.toml`, rows 4 and 5, after C6:
- add `[[target]]` blocks `name = "alma9-vm"`, `family = "rhel"`, `release = "rhel9"`, `image = "alma9-genericcloud"` and `name = "deb13-vm"`, `family = "debian"`, `release = "debian13"`, `image = "debian13-genericcloud"` (no packages);
- row 4: `targets = ["alma9-vm"]`, `kind = "vm"`; check regex copied from the first line C6 prints for `dnf history` (or, if it prints nothing and rc 0, `form = "exit_code"` and a "tag-ineligible on purpose" comment);
- row 5: `targets = ["deb13-vm"]`, `kind = "vm"`; check regex ` install ` stays if C6 shows install lines, otherwise stop and take Open question 3;
- row 1 keeps `kind = "container"` on `alma9`; fix the top comment sentence "Package queries with no kernel dependence: container rows" to say rows 4 and 5 need package history and run on the VM image.

F9. `dev/lab/scenarios/process-core/glibc-malloc-abort-messages-decode.toml`, row 1 on both targets, after C7:
- if C7 command 3 prints an offset above 65536 (or command 4 prints 0) on a target: the first 64 KiB the step keeps contain no allocator line. Apply option A or C of Open question 2 (A: replace the check by `form = "exit_code"`, `equals = 0` and a "tag-ineligible on purpose; the allocator lines lie past the 64 KiB step cap" comment; C: replace the pattern by `^GLIBC_` only if C7 command 5 printed a count above 0 on that target), and record B as a tool task;
- if C7 command 3 prints lines at an offset below 65536 and the check still failed: the check text is wrong, take the real first line from C7 command 3 and re-triage;
- if C7 command 3 printed nothing: take C7 command 6 and re-triage (the message text of that glibc differs: card Details are version-qualified, "Messages came from glibc 2.44, one host; other versions and families: not checked", so that goes to the card Pitfalls through the review gate, not into the scenario).

## T2 captures

Run 2026-12-09 10:16 to about 10:35 CET by `./tools/lab up <scenario> --target <T> --keep`, one capture per ssh call. Every command ran as `ssh ... lab@127.0.0.1 "sudo -n bash -c '<command>'"` (root in bash, like `REMOTE_RUN`, `tools/lab` line 3017), stdin `/dev/null`, stdout and stderr together into one file. Nothing was piped on the guest beyond the `cat -A`, `head`, `wc` and `grep` that the C-list itself contains. Raw files: `/tmp/opencode/lb3-6-capture/<C>-<target>/NN-<name>.txt`, with `.cmd` (the command) and `.rc` (exit code of the whole ssh call; it is 0 for the `echo "rc=..."` forms and the inner exit code is the `rc=` line in the file). Byte sizes are in the headings below. `cat -A` marks each line end with `$`: below the `$` is removed in the quoted excerpts unless the `$` matters. Local fix tests: `/tmp/opencode/lb3-6-capture/test_fixes.py` (python `re.MULTILINE`, as `run_check`).

All eight items were captured. No `up` failed. Phase 1 package installs ran only for targets that list packages (the lists of the scenarios named below).

| Item | VM id | Scenario / target | Boot (`up` wall time) | Result |
| - | - | - | - | - |
| C1, C2, C3, C6 alma9 | `up-d9a6f585` port 10022 | solver-conflict... / alma9 (no packages) | 24 s | captured |
| C1, C6 deb13 | `up-2f82dfd9` port 10023 | solver-conflict... / deb13 (no packages) | 27 s | captured (this VM ran for about 1 minute next to the previous one, see T2 open question 1) |
| C4 deb13 | `up-63209fe6` port 10022 | coredumpctl-find... / deb13 (gcc, libc6-dev, systemd-coredump) | 39 s | captured |
| C4 alma9 | `up-854d1f84` port 10022 | coredumpctl-find... / alma9 (gcc) | 56 s | captured |
| C5, C8 deb13 | `up-9fea0946` port 10023 | strace-last... / deb13 (strace) | 33 s | captured |
| C5, C8 alma9 | `up-19423682` port 10022 | strace-last... / alma9 (strace) | 51 s | captured |
| C7 deb13 | `up-804a1beb` port 10022 | asan-report-decode / deb13 (gcc, libc6-dev) | 39 s | captured |
| C7 alma9 | `up-a683ce62` port 10022 | asan-report-decode / alma9 (gcc) | 58 s | captured |

Every VM was stopped and destroyed after its set (see open question 1 for how). The C6 and C1 sets used the solver scenario's VMs as the table suggested; the VM images are the same `debian13-genericcloud` and `alma9-genericcloud` as the failed rows.

### C1 (livepatch, both targets)

1. `ls -la /sys/kernel/livepatch 2>&1 | cat -A; echo "rc=${PIPESTATUS[0]}"`, inner exit 0 on both.
   - deb13 (99 bytes): `total 0` / `drwxr-xr-x  2 root root 0 Dec  9 09:17 .` / `drwxr-xr-x 16 root root 0 Dec  9 09:17 ..` / `rc=0`.
   - alma9 (101 bytes): `total 0` / `drwxr-xr-x.  2 root root 0 Dec  9 09:16 .` / `drwxr-xr-x. 17 root root 0 Dec  9 09:16 ..` / `rc=0` (SELinux dot after the mode on alma9).
2. `ls -A /sys/kernel/livepatch | wc -l`: `0` on both (empty directory, exit 0).
3. `uname -r`: deb13 `6.12.118+deb13-cloud-amd64`, alma9 `5.14.0-741.27.1.el9_9.x86_64`.

Finding: the directory exists on both guest kernels and is empty, the row's real outcome is exit 0 and no error. T1's diagnosis (wrong expectation) is confirmed. The card's sentence "existed ... and was empty" holds on both guests.

### C2 (`dnf check`, alma9)

1. stdout form (5 bytes): the file holds only `rc=0` (stdout of `dnf check` is empty).
2. stderr form (0 bytes): nothing on stderr.
3. `dnf --version | head -n 2` (89 bytes): `4.14.0` / `  Installed: dnf-0:4.14.0-37.el9.alma.1.noarch at Mon 30 Nov 2026 04:31:48 AM GMT`.

Finding: a clean `dnf check` prints nothing on either stream and exits 0. The scenario's `^No problems found` is not text of this dnf. T1 branch (a) applies.

### C3 (`df`, alma9)

1. `df -h /tmp` (91 bytes): `Filesystem      Size  Used Avail Use% Mounted on` / `/dev/vda4       8.8G  873M  7.9G  10% /`.
2. `df -i /tmp` (101 bytes): `Filesystem      Inodes IUsed   IFree IUse% Mounted on` / `/dev/vda4      4614656 27311 4587345    1% /`.
3. `findmnt -T /tmp` (124 bytes): `TARGET SOURCE    FSTYPE OPTIONS` / `/      /dev/vda4 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota`.

Finding: on alma9 `/tmp` is not a mount; the file system holding it is `/` (xfs). Both second lines end with a mount point (`/`) and are not wrapped, so F5's condition holds. Class stays `scenario bug`.

### C4 (`coredumpctl`, both targets; pre 1 and pre 2 run verbatim first, both exit 0)

Pre 2 output, both targets (129 bytes): `kernel.core_pattern = |/usr/lib/systemd/systemd-coredump %P` and `bash: line 1:  <pid> Segmentation fault      (core dumped) /tmp/crash`.

| Command | deb13 (systemd 257) | alma9 (systemd 252) |
| - | - | - |
| 1 `cat /proc/sys/kernel/core_pattern` (38 bytes) | `\|/usr/lib/systemd/systemd-coredump %P` | same |
| 2 `coredumpctl list` right after the pre (26 bytes) | `No coredumps found.` then `rc=1` | same |
| 3 same after `sleep 5` (26 bytes) | `No coredumps found.` then `rc=1` | same |
| 4 `journalctl -b --no-pager \| grep -i coredump \| tail -n 20` | 1025 bytes, key line below | 905 bytes, key line below |
| 5 `ls -l /var/lib/systemd/coredump/` (8 bytes) | `total 0` | `total 0` |
| 6 `systemctl --version \| head -n 1` | `systemd 257 (257.13-1~deb13u1)` | `systemd 252 (252-79.el9_9.1.alma.1)` |
| 7 `bash -c 'ulimit -Hc'` (2 bytes) | `0` | `0` |

Key journal line, both targets: `systemd-coredump[<pid>]: Not enough arguments passed by the kernel (1, expected between 6 and 9).`

Finding: H1. The handler refuses the one-argument `core_pattern` on both guests, so no core is stored and `coredumpctl list` says `No coredumps found.` (exit 1) both at once and after 5 s (H2 ruled out). The header regex (H3) was never exercised: no entry exists, so the real header text of `list` on systemd 252 and 257 is still unseen. The scenario comment "on alma9 the same line is harmless" is false: it replaces the nine-argument stock pattern with the one-argument one and breaks the handler there as well. The hard core limit of a fresh root shell is 0 (command 7); the pre raises it (`ulimit -c unlimited` as root) and the crasher printed `(core dumped)`, so that is not a cause.

### C5 (`strace -c` summary, both targets; pre exit 0)

1. `tail -n 30 /tmp/summary.out | cat -A; echo "rc=${PIPESTATUS[0]}"` (1410 bytes each), inner exit 0. Line 1 on both targets: `% time     seconds  usecs/call     calls    errors syscall` (the `$` after `syscall`, no trailing blanks), line 2 is a row of dashes, last line `100.00    0.000000           0       109        14 total` (deb13) and `100.00    0.000295           2       112        15 total` (alma9).
2. `ls -l /tmp/summary.out`: deb13 `-rw-r--r-- 1 root root 1382 Dec  9 09:21 /tmp/summary.out`; alma9 `-rw-r--r--. 1 root root 1382 Dec  9 09:22 /tmp/summary.out`.
3. `strace --version | head -n 1`: deb13 `strace -- version 6.13`, alma9 `strace -- version 6.12`.

Finding: the header line starts with `% time`, not `percent`. Same text on both targets. T1's diagnosis (header written from expectation) confirmed.

### C6 (package history on the VM images)

alma9 (`up-d9a6f585`):
1. `dnf history 2>/dev/null | cat -A; echo "rc=${PIPESTATUS[0]}"` (167 bytes): `ID     | Command line             | Date and time    | Action(s)      | Altered` / `-------------------------------------------------------------------------------` / `rc=0`. No history rows.
2. stderr form (0 bytes): empty.
3. `dnf --version | head -n 2` (89 bytes): `4.14.0` / `  Installed: dnf-0:4.14.0-37.el9.alma.1.noarch at Mon 30 Nov 2026 04:31:48 AM GMT`.

deb13 (`up-2f82dfd9`):
1. `ls -l /var/log/dpkg.log* 2>&1` (66 bytes): `ls: cannot access '/var/log/dpkg.log*': No such file or directory`.
2. `grep " install " /var/log/dpkg.log 2>/dev/null | head -n 3 | cat -A; echo "rc=${PIPESTATUS[0]}"` (5 bytes): `rc=2` (stdout empty).
3. `grep " install " /var/log/dpkg.log 2>&1 >/dev/null | head -n 3` (51 bytes): `grep: /var/log/dpkg.log: No such file or directory`.

Finding: on the VM the dnf history is empty but prints a table header on stdout with exit 0 (the container text is not known: containers cannot be captured, the row is re-targeted so it does not matter). The deb13 genericcloud image has no `/var/log/dpkg.log` at all, so a fresh VM without package installs has nothing for ` install `; the file will exist after an `apt-get install` (phase 1 runs `apt-get install -y ...` for the target's packages, `tools/lab` line 4016), which is the proposed route for entry 3.

### C7 (`strings -a` of libc, asan VMs)

| Command | deb13 (`/lib/x86_64-linux-gnu/libc.so.6`) | alma9 (`/lib64/libc.so.6`) |
| - | - | - |
| 1 `command -v strings` | `/usr/bin/strings` | `/bin/strings` |
| 2 `strings -a LIBC \| wc -c` | `166689` | `429679` |
| 3 `strings -a LIBC \| grep -b -n -m 3 '^free(): '` (127 bytes each) | `17266:129750:free(): invalid pointer` / `17268:129790:free(): invalid size` / `18175:148667:free(): too many chunks detected in tcache` | `16495:123842:free(): invalid pointer` / `16496:123866:free(): invalid size` / `17425:143608:free(): too many chunks detected in tcache` |
| 4 `... \| head -c 65536 \| grep -c '^free(): '` (inner exit 1) | `0` | `0` |
| 5 `... \| head -c 65536 \| grep -c '^GLIBC_'` | `43` | `37` |
| 6 `grep 'free()'` fallback | not run (command 3 printed lines) | not run |

Finding: the cap. The first `free(): ` line starts at byte 129750 (deb13) and 123842 (alma9) of the `strings -a` output, about twice the 65536 bytes a step keeps; none lies inside the first 64 KiB. So the check `^free\(\): ` on the kept bytes cannot match even though the text is exactly right. These are VM libcs, not the container libcs; offsets of this size cannot move below 65536 by a point release. The file text matches the check, which is a scenario bug (cap), not a card disagreement.

### C8 (strace-output-line-formats pre, both targets; the scenario's own pre, exit 0, stderr `cat: /does-not-exist-xyz: No such file or directory`)

1. `head -n 5 /tmp/trace.out | cat -A`: deb13 (535 bytes) line 1 `823   09:21:07.569305 execve("/usr/bin/timeout", ["timeout", "2", "sh", "-c", "cat /does-not-exist-xyz; sleep 6"...], 0x7ffe38a05a08 /* 16 vars */) = 0$`; alma9 (522 bytes) line 1 `1456  09:22:21.270984 execve("/bin/timeout", ["timeout", "2", "sh", "-c", "cat /does-not-exist-xyz; sleep 6"...], 0x7fff69d98288 /* 16 vars */) = 0$`. Every one of the five lines on both targets starts with the pid, blanks and `HH:MM:SS.ffffff`.
2. `grep -n -c '^--- ' /tmp/trace.out`: `0` on both (inner exit 1).
3. `grep -n -c '^+++ ' /tmp/trace.out`: `0` on both (inner exit 1).

Finding: confirms 2.10. No line of the trace begins with `--- ` or `+++ `, so the card's two anchored greps print nothing on this fixture. Note the greps are the card's commands and cannot change, so no check edit can fix rows 1 and 2: the fixture must change (F2). The capture list did not include a read of the signal lines inside the real trace, so the exact text of the `--- SIGTERM {...} ---` and `+++ killed by SIGTERM +++` lines was not seen on any guest (see open question 2).

## Final fix list (LB3-7 input)

Rule for every entry: edit only `dev/lab/scenarios/`; the verification is the LB3-7 re-run of the nine scenarios. Tested = the new pattern was run with python `re.MULTILINE` against the captured text (`test_fixes.py`); not tested = no real text exists. Class `scenario bug` in all 10 entries: no capture shows a card disagreement.

1. livepatch-state-sysfs-directory-modules-and-taint, row 1, deb13 and alma9 (2 rows). Class: scenario bug (wrong expectation, T1 confirmed). Evidence: `C1-deb13/01`, `C1-alma9/01`, `02` (both print `total 0`, rc 0, 0 entries). Fix in `dev/lab/scenarios/packages/livepatch-state-sysfs-directory-modules-and-taint.toml`, row 1 (`command = "ls -la /sys/kernel/livepatch"`): delete both `[[row.check]]` blocks (the `exit_code` with `equals = 2` and the stderr regex) and put one block `[[row.check]]` / `form = "regex"` / `stream = "stdout"` / `pattern = '^total [0-9]+$'`. Replace the comment lines "A stock kernel has no livepatch directory, so the expected real outcome is an ls error (exit 2); the checks record that finding." by "Both guest kernels (6.12.118+deb13-cloud-amd64 and 5.14.0-741.27.1.el9_9.x86_64) have /sys/kernel/livepatch and it is empty (exit 0); the check proves only that the directory was listed." Tested: matches `total 0` on both.
2. package-history-sources-rpm-zypp-dnf-and-dpkg, row 4, alma9 (container). Class: scenario bug, re-target to VM. Evidence: `C6-alma9/01` (header line, rc 0, stderr empty). Fix in `dev/lab/scenarios/packages/package-history-sources-rpm-zypp-dnf-and-dpkg.toml`: add a `[[target]]` block `name = "alma9-vm"`, `family = "rhel"`, `release = "rhel9"`, `image = "alma9-genericcloud"` (no packages); row 4: `targets = ["alma9-vm"]`, `kind = "vm"`, replace the check by `form = "regex"`, `stream = "stdout"`, `pattern = '^ID +\| Command line +\| Date and time'`; rewrite the row comment sentence "A slim image has no history; a populated history is a legitimate alternative outcome the real run will show." to "On the alma9 VM image the history is empty and dnf prints only the table header (exit 0); a populated history keeps the same header." Tested: matches line 1 of the capture; the old `^No transaction history` does not match.
3. package-history-sources-rpm-zypp-dnf-and-dpkg, row 5, deb13 (container). Class: scenario bug, re-target to VM plus a fixture that makes the log exist (T1's "check stays" branch is corrected: the VM image has no dpkg.log, `C6-deb13/01`, `/03`). Fix in the same file: add a `[[target]]` block `name = "deb13-vm"`, `family = "debian"`, `release = "debian13"`, `image = "debian13-genericcloud"`, `packages = ["strace"]` (approved package; phase 1 `apt-get install` writes `/var/log/dpkg.log` with an `install strace:amd64 ...` line); row 5: `targets = ["deb13-vm"]`, `kind = "vm"`, keep `command = 'grep " install " /var/log/dpkg.log'` and the check `pattern = ' install '`; rewrite the comment sentence "If the slim image has no dpkg.log the row fails, and that is the finding." to "The deb13 genericcloud image ships no /var/log/dpkg.log (captured); the deb13-vm target installs one package in phase 1, which creates the log with an install line." Not tested: the log after phase 1 was not read (outside the capture list). If the re-run still fails, take open question 3 of T1 (record the finding: row 5 on a target without packages with `form = "exit_code"`, `equals = 2` and the stderr regex `^grep: /var/log/dpkg\.log: No such file or directory`). Also in this file, change the top comment sentence "Package queries with no kernel dependence: container rows" to say row 1 is a container row and rows 4 and 5 need package history and run on VM targets (`alma9-vm`, `deb13-vm`). Row 1 stays `kind = "container"` on `alma9`.
4. solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver, row 3 (`dnf check`), alma9. Class: scenario bug, T1 branch (a). Evidence: `C2-alma9/01` and `02` (stdout empty, stderr empty, rc 0). Fix in `dev/lab/scenarios/packages/solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver.toml`, row 3: replace the regex check (`pattern = '^No problems found'`) by `form = "exit_code"`, `equals = 0`; in the comment delete "A clean database prints that line." and write "A clean dnf database prints nothing on either stream (dnf 4.14.0 on the alma9 guest), so only the exit code is checked: tag-ineligible on purpose." Tested: the old regex does not match the empty stdout; exit code is 0.
5. asan-report-decode, row 1 and row 2, alma9 (2 rows). Class: scenario bug (missing `libasan`), unchanged from T1; no capture touched it (the C7 alma9 VM only ran `strings`). Evidence: the linker text in section 2.5. Fix (F1 as written): `dev/lab/scenarios/process-core/asan-report-decode.toml`, target `alma9`, `packages = ["gcc"]` becomes `packages = ["gcc", "libasan"]`. Not tested here (a re-run verifies; a linker message in the re-run means re-triage).
6. core-file-not-written-checklist, rows 3 and 4, alma9 (2 rows). Class: scenario bug (F5 condition confirmed). Evidence: `C3-alma9/01`, `02`, `03` (`/tmp` is on `/`). Fix in `dev/lab/scenarios/process-core/core-file-not-written-checklist.toml`: in row 3 (`df -h <CORE_DIR>`) and row 4 (`df -i <CORE_DIR>`) replace `pattern = ' /tmp$'` by `pattern = ' /\S*$'` (literal single-quoted TOML string); change the comment lines "The df line for /tmp ends with its mount point." and "The df -i line for /tmp ends with its mount point." to "The df line ends with the mount point of the file system that holds <CORE_DIR>; the guest images differ in whether /tmp is a mount (deb13: tmpfs on /tmp; alma9: /tmp is on / , xfs)." Tested: matches `/dev/vda4 ... 10% /` and `... 1% /` on alma9 for both rows, matches the deb13 text `tmpfs 988M 4.0K 988M 1% /tmp`, and does not match either header line.
7. coredumpctl-find-and-extract-a-core, row 1 (`coredumpctl list`), deb13 and alma9 (2 rows). Class: scenario bug, branch H1 (T1 confirmed; H2 and H3 not the cause). Evidence: `C4-deb13/04` and `C4-alma9/04` (`Not enough arguments passed by the kernel (1, expected between 6 and 9).`), `02`, `03` (`No coredumps found.`, rc 1). Fix in `dev/lab/scenarios/process-core/coredumpctl-find-and-extract-a-core.toml`, row 1, the second string of `pre` becomes exactly `"sysctl -w 'kernel.core_pattern=|/usr/lib/systemd/systemd-coredump %P %u %g %s %t %c %h %d %F' ; bash -c 'ulimit -c unlimited; gcc -g -O0 -o /tmp/crash /tmp/crash.c; /tmp/crash; true'"` (the first string, the `printf` line, stays; the nine-argument list is the alma9 stock pattern of run `20261209-a4810f95`, and the handler accepts 6 to 9 arguments on both systemd 252 and 257). In the comment delete "so the same line is harmless" and write that on alma9 the stock pipe has nine arguments and a one-argument pipe is refused by systemd-coredump ("Not enough arguments passed by the kernel (1, expected between 6 and 9)", captured on systemd 252 and 257), so the pre sets the full list on both images. Keep the check `^TIME +PID +UID` for now. Not tested on a guest: the nine-argument pre and the real `list` header (no entry was ever listed). If the re-run still shows `No coredumps found.` and no handler error in the journal: append `; sleep 5` to that pre string; if an entry is listed but the header differs: copy the header from the re-run, as T1's H3.
8. glibc-malloc-abort-messages-decode, row 1, deb13 and alma9 (2 rows). Class: scenario bug, final handling option A (exit-code only), not a card disagreement. Evidence: `C7-deb13/03` (first `free(): ` at byte 129750 of 166689), `C7-alma9/03` (byte 123842 of 429679), `04` (0 inside the first 65536 bytes on both). Fix in `dev/lab/scenarios/process-core/glibc-malloc-abort-messages-decode.toml`, both rows (deb13 and alma9): replace the `[[row.check]]` with `pattern = '^free\(\): '` by `[[row.check]]` / `form = "exit_code"` / `equals = 0`, and put in each row's comment: "tag-ineligible on purpose: the allocator messages start past byte 120000 of the strings output (captured: 129750 on deb13, 123842 on alma9), beyond the 64 KiB a step keeps, so no output check can see them." Why A and not C: `^GLIBC_` (43 and 37 hits in the first 64 KiB) would pass but would let a row about allocator messages earn a `lab` tag on a check that says nothing about them. Option B (raise the step cap to at least 256 KiB, tool and `dev/lab.md`) stays a human decision (see T2 open question 4). No row move: the cap is the same on a VM.
9. strace-last-syscalls-before-a-crash, row 1 (`tail -n 30 <TRACE>`), deb13 and alma9 (2 rows). Class: scenario bug (header text). Evidence: `C5-deb13/01`, `C5-alma9/01` (line 1 `% time     seconds  usecs/call     calls    errors syscall` on both). Fix in `dev/lab/scenarios/process-core/strace-last-syscalls-before-a-crash.toml`, row 1: replace `pattern = '^percent'` by `pattern = '^% time +seconds +usecs/call +calls +errors +syscall$'` (literal single-quoted TOML string); keep the comment "The header line of the `-c` summary table." and add "(strace 6.13 on deb13, 6.12 on alma9)". Rows 2 and 3 untouched. Tested: matches line 1 on both captures; the old `^percent` matches neither.
10. strace-output-line-formats, rows 1 and 2, deb13 and alma9 (4 rows). Class: scenario bug (fixture prefix, T1 confirmed). Evidence: `C8-deb13/01`, `C8-alma9/01` (every line starts with pid and time stamp), `02` and `03` (0 lines start with `--- ` or `+++ ` on both). Fix (F2 as written): `dev/lab/scenarios/process-core/strace-output-line-formats.toml`, row 1 and row 2, field `pre` becomes exactly `pre = ["strace -o /tmp/trace.out sh -c 'cat /does-not-exist-xyz; kill -TERM $$' ; true"]` (no `-f`, no `-tt`, no `-y`: no pid and no time stamp before a line; `timeout` is dropped, the shell ends itself with SIGTERM); the checks `--- SIGTERM` and `killed by SIGTERM` and `fixture = "injected"` stay; row 3 keeps its current pre. Edit the top comment: replace "Every row re-creates the same fixture in its pre" and the sentence about SIGTERM "from `timeout`" so that rows 1 and 2 say they use a trace without pid and time prefix because the card commands anchor at the line start, the SIGTERM comes from the traced shell itself, and row 3 keeps the `-f -o -tt -y` trace. Not tested on a guest: the capture list held no read of signal lines and the new fixture is not the scenario's own pre; the old fixture is proven unable to match (C8). If the re-run fails again, capture `head -n 5` and `grep -n -c` on the new `/tmp/trace.out` and re-triage.

Coverage of the 19 rows: fix tested against captured text, entries 1, 2, 4, 6, 9 (2+1+1+2+2 = 8 rows); fix decided from cap evidence, entry 8 (2 rows, the new check is `exit_code` and needs no text); fix not testable on captured text because the real text does not exist, entries 3, 5, 7, 10 (1+2+2+4 = 9 rows). 8 + 2 + 9 = 19.

## T2 open questions

1. Tool behaviour found while capturing (needs a task; I changed nothing). `./tools/lab up ... --keep` leaves the VM running with a dead owner pid (the `up` process exits). Then (a) the "one VM at a time" check (`live_vm`, line 3623) looks at owner pids and so did not stop a second `up` while the first kept VM ran: two idle guests ran for about a minute (`up-d9a6f585` and `up-2f82dfd9`, no workload, nothing timed); (b) `./tools/lab destroy <vm>` refuses a running kept VM (`qemu pid ... is running; stop the VM, or run destroy --stale`); (c) `destroy --stale` skips every dir that holds a `keep` file (`stale_vms` line 6137), so it prints "no stale vm dirs" and does nothing. The documented route to remove a kept VM does not exist. I stopped each kept VM with the tool's own shutdown command `sudo -n systemctl poweroff` over ssh (`REMOTE_POWEROFF`, line 3018, not on the capture list; a guest-side shutdown only) and then ran `destroy <vm>`. Question: should `destroy <vm>` stop a kept VM itself (the tool already has the shutdown code), and should `up --keep` hold the one-at-a-time rule?
2. Not testable inside the capture list, so verified only by the LB3-7 re-run: the F2 fixture (entry 10) produces `--- SIGTERM ... ---` and `+++ killed by SIGTERM +++` lines at line start; the nine-argument `core_pattern` makes `coredumpctl list` print an entry and the header matches `^TIME +PID +UID` on systemd 252 and 257 (entry 7); `libasan` makes alma9 `-fsanitize=address` link (entry 5); an `apt-get install` in phase 1 leaves `/var/log/dpkg.log` with an ` install ` line (entry 3). If any of the four fails, the failed row needs one more attended capture of its own fixture, not a new theory.
3. The container behaviour of `dnf history` and of `/var/log/dpkg.log` in `debian:trixie-slim` was never seen (containers cannot be captured). Entries 2 and 3 do not need it.
4. glibc cap (T1 Open question 2). Evidence answers it: the allocator lines lie at byte 129750 (deb13) and 123842 (alma9); the first 64 KiB hold 0 of them. Choice A is applied in entry 8. If the human wants these rows to earn a tag, option B needs a step cap above about 150 KiB for these two rows (a per-row cap is cleaner than a global raise; a global 256 KiB cap would still stop before the alma9 output ends at 429679 bytes, but the allocator lines are inside it). That is a `tools/lab` and `dev/lab.md` decision.
5. Persist failed-step output (T1 Open question 1). Answer from what the 18 captures showed. A record of the first 512 bytes of stdout and stderr plus the exit code of a failed step would have resolved without any VM: livepatch (the `total 0` text and exit 0), solver row 3 (empty output, exit 0), core-file rows 3 and 4 (the `/` line), strace-last row 1 (the header line) and, partly, strace-output rows 1 and 2 (empty output, exit 1 of grep, but not why). It would not have resolved: coredumpctl (the step printed only `No coredumps found.`; the cause, the handler's refusal, lives in the journal, which no step output holds) and glibc (the first 512 bytes would show ordinary strings; only the `truncated` flag with the byte counts shows that the cap is the cause, so the record must keep `truncated` and the stream byte counts too). Container rows (package-history 4 and 5) would have been the only ones with no other route. So: yes, persist exit code, `truncated`, byte counts and the 512-byte excerpts; it does not replace an attended capture for causes outside the step.
6. Possible card Pitfalls (no existing claim is contradicted, so no `dev/AUDIT.md` entry): coredumpctl card, "a one-argument `core_pattern` pipe is refused by systemd-coredump (`Not enough arguments passed by the kernel (1, expected between 6 and 9)`, systemd 252 and 257); `list` header on those versions was not seen"; strace card, the `-c` table header (`% time seconds usecs/call calls errors syscall`, strace 6.12 and 6.13). Both go through the review gate if anyone wants them.
7. A fresh root shell has a hard core limit of 0 on both images (C4 command 7); the pre's `ulimit -c unlimited` works only because it runs as root. Not an issue for these rows; the core-dump-gates card may want it noted.

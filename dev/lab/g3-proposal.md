# LB3 trial: G3 image and package list (2026-12-07)

Scope. The trial covers topics `process-core` (13 cards) and `packages` (5 cards) on two families: `debian` at release `debian13` (stand_in no) and `rhel` at release `rhel9`, run on AlmaLinux 9 (stand_in yes). The release strings are those of `lib.RELEASES`, which the parser enforces (`debian13`, `rhel9`), not the bare numbers. SLES is out: it waits for the human's registration and is a later epic. `crash>` and `gdb>` session rows are out: v1 has no vmcore or core fixture. A tool that a card runs as a plain process (`gdb -batch`, `strace`, `valgrind`, `gcc`) is in. This file is a proposal: it changes no `sources.txt`, `approvals.txt`, card or code. The human pastes the lines of sections 1 to 3 into `dev/lab/sources.txt`; every row is `approved yes` as the task asks, so no `approvals.txt` line is needed.

How the facts were gathered. The image and container facts come from the publishers' pages and the Docker Hub tag API through read-only fetches. Package names come from the Debian package pages (`packages.debian.org`, trixie) and from the AlmaLinux 9 `repodata` read through a pipe (nothing saved). The rule behind the lists: the install script is fixed per family (`apt-get install -y --no-install-recommends` on Debian, `dnf install -y` on rhel), so Debian does not pull recommended packages and rhel does pull weak dependencies. Transitive dependencies are not rows; the package manager resolves them from the family's own repositories.

## 1. Image rows (VM, qcow2)

```
image | debian13-genericcloud | debian | debian13 | https://cloud.debian.org/images/cloud/trixie/latest/debian-13-genericcloud-amd64.qcow2 | sums:https://cloud.debian.org/images/cloud/trixie/latest/SHA512SUMS:debian-13-genericcloud-amd64.qcow2 | 3072 | no | yes
image | alma9-genericcloud | rhel | rhel9 | https://repo.almalinux.org/almalinux/9/cloud/x86_64/images/AlmaLinux-9-GenericCloud-latest.x86_64.qcow2 | sums:https://repo.almalinux.org/almalinux/9/cloud/x86_64/images/CHECKSUM:AlmaLinux-9-GenericCloud-latest.x86_64.qcow2 | 3072 | yes | yes
```

| Row | Verified on 2026-12-07 | Reachability from this host |
| - | - | - |
| `debian13-genericcloud` | Directory `https://cloud.debian.org/images/cloud/trixie/latest/` lists `debian-13-genericcloud-amd64.qcow2` (328 MB, 2026-11-30). The checksum file `SHA512SUMS` in the same directory has the line `<128 hex>  debian-13-genericcloud-amd64.qcow2` (two spaces, the layout `parse_sums` reads). Debian publishes SHA512 only; the tool accepts sha512. | Index, checksum file and qcow2 answer. The qcow2 URL replies 302 to an https mirror (`gemmei.ftp.acc.umu.se`), which the tool's https-only redirect rule allows, and the mirror answers 200. |
| `alma9-genericcloud` | Directory `https://repo.almalinux.org/almalinux/9/cloud/x86_64/images/` lists `AlmaLinux-9-GenericCloud-latest.x86_64.qcow2` (585 MB, 2026-11-30, same build as `9.9-20261130`). The checksum file is `CHECKSUM` in the same directory; it has the plain line `<64 hex>  AlmaLinux-9-GenericCloud-latest.x86_64.qcow2` (sha256). | Directory, `CHECKSUM` and qcow2 headers answer 200. |

Notes.
- The file name `latest` is a moving name. The tool fetches the checksum file fresh at each `fetch`, so a newer build verifies, and each result records the sha256 it computed. For a pinned build use the dated name `AlmaLinux-9-GenericCloud-9.9-20261130.x86_64.qcow2` (also in `CHECKSUM`) as locator and `sums` file name; Debian's `latest` directory shows no dated name, so no equivalent is proposed.
- The `genericcloud` variants carry no pinned sha256 by the human's decision. `sums:` is unsigned trust on first fetch (LB1b finding 14). Alma also publishes `CHECKSUM.asc`; the tool does not check it.
- Boot mode is unverified. Both images are expected to boot with BIOS; the UEFI fallback exists if not.
- If a repository is unreachable at fetch time, the fallback is a `manual:<file>` locator: for example `manual:debian-13-genericcloud-amd64.qcow2` with the file placed in `dev/cache/lab/downloads/` and `digest` set to a `sha512:<hex>` taken from the checksum file by the human (a manual row takes no `sums:`).

## 2. Container image rows (podman, `--read-only`)

```
image | debian13-container | debian | debian13 | oci://docker.io/library/debian:trixie-slim | none:floating tag; podman records the image digest at pull | 512 | no | yes
image | alma9-container | rhel | rhel9 | oci://docker.io/library/almalinux:9 | none:floating tag; podman records the image digest at pull | 512 | yes | yes
```

| Row | Tag check (Docker Hub API and official-image page, 2026-12-07) | Contents against the cards |
| - | - | - |
| `debian13-container` | `library/debian:trixie-slim` exists, amd64, 29.8 MB compressed, pushed 2026-11-24. Registry `registry-1.docker.io` answers 401 (reachable, token auth). | Debian slim is a Debian 13 userland with `dpkg`, `grep`, `ls`, `tail`, `apt-get`. Not in it, so installed through package rows: `binutils` (for `strings`) and `psmisc` (for `fuser`). Whether `/var/log/dpkg.log` exists in the slim image is unverified (no pull allowed). |
| `alma9-container` | `library/almalinux:9` exists (alias of `9.9-20261116`), amd64, 71.7 MB, pushed 2026-11-16. The official page says the default image has a full DNF stack; the `9-minimal` tag has only `microdnf` and cannot run the fixed `dnf install -y` script, so it is not proposed. | The default image has `rpm`, `dnf`, `grep`, `ls`, `tail`. Not in it, so installed through package rows: `binutils` and `psmisc`. |

Notes.
- An `oci://` row takes `sha256:` or `none:` only (the tool refuses `sums:`). A pin would be the image digest that `podman image inspect` prints; it changes on every monthly rebuild, so `none:` is proposed and the digest lands in `downloads.log` and each result.
- Fallback registry for AlmaLinux: `oci://quay.io/almalinuxorg/almalinux:9` (the project's own page names the Quay repository; this tag was not checked). Docker Hub's anonymous pull limit is not a problem at trial volume.
- No card of the 18 has an `rpm -qf` or `dpkg -S` row. The container-eligible rows by the classifier (card `risk` read-only, no `CONFIRM WITH HUMAN:` line, no word of the lexical backstop) are: `package-history` rhel `rpm -qa --last` and `dnf history`, debian `grep " install " /var/log/dpkg.log`; `package-manager-lock-holder` `ls -l` and `fuser -v`; `glibc-malloc` `strings -a`; `strace-output-line-formats` three `grep -n` rows (the trace is a fixture file). All other rows are VM rows. Scenario choices stay with the scenario author.

## 3. Guest package rows

```
package | gcc | debian | - | distro | none:distro repository package | 512 | no | yes
package | libc6-dev | debian | - | distro | none:distro repository package | 128 | no | yes
package | gdb | debian | - | distro | none:distro repository package | 256 | no | yes
package | strace | debian | - | distro | none:distro repository package | 64 | no | yes
package | valgrind | debian | - | distro | none:distro repository package | 256 | no | yes
package | binutils | debian | - | distro | none:distro repository package | 128 | no | yes
package | psmisc | debian | - | distro | none:distro repository package | 64 | no | yes
package | systemd-coredump | debian | - | distro | none:distro repository package | 64 | no | yes
package | gcc | rhel | - | distro | none:distro repository package | 512 | yes | yes
package | libasan | rhel | - | distro | none:distro repository package | 64 | yes | yes
package | gdb | rhel | - | distro | none:distro repository package | 256 | yes | yes
package | strace | rhel | - | distro | none:distro repository package | 64 | yes | yes
package | valgrind | rhel | - | distro | none:distro repository package | 256 | yes | yes
package | binutils | rhel | - | distro | none:distro repository package | 128 | yes | yes
package | psmisc | rhel | - | distro | none:distro repository package | 64 | yes | yes
```

Counts: 8 Debian rows, 7 rhel rows, 15 in all. The `max_mib` values are my estimates of the largest download plus a margin; they are adjustable. In the current code `max_mib` is enforced only for image downloads; for a package row it is documentation. The `stand_in` field of a package row is not read by the tool (the result takes it from the image row); `yes` on the rhel rows only records that the repositories are AlmaLinux's.

Package to cards to why. A scenario lists only the packages its own target needs; approval of a row does not install it.

| Debian package, AlmaLinux package | Cards | Why |
| - | - | - |
| `gcc`, `gcc` | asan-report-decode, valgrind-memcheck-report-decode, strace-last-syscalls-before-a-crash | the asan card compiles with `gcc -g -O0 -fsanitize=address`; the valgrind and strace cards need a compiled reproducer that leaks or crashes (the VM runs offline, so the compiler must be in the guest) |
| `libc6-dev`, none (pulled by `gcc` through `glibc-devel`) | same three cards | Debian's `gcc-14` only recommends `libc6-dev` and the install script skips recommends, so without this row nothing links against libc (checked on the trixie `gcc-14` page) |
| none (`libgcc-14-dev` pulls `libasan8`), `libasan` | asan-report-decode | `-fsanitize=address` needs the runtime; Debian's `libgcc-14-dev` depends on `libasan8`; the AlmaLinux `gcc` does not require `libasan` (checked in the 9 repodata requires) |
| `gdb`, `gdb` | gdb-open-a-core-and-read-the-crash-frame, gdb-core-threads-and-frames, gdb-core-missing-libraries-and-sysroot, siginfo-si-code-names-and-values, x86-fault-to-signal-and-si-code, coredumpctl-find-and-extract-a-core | `gdb -batch -ex ... <BIN> <CORE>` runs as a plain process; `coredumpctl debug` starts gdb; kept so these rows need no second approval round once a core can be made in `pre` |
| `strace`, `strace` | strace-last-syscalls-before-a-crash, strace-output-line-formats | the capture rows `strace -c` and `strace -ff -o ... -tt -y`; the format card needs a real trace to compare |
| `valgrind`, `valgrind` | valgrind-memcheck-report-decode | the one row runs `valgrind -q --leak-check=full ...`; on Debian it depends on `libc6-dbg` (hard dependency, pulled automatically) |
| `binutils`, `binutils` | glibc-malloc-abort-messages-decode | `strings -a <LIBC>`; Debian `gcc-14` depends on it already, but the container row installs it alone |
| `psmisc`, `psmisc` | package-manager-lock-holder-before-any-delete | `fuser -v <LOCKFILE>` is in `psmisc` on both families (path `/usr/bin/fuser` on Debian, `/usr/sbin/fuser` on rhel) |
| `systemd-coredump`, none (in base `systemd-udev`) | coredumpctl-find-and-extract-a-core | `coredumpctl` is in the Debian `systemd-coredump` package; on AlmaLinux 9 the repodata puts `/usr/bin/coredumpctl` in `systemd-udev`, which a cloud image has |

Base-image tools, listed as no installs. Both families: `bash`, `cat`, `df`, `ls`, `cp`, `tail`, `grep` (coreutils, bash, grep), `lsmod` (`kmod`). Debian: `dpkg` for `dpkg --audit`. rhel: `rpm` and `rpmdb` (package `rpm`), `dnf` for `dnf check` and `dnf history`. The cloud images' package sets were not read; presence of `kmod`, `dnf` and `rpm` is presumed from their roles and is checked at the first boot (`lab` records the guest and every command's exit code).

Cross-family check. No card runs an rpm tool on Debian or `dpkg` and `apt` tools on rhel: in `package-history`, `rpm-database` and `solver-conflict` the rhel and sles rows use rpm and dnf, the debian row uses `dpkg`. The cards state that rpm tools on Debian are not checked. So no `rpm` package row is proposed for Debian.

Install side effect to know. Installing `systemd-coredump` on Debian should switch the guest's `kernel.core_pattern` to a pipe into systemd-coredump (expected from the package, not verified here). A scenario that wants a plain core file must not install it on that target, or must set the pattern in `pre`.

## 4. Coverage notes

What `lab` can earn in this trial. The coverage rule needs every family named by the row cell: a row with family `all` needs rhel, sles and debian. With only rhel and debian run, no `all` row earns `lab` in the trial; its runs and results are still recorded and wait for the SLES epic (`apply` changes nothing, as in the LB1-5 acceptance). Of the 65 non-`n/a` Commands rows in the 18 cards, 44 are `all`, 10 are `sles`, 8 are `rhel` and 3 are `debian`. Only the 8 `rhel` rows and the 3 `debian` rows can earn a tag now.

| Class | Rows | Where |
| - | - | - |
| SLES-only, deferred to the SLES epic | 10 | package-history (2: `rpm -qa --last`, `zypper-log`), rpm-database-check (5: `rpm --eval`, `cp -a`, `rpmdb --verifydb`, `rpm --dbpath ... -qa`, `rpmdb --rebuilddb`), solver-conflict (3: `zypper verify --dry-run`, with `--debug-solver`, `zypper verify`) |
| `gdb>` session rows, deferred (no core fixture) | 8 | gdb-core-threads-and-frames (5: `info threads`, `thread apply all bt`, `thread <N>`, `frame <N>`, `info frame`), gdb-core-missing-libraries-and-sysroot (3: `info sharedlibrary`, `set solib-search-path`, `set sysroot`). No `crash>` row exists in these 18 cards |
| Rows that open gdb on a core, no session prefix | 9 | gdb-open (5: `gdb -q <BIN> <CORE>` and four `-batch` rows), gdb-core-threads (1 `-batch`), gdb-core-missing-libraries (1 `-iex`), siginfo (1), x86-fault (1). They need a core file. I treat them as deferred with the session rows; if the human wants them, a scenario must make a core in `pre`, and `gdb` and `gcc` are already in section 3 |
| Interactive rows needing a decision | 3 | `gdb -q <BIN> <CORE>`, `gdb -iex ... <BIN> <CORE>` and `coredumpctl debug <PID>` start a gdb prompt; with stdin from `/dev/null` they end at once, so a check could only match the opening lines |
| Left in scope | 27 of 44 `all` rows, 8 `rhel`, 3 `debian` | the `all` rows are asan 2, coredumpctl 4, core-dump-gates 4, core-file-not-written 4, glibc-malloc 1, strace-last 3, strace-formats 3, valgrind 1, livepatch 3, lock-holder 2 |

Other notes.
- No `rpm -qf` or `dpkg -S` row exists in the 18 cards (see section 2), so the container rows are the few listed there.
- The livepatch card reads `/sys/kernel/livepatch`. Whether the Debian 13 cloud kernel and the AlmaLinux 9 kernel have that directory is unverified; a missing directory makes `ls -la` exit non-zero, and the check should expect either outcome or the row stays untagged.
- Not verified, and why: contents of the two cloud images and the two container images (no downloads or pulls allowed); that `/var/log/dpkg.log` exists in `debian:trixie-slim`; that the AlmaLinux `gcc` finds `libasan.so` once `libasan` is installed (the repodata `primary` lists no `/usr/lib/gcc` paths; recalled from the RHEL 8 packaging); BIOS boot of both images; that package installs inside the guests reach `deb.debian.org` and the AlmaLinux mirrors from the lab network (a host-side check cannot show it); Debian `webfetch` of `packages.debian.org` is blocked by an anti-bot page, so those pages were read with `curl` to standard output (nothing saved).
- Debian `valgrind` 3.24.0 and AlmaLinux `valgrind` 3.27.1 differ; the card's output samples come from 3.27.1, so Debian output may differ in layout. The same holds for gdb (Debian trixie 16.3, AlmaLinux 9 17.2, card samples 17.2) and gcc (14.2 against 11.5). The checks should match shapes only.
- Decision for the human: whether the 9 core-opening rows stay deferred (this proposal) or get a `pre`-made core in v1.

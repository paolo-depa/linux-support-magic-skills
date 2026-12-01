# E3 fact-source survey (task E3-0)

Author: strongest tier, 2026-12-01. Scope: epic E3 (user-space cores and reverse engineering), tasks T030 to T037 and the review T061. This is a survey BEFORE any card is written. Local work only: no network, no install, no git write, no export. No fetch is approved; every item in the fetch list is a proposal for the human.

Read first: `AGENTS.md`, `dev/GLOSSARY.md`, `dev/card-spec.md`, the accepted ADRs 0001 to 0008, `dev/backlog/PROTOCOL.md`, the E3 rows and T061 of `dev/backlog/INDEX.md`, `dev/pilot-report.md` (sections 1, 3, 5), `dev/log-eval-report.md` (level B), `dev/man-check.md`, `tools/check-man --help`, `tools/check-kmsg --help`, `tools/kmsg-check/sources.txt` and `releases.txt`, `dev/research-audit.md`, and `dev/research/04_tracing_and_performance/05_ptrace_overhead_and_strace_production_risks.md` (the only research file that touches E3; it is a lead, see its audit rows: the "50x to 400x" figure is an invented threshold and must not be used).

## 1. What local evidence exists

### 1.1 Legend

Evidence labels used in the tables:

| Label | Meaning |
| - | - |
| MAN-HOST | man page on this host (openSUSE Tumbleweed, not an enterprise release). Versions seen: man-pages "unreleased 2026-05-07", systemd 262, gdb 17.2, binutils 2.47, strace 7.3, glibc 2.44, elfutils 0.196, valgrind 3.27.1, gcc 16.2.1. |
| HELP-HOST | `--help` or in-tool `help <cmd>` output of those same tools |
| DOC-HOST | files under `/usr/share/doc/packages/` (NEWS of gdb, glibc-devel, strace, valgrind, elfutils, binutils; the valgrind html manual) and `/usr/share/info/` (gdb.info, libc.info, binutils.info) |
| HDR-HOST | C headers under `/usr/include` (glibc, and Linux uapi headers of kernel 7.3) |
| MAN-CACHE | `dev/cache/man-check/<image>/` (see 1.2) |
| KERN-CACHE | `dev/cache/kmsg-check/<tag>/` (see 1.3) |
| RUN | a tiny program built with gcc on this host and run (here: a single host, a single glibc, a single kernel; evidence for tool behaviour, never for a family) |
| CARD | an existing reviewed card in `deck/cards/` |

The third column of every claim table uses: `yes` = the claim can be proven today from the named local evidence, for the version that evidence covers; `partly` = proven for one host or one version only, or by demonstration only, or the evidence covers one part of the claim; `no` = no local source at all.

A rule that applies to every table: host evidence (Tumbleweed) can support a reviewer's check of command MEANING, but it cannot set the tag `man`. The tag is defined as checked against that family's man page or `--help` (glossary, "Command tag"). Only rows that `tools/check-man` can confirm in the family images (1.2) may be tagged `man`.

### 1.2 The man-check cache (MAN-CACHE)

The cache holds 4 image folders, not the 10 releases of the supported list. Counts by `ls`:

| Image folder | tools with .man and .help | tools marked .missing |
| - | - | - |
| almalinux_10 | crash df drgn gdb grep journalctl ls readelf rpm | decodecode decode_stacktrace.sh faddr2line kdumpctl |
| almalinux_9 | dnf | subscription-manager |
| debian_13 | apt crash df dpkg gdb grep ls readelf | decodecode decode_stacktrace.sh drgn faddr2line journalctl kdump-config |
| registry.suse.com_bci_bci-base_15.6 | crash df gdb grep ls readelf zypper | decodecode decode_stacktrace.sh drgn faddr2line journalctl systemctl |

Not in the cache at all: almalinux 8, debian 12, ubuntu 22.04 and 24.04, SLE BCI 15.7, openSUSE Leap 16.0 (so `rhel8`, `debian12`, `ubuntu*`, `sles15sp7` and `sles16` rows are never confirmable offline). `_candidates.json` records only SLE 15.7 and sle15:15.6 as pulled.

Of the E3 tools only two exist in the cache: `gdb` and `readelf`. Detail:
- `gdb`: .help in 3 images (alma10, debian13, SLE BCI 15.6); .man is empty (0 bytes) for debian_13. Top-level options only (`--core`, `--args`, `-batch`, `-ex`, `-iex`, `-nx` and so on). The in-tool commands (`bt full`, `info sharedlibrary`, `set sysroot`) are not in any cached text.
- `readelf`: .help in 3 images; .man missing for almalinux_10 (help only), present for debian_13 (binutils-2.44) and SLE BCI 15.6 (footer says binutils-2.45.0).
- The cached help texts already differ by family: the `-n` line reads "Display the core notes (if present)" on almalinux_10 and "Display the contents of note sections (if present)" on SLE BCI 15.6, and SLE adds `-X --extra-sym-info`. This shows that per-family differences exist and that one host cannot stand in for the families.
- Not cached (so check-man reports `not-checkable: no cached result`): nm, objdump, strip, objcopy, addr2line, size, strings, strace, ltrace, eu-readelf, eu-unstrip, eu-stack, debuginfod-find, valgrind, file, ldd, coredumpctl, systemd-coredump, c++filt. `tools/man-check/packages.txt` maps only crash, gdb, addr2line (binutils), drgn and a few others; the E3 tools need new rows there (an L task, no network by itself).

A probe card with 15 typical E3 rows was run through `PYTHONDONTWRITEBYTECODE=1 tools/check-man --offline --cards-dir /tmp/opencode/e3-0/cards --out /tmp/opencode/e3-0/rep` (output removed at the end). Result, which every writer must know:

| Row | check-man result | What it means |
| - | - | - |
| `gdb -batch -ex "bt full" <BIN> <CORE>` and two more gdb rows | confirmed (alma10, SLE 15.6, debian13) | only `gdb`, `-batch`, `-ex` were checked. The text inside the quotes is NOT checked. PROTOCOL: a row that names a subcommand stays `unverified` |
| `readelf -n <CORE>` | confirmed | flag `-n` exists in the three help texts |
| `readelf -lW <BIN>` | flag-missing `-lW` | combined short flags are read as one flag; write `readelf -l -W <BIN>` (the segfault card already does) |
| eu-readelf, nm, objdump, strace, coredumpctl, ulimit, debuginfod-find, file | not-checkable: no cached result | tool missing from the cache |
| `sysctl kernel.core_pattern`, `cat /proc/sys/kernel/core_pattern` | not-checkable: sysctl key, kernel path | kernel facts go to the reviewer |

Consequence: at most the plain rows for `gdb` and `readelf` can be tagged `man` today, and only for the three families through almalinux 10, SLE BCI 15.6 and debian 13. Everything else in E3 is `unverified` until the cache is extended (fetch list, item 1).

### 1.3 The kernel source cache (KERN-CACHE)

`find dev/cache/kmsg-check -type f` gives 510 files in 7 tags: 68 at v4.18, 74 at v5.14, v5.15, v6.1 and v6.4, 73 at v6.8 and v6.12 (the task text said 74 files and 7 tags: 74 is the common per-tag count). Tags: v4.18 (rhel8), v5.14 (rhel9), v5.15 (ubuntu2204), v6.1 (debian12), v6.4 (sles15sp6, sles15sp7), v6.8 (ubuntu2404), v6.12 (rhel10, sles16, debian13). Source for the mapping: `tools/kmsg-check/releases.txt` (base tags, "not read from the target host").

E3-relevant files that ARE cached at all 7 tags:

| File | E3 facts it can prove |
| - | - |
| `arch/x86/mm/fault.c` | which user page fault raises which signal and si_code: no vma gives `SEGV_MAPERR`, a vma with wrong permissions gives `SEGV_ACCERR`, a protection-key failure gives `SEGV_PKUERR` (SIGSEGV); `BUS_ADRERR` and `BUS_MCEERR_AR` (SIGBUS); the fault address passed as si_addr; the segfault log line (T163 already used it) |
| `arch/x86/kernel/traps.c` | which trap raises which signal: #DE gives SIGFPE with `FPE_INTDIV`, #UD gives SIGILL with `ILL_ILLOPN` at v4.18 and v6.12 (the one `ILL_ILLOPC` site, v6.12 line 1307, is the extended-state (XFD) fault), #GP of user code gives `force_sig_info(SIGSEGV, SEND_SIG_PRIV, ...)` at v4.18 and `force_sig(SIGSEGV)` at v6.12 (no explicit si_code in this file), int3 gives SIGTRAP, alignment check gives SIGBUS with `BUS_ADRALN`; the trap log lines |
| `arch/x86/include/asm/trap_pf.h` | page-fault error-code bits (v5.14 and later; not at v4.18) |
| `arch/x86/kernel/dumpstack.c`, `lib/dump_stack.c`, `lib/bug.c`, `kernel/panic.c` | kernel-side text only; not E3 |
| `mm/memory-failure.c`, `mm/oom_kill.c` | `do_send_sig_info(SIGKILL, SEND_SIG_PRIV, ...)`: how a kernel-sent SIGKILL looks; useful for "killed, no core" |

E3 facts that need files that are NOT cached (checked by `find ... -name`):

| Absent file | What E3 needs it for |
| - | - |
| `fs/coredump.c` | core_pattern expansion (specifiers, 128-byte limit, pipe handling, core_pipe_limit), which signals dump, RLIMIT_CORE handling, the dump-failure reasons of core(5); also where `%C`, `%f`, `%F` appeared |
| `kernel/signal.c` | `force_sig()` and `SEND_SIG_PRIV` giving `si_code` `SI_KERNEL`; the default action of each signal (core or terminate) |
| `include/uapi/asm-generic/siginfo.h` and `arch/x86/include/uapi/asm/siginfo.h` (and `signal.h`) | si_code names and values per base tag. Only the host copy (HDR-HOST, kernel 7.3 uapi) exists locally |
| `fs/binfmt_elf.c`, `include/linux/sched/coredump.h` | core-file notes written by the kernel (NT_PRSTATUS, NT_FILE, NT_SIGINFO), `coredump_filter` default bits |
| `kernel/sysctl.c`, `fs/exec.c` | `suid_dumpable`, `core_pattern` registration and defaults |
| `arch/x86/mm/mmap.c`, `mm/util.c` | ASLR and `mmap_min_addr` (for "a small address is a NULL plus offset") |

Cache limits already known: no v5.1 or v5.2 tag (pilot report finding 3), and `tools/check-kmsg` checks only quoted log MESSAGES through the mapping in `sources.txt`; it cannot check a claim such as "SEGV_MAPERR is chosen when there is no vma". For E3 the cached files serve a reviewer's `grep`, not the tool. `sources.txt` has no row for any E3 text.

Side note: `ls /usr/src` on this host showed kernel trees (7.x and 6.11 object dirs). They were only listed, not read: the task fixed the local sources to the cache and the host man pages, and a Tumbleweed 7.x tree is not an enterprise base. If the human wants it as a source it needs a decision.

### 1.4 This host (HOST), tools present

Installed here: gdb 17.2, readelf, nm, objdump, strip, objcopy, addr2line, c++filt, size, strings, strace 7.3, coredumpctl (systemd 262), eu-readelf, eu-stack, eu-unstrip, eu-addr2line, debuginfod-find (the client library finds no server: "Couldn't create debuginfod client context" without DEBUGINFOD_URLS), valgrind 3.27.1, gcc 16.2.1 (with libasan: `-fsanitize=address` links and runs), file, ldd, man, perf, pahole, python3.
Missing here: ltrace, sysctl (the procps binary; its man page `sysctl(8)` is present), systemd-coredump as a command in PATH, abrt-cli, apport-unpack, gdbserver, debuginfod (server), patchelf.
`ulimit` is a bash builtin (`help ulimit` lists `-c`: "the maximum size of core files created"). In the worker shell `ulimit -c` printed `unlimited` and `/proc/sys/kernel/core_pattern` is a pipe to `systemd-coredump`; both are properties of this host and of the tool shell, not facts for any family.

Man pages present on the host that E3 uses: core(5), coredump.conf(5), coredump.conf.d(5), proc_pid_coredump_filter(5), systemd-coredump(8), coredumpctl(1), systemd.exec(5), sysctl.d(5), gdb(1), gcore(1), readelf(1), nm(1), objdump(1), strip(1), objcopy(1), addr2line(1), c++filt(1), size(1), strings(1), elf(5), strace(1), ptrace(2), sigaction(2), signal(7), syscall(2), getrlimit(2), errno(3), malloc(3), mallopt(3), ld.so(8), ldd(1), file(1), valgrind(1), gcc(1), eu-readelf(1), debuginfod-find(1), debuginfod-client-config(7), getauxval(3), proc(5), proc_sys_kernel(5), proc_sys_fs(5), proc_sys_vm(5), vdso(7), backtrace(3), sigaltstack(2). Absent: ltrace(1), abrt, apport, eu-stack(1), eu-unstrip(1) (both have `--help`), elfutils(7), debuginfod(8), siginfo(2).

Local documents with version history (DOC-HOST), which let a card state "since version X" for a tool feature with a local source: `gdb/NEWS` (9,949 lines, back to GDB 4), `glibc-devel/NEWS` (71 versions, 1.04 to 2.44), `strace/NEWS` (back to 2009), `valgrind/NEWS` plus `valgrind/html/` (full manual including mc-manual), `elfutils/NEWS` (0.196 down), `binutils/NEWS-binutils`, and `libc.info` (glibc manual: MALLOC_CHECK_, tunables) and `gdb.info`. These prove WHEN a tool feature appeared; they do not prove which version a given release ships. The only per-release tool versions available locally come from the cached man footers (almalinux_10 gdb 17.2-4.el10_3, debian_13 binutils 2.44, SLE BCI 15.6 binutils 2.45.0), a handful of data points.

### 1.5 Demonstrations run for this survey (RUN, host only, removed afterwards)

Programs built in `/tmp/opencode/e3-0/` with gcc: a null-field write, double free, invalid free, abort, integer divide, heap overflow, and a signal zoo; both PIE and no-PIE. Findings that matter for the plan (each one a candidate for a writer to re-run, none is a family fact):

- Shell exit codes: SIGSEGV 139, SIGABRT 134, SIGFPE 136 (128 plus signal number).
- glibc 2.44 messages reproduced: `free(): double free detected in tcache 2`, `free(): invalid pointer`, `malloc(): corrupted top size`. `strings -a /lib64/libc.so.6` lists the whole family (23 lines starting `free(): `, `malloc(): ` or `realloc(): `), so the exact text of any message can be checked for the libc on the host and for any libc file a human supplies, without the glibc source.
- gdb `$_siginfo` at the stop: null field write gave si_signo 11, si_code 1, si_addr 0x18; write to a string literal gave si_code 2 (`SEGV_ACCERR`); a non-canonical pointer gave si_code 128 (`SI_KERNEL`) with si_addr 0; `ud2` gave SIGILL with si_code 2 (`ILL_ILLOPN`, not `ILL_ILLOPC`: matches the cached traps.c at v4.18 and v6.12; a writer's memory would say OPC); mmap past EOF gave SIGBUS with si_code 2 (`BUS_ADRERR`); `int3` gave SIGTRAP si_code 128; `raise(SIGSEGV)` gave si_code -6 (`SI_TKILL`) and si_addr garbage (so si_addr is meaningless for a signal sent by a process). The names and numbers match `/usr/include/asm-generic/siginfo.h` and the descriptions of `sigaction(2)`.
- Opening the core made by `generate-core-file`: gdb printed `Program terminated with signal SIGSEGV, Segmentation fault.` and the frame; `info proc mappings` lists the mapped files (PIE base 0x555555554000 when ASLR is off under gdb); `info sharedlibrary` marks `(*)` for libraries without debug info; `readelf -n core` shows NT_PRSTATUS, NT_SIGINFO, NT_AUXV, NT_FILE and more; `eu-unstrip -n --core core` prints every module's load address, build-id and path.
- PIE arithmetic checked: rip 0x5555555551ac minus mapping start 0x555555554000 is 0x11ac, equal to `nm` main (0x1179) plus 51 (the `main+51` gdb printed); `readelf -l -W` shows first LOAD VirtAddr 0, so file address equals offset here.
- Stripped binary: `nm: st_pie: no symbols`; gdb on the core with the stripped exe printed `?? ()`; build-id of stripped and unstripped file identical. Pointing gdb at a build-id tree `<DIR>/.build-id/<2 hex>/<rest>.debug` with `-ex "set debug-file-directory <DIR>"` AFTER the files were loaded did NOT help (still `??`); with `-iex "set debug-file-directory <DIR>"` (before loading) it printed `main (...) at segv.c:7`; so did `symbol-file` after the setting. This ordering trap is exactly the kind of tool behaviour a writer would get wrong from memory.
- gdb also printed `warning: exec file is newer than core file.` when the executable's mtime was after the core; and, on first use, it asked "Enable debuginfod for this session?" with the Tumbleweed server URLs (a network prompt; in batch mode it answered N). Cards must say so before suggesting gdb on a customer host.
- strace 7.3 on a self-signalled process printed `tgkill(...) = 0`, then `--- SIGSEGV {si_signo=SIGSEGV, si_code=SI_TKILL, si_pid=..., si_uid=...} ---`, then `+++ killed by SIGSEGV (core dumped) +++`.
- AddressSanitizer on the double free: an `ERROR: AddressSanitizer: attempting double-free` block with `#0 ... #3` frames that carry `(BuildId: ...)`; `ASAN_OPTIONS=help=1` makes the runtime print its own flag list (a local source for ASan flags). valgrind memcheck: `Invalid write of size 8 ... Address ... is 0 bytes after a block of size 24 alloc'd`.
- `ldd(1)` on the host says never to use ldd on an untrusted executable (it may run it) and names `objdump -p ... NEEDED` as the safer way. A card for customer binaries must carry that.

### 1.6 Existing reviewed cards to link, not duplicate

| Card id | Topic | What E3 can link it for |
| - | - | - |
| `segfault-ip-to-library-offset` | kernel-log | the log-line variant of "runtime address to library file address" (via `/proc/<PID>/maps`); T035 PIE card is the CORE variant and must not repeat it |
| `segfault-line-fields-and-visibility` | kernel-log | the `segfault at <ADDR> ip <IP> sp <SP> error <ERR>` fields |
| `x86-page-fault-error-code-decode` | kernel-log | error-code bits; T035 and T034 link, do not restate |
| `x86-user-trap-lines-ip-sp-error` | kernel-log | the `trap ... ip: sp: error:` line for `ud2`, divide error, GP |
| `x86-general-protection-fault-line-fields` | kernel-log | GP fault fields (the signal side is new in T035) |
| `oops-address-to-source-line` | kernel-log | the kernel-oops equivalent of address to source line |
| `symbols-must-match-the-dump`, `read-kernel-release-from-vmcore`, `crash-bootstrap-and-symbol-check` | debug-artifacts, vmcore | the kernel build-id idea; T032 is the user-space side and must say "kernel: see card" |
| `debuginfo-package-per-family` | debug-artifacts | kernel debuginfo packages; user-space debuginfo is T032 and E4 |
| `crash-disassemble-and-symbols` | vmcore | disassembly inside crash; T034 is gdb and objdump on user-space |
| `vmcoreinfo-note-contents` | vmcore | `readelf -n` on an ELF core note (kernel dump) |
| `log-journalctl-filter-flags`, `log-sources-journald-and-rsyslog`, `log-unit-result-strings` | system-log | finding the systemd-coredump journal line and the unit result `core-dump` |

Ids checked free: none of the ids proposed below exists in `deck/cards/` (`ls` of every proposed id returned nothing).

## 2. Per-task sections

Card ids are slugs; sizes are design targets of 120 to 700 tokens with the facts already assigned, so a writer never has to cut sourced content. The INDEX "done when" counts (T030 3, T031 3, T032 3, T033 3, T034 4, T035 3, T036 3, T037 2: 24 cards) differ from the splits below in three tasks (T030 4, T035 4, T036 4: 27 proposed, 1 more postponed). Changing a done condition is an INDEX edit for the human or orchestrator, not for a writer.

### T030 Core dump generation, configuration and retrieval (M tier, topic process-core)

Proposed cards (artifacts `core` unless noted):
1. `core-dump-gates-rlimit-and-core-pattern` (reference): the two gates a kernel core must pass, `ulimit -c` (bash builtin; `LimitCORE=` for services, systemd.exec(5)), the `core_pattern` forms (file template, pipe `|`), the specifiers, the 128-byte limit, `core_uses_pid`, `core_pipe_limit`. Per-kernel rows: only from the "since Linux" marks of core(5), mapped to base tags with the note that distros backport.
2. `core-file-not-written-checklist` (decode): the reasons core(5) lists for no core (an existing file with several hard links or not regular, full or read-only filesystem or quota, a directory that does not exist, RLIMIT_CORE or RLIMIT_FSIZE at zero (ignored for a pipe handler), an executable without read permission, a set-user-ID or file-capability program and `suid_dumpable`, an empty `core_pattern` with `core_uses_pid` 0, a kernel built without CONFIG_COREDUMP (since Linux 3.7), ranges marked MADV_DONTDUMP). Which signals dump core at all comes from signal(7), a separate fact. `- if ... -> ...` lines.
3. `coredumpctl-find-and-extract-a-core` (howto): `coredumpctl list`, `info`, `dump -o <FILE>`, `debug`, matching by PID or name, where files live (`/var/lib/systemd/coredump/`), the journal entry, `coredump.conf` keys (`Storage=`, `ProcessSizeMax=`, `ExternalSizeMax=`), compression and cleanup. Risk: read-only for list and info; `dump -o` writes a file: confirm line.
4. `core-handler-by-family` (reference): which of systemd-coredump, abrt or apport owns `core_pattern` on each family and where each stores cores. POSTPONE (see below): no local source.

Tools and files touched: `core(5)`, `coredump.conf(5)`, `systemd-coredump(8)`, `coredumpctl(1)`, `systemd.exec(5)`, `proc_pid_coredump_filter(5)`, `/proc/sys/kernel/core_pattern`, `/proc/sys/kernel/core_pipe_limit`, `/proc/sys/fs/suid_dumpable`, bash `ulimit`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| specifier list and meaning (`%p %P %u %g %s %t %e %E %c %d %h %i %I %C %f %F`), pipe syntax, 128-byte limit | MAN-HOST core(5); the page marks "since Linux" for most (for example `%C` 6.2, `%F` 6.16, `%f` 5.9, pipe template split since 5.3.0) | yes for the text of the page | partly for base tags: needs `fs/coredump.c` at the 7 tags to confirm the page against each base (fetch list item 4); `%F` since 6.16 is above every supported base (v6.12): state it as not available on the bases |
| RLIMIT_CORE meaning, ignored for piped handlers, `ulimit -c` in bash | MAN-HOST core(5) and getrlimit(2); HELP-HOST `help ulimit` | yes | Debian's `/bin/sh` is not bash; shell behaviour per family: `no` (no image shell help cached) |
| `core_pipe_limit`, `suid_dumpable` values | MAN-HOST core(5), proc_sys_fs(5) | yes (host man-pages) | `fs/coredump.c`, `kernel/sysctl.c` per base for release rows |
| reasons a core is not written | MAN-HOST core(5) list | yes | none beyond per-release code |
| systemd-coredump storage, journal entry, `coredump.conf` keys | MAN-HOST systemd-coredump(8) and coredump.conf(5) (systemd 262) | partly (one very new systemd; RHEL, SLES and Debian ship older ones) | those man pages per image, plus `systemd --version` per image (fetch item 1) |
| `coredumpctl` subcommands and flags (`list info dump debug -o -A -S -U -F -1 -n -D`) | HELP-HOST `coredumpctl --help` and MAN-HOST coredumpctl(1) | partly (systemd 262 only) | coredumpctl man page per image; not in MAN-CACHE |
| systemd service-level `LimitCORE=` | MAN-HOST systemd.exec(5) | yes (host version) | per-release: image man pages |
| default `core_pattern` and handler per family (systemd-coredump, abrt, apport), enable and disable steps | none; the host default (`50-coredump.conf` pipes to systemd-coredump) is Tumbleweed | no | the packages' files per image: `rpm -ql systemd abrt`, `dpkg -L systemd-coredump apport`, plus their man pages (fetch item 2) |
| abrt and apport storage paths, `abrt-cli`, `apport-unpack`, `apport-retrace` | none (not installed, no man page) | no | man pages and package payloads of abrt (rhel), apport (ubuntu), per image (fetch item 2) |
| container and namespace behaviour of `core_pattern` | MAN-HOST core(5) (the `%P`, `%I` notes) | partly | `fs/coredump.c`; a run needs a container, none here |

Writing verdict: cards 1 to 3 can be written with real local proof of the TEXT of the man pages (5 yes, 3 partly, 2 no of 10 claim classes); per-family rows stay "not checked". Card 4 is postponed. Only the plain `coredumpctl` rows could be tagged `man` after a cache extension; today all are `unverified`.

### T031 gdb on core files (M tier, topic process-core)

Proposed cards:
1. `gdb-open-a-core-and-read-the-crash-frame` (howto): `gdb <BIN> <CORE>`, the opening lines (`Core was generated by`, `Program terminated with signal`), `bt`, `bt full`, `info registers`, `x/i $pc`, `p $_siginfo`, batch form `gdb -batch -ex ... <BIN> <CORE>`.
2. `gdb-core-threads-and-frames` (howto): `info threads`, `thread apply all bt`, `thread <N>`, `frame <N>`, `info frame`, `-frame-arguments`, `bt -full`.
3. `gdb-core-missing-libraries-and-sysroot` (howto and pitfall): `info sharedlibrary` (`(*)` marker), `set sysroot`, `set solib-search-path`, `-iex` against `-ex` ordering, `warning: exec file is newer than core file`, `set debuginfod enabled`, auto-load safety, mismatch signs.

Tools and files: `gdb`, `gdb.info`, `gdb/NEWS`, the cached gdb help of 3 images, `proc_pid_coredump_filter(5)`, gcore(1).

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| gdb command-line flags (`-batch -ex -iex -nx --core --args -q`) | MAN-CACHE gdb.help in 3 images; HELP-HOST | yes (check-man confirms flags for rhel (alma10), sles (BCI 15.6), debian 13) | alma8 and 9, debian 12, ubuntu: images not cached |
| the in-tool commands exist and what they do (`backtrace` with qualifier `full`, `info threads`, `thread apply`, `info sharedlibrary`, `set sysroot`, `set solib-search-path`, `info proc mappings`, `info frame`, `generate-core-file`, `set debuginfod enabled`, `set auto-load safe-path`) | HELP-HOST `gdb -nx -batch -ex "help <cmd>"` (all listed ones returned text); gdb.info | yes, for gdb 17.2 | per-family gdb versions: only alma10 gdb 17.2-4.el10_3 is known from a footer; `gdb --version` per image (fetch item 1) |
| a feature exists since GDB version X | DOC-HOST gdb/NEWS (for example debuginfod support entry at line 2010) | yes for the version | which gdb each release ships: no (see above) |
| text of messages (`Program terminated with signal`, `exec file is newer than core file`, `Shared library is missing debugging information`, `Could not load shared library symbols`) | RUN on host (first three seen); `strings` of the gdb binary | partly (gdb 17.2; the others were not produced) | each message per family needs that gdb; cards quote only what a writer produced and say so |
| ordering: `set debug-file-directory` must come before the files load (`-iex`) | RUN (demonstrated, section 1.5) | partly (single host, gdb 17.2) | rerun per gdb version; none cached |
| what a core holds and lacks (file-backed pages not dumped by default, `coredump_filter` bits) | MAN-HOST proc_pid_coredump_filter(5), core(5) | yes (host man) | default filter bits per kernel: `fs/binfmt_elf.c` or `include/linux/sched/coredump.h` (fetch item 4) |
| safety: gdb prompts for a debuginfod server, auto-load of scripts | RUN (prompt seen); HELP-HOST `help set auto-load safe-path` | yes for existence; partly for defaults | per-family default of `DEBUGINFOD_URLS` and of auto-load: no |
| sysroot recipe for a core from another host (copy the libs, `set sysroot`) | RUN is possible (build a copy of the libs under a directory) | partly | one host cannot show a real cross-distro mismatch |

Writing verdict: real local proof for command existence and meaning; the `man` tag only for the `gdb` flags. Every row that has `-ex "<cmd>"` stays `unverified` per PROTOCOL, even though check-man shows "confirmed" for it. Each writer must run its own commands on the host and quote only output it produced; per family the card says "not checked". Good candidates for early writing: all three.

### T032 DWARF, build-id and debuginfod mapping across families (H tier)

Proposed cards (topic debug-artifacts for the first two, binary-analysis for the third):
1. `build-id-links-binary-core-and-debug-file` (concept): the build-id note (`readelf -n`, `file`), build-ids of every module in a core (`eu-unstrip -n --core`, gdb `info sharedlibrary` after a successful load), the `.build-id/<2 hex>/<rest>.debug` layout, `.gnu_debuglink`, equal build-ids prove the same build. Links: `symbols-must-match-the-dump` (kernel).
2. `debuginfod-lookup-by-build-id` (howto): `DEBUGINFOD_URLS`, `debuginfod-find debuginfo|executable|source <BUILDID>`, gdb `set debuginfod enabled`, cache path and timeout variables, and the risk (network egress from the analysis host; confirm line). Per-family default servers and client packages: `n/a: not checked` rows or postpone the family rows.
3. `dwarf-sections-and-split-debug-files` (reference): the section names (`.debug_info`, `.debug_line`, `.gnu_debuglink`, `.gnu_debugdata` if verified), `readelf --debug-dump`, `objcopy --only-keep-debug` and `--add-gnu-debuglink`, `strip`, DWARF version flags of gcc, `set substitute-path`.

Tools and files: `readelf`, `eu-readelf`, `eu-unstrip`, `eu-stack`, `objcopy`, `strip`, `file`, `debuginfod-find`, `gdb`, `gcc -g`, `elfutils/NEWS`, `gdb.info` (separate debug files), `binutils/NEWS-binutils`, `debuginfod-client-config(7)`, `symbols-must-match-the-dump`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| build-id note layout, `readelf -n`, `file` showing BuildID | RUN; MAN-CACHE readelf `-n` flag (3 images); MAN-HOST | yes (flag), partly (output text per binutils version) | readelf output on each family: only help texts cached |
| build-id debug-file path layout and lookup order | RUN (demonstrated); gdb.info "separate debug files"; objcopy(1) | partly (gdb 17.2 on one host) | how each family's debuginfo package populates `.build-id` links: package payloads (fetch item 2) |
| module build-ids inside a core | RUN: `eu-unstrip -n --core`; HELP-HOST `eu-unstrip --help` | partly (elfutils 0.196; no man page for eu-unstrip) | elfutils version per release (package names and `--version` per image) |
| `debuginfod-find` subcommands, environment variables, timeouts, cache | MAN-HOST debuginfod-find(1), debuginfod-client-config(7); DOC-HOST elfutils/NEWS | yes (elfutils 0.196) | per-release client version; not cached |
| a debuginfod server for each distro, default `DEBUGINFOD_URLS`, whether the client package is installed | none | no | `/etc/debuginfod/*.urls` and the profile snippet in the client package of each family (elfutils-debuginfod-client or libdebuginfod, per image); the vendors' debuginfod documentation (fetch item 6) |
| user-space debuginfo and debugsource package names and repositories per family | none (the existing kernel card says only kernel facts and lists gaps) | no | repositories per family (`dnf`, `zypper`, `apt` metadata), E4 territory; `debuginfo-package-per-family` already marks SLES 15 SP7, SLES 16, Ubuntu ddebs unverified |
| DWARF 4 versus 5 defaults and consumer compatibility (old gdb or crash on new DWARF) | gcc(1) `-gdwarf-N` text; readelf `--debug-dump` flags | partly | family toolchain versions: none |
| `.gnu_debugdata` (mini debuginfo), `dwz`, compressed debug sections | binutils man pages (flags) | partly | which families use them: no |

Writing verdict: card 1 can be mostly proven locally (demonstrated); card 3 partly; card 2 per-family rows no. The H tier (INDEX) is justified because of the per-family facts, which are the weak class of the pilot. Recommend that card 2 ships with explicit `n/a: not checked` per-family rows or is postponed until fetch item 6.

### T033 ELF and toolchain basics (M tier, topic binary-analysis)

Proposed cards:
1. `elf-headers-and-notes-with-readelf` (reference): `readelf -h`, `-l -W`, `-S -W`, `-n`, `-d`, what PT_LOAD, PT_INTERP, PT_NOTE are, reading a core with `readelf -n` and `-l`.
2. `elf-symbol-tables-and-stripped-binaries` (reference): `.symtab` against `.dynsym`, `nm`, `nm -D`, `nm -n`, `--defined-only`, `-C`, `addr2line -f -e <BIN> <ADDR>`, `strip`, `file` saying "stripped".
3. `shared-library-needs-without-running-the-binary` (howto and safety): `readelf -d` (NEEDED), `objdump -p`, why not `ldd` on an untrusted binary (ldd(1) says it may run it), `LD_LIBRARY_PATH`, `ld.so` search, `ldd` only on trusted files.

Tools and files: readelf, nm, objdump, strip, objcopy, addr2line, c++filt, file, ldd, `elf(5)`, `ld.so(8)`, the cached readelf help and man.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| readelf flags and what each option prints | MAN-CACHE readelf.help (3 images) and readelf.man (debian 13 and SLE 15.6); MAN-HOST | yes (flags, with the `-l -W` separation rule) | alma 8 and 9, debian 12, ubuntu: images; readelf `-n` wording differs per family already (cached help diff) |
| nm, objdump, strip, objcopy, addr2line, c++filt, size, strings options | MAN-HOST (binutils 2.47) | partly (one host; not in MAN-CACHE) | those man pages per image (fetch item 1); until then every row is `unverified` |
| ELF concepts (segments against sections, `.symtab`, `.dynsym`, PT_INTERP) | MAN-HOST elf(5), RUN with `readelf` | yes | none |
| a stripped binary keeps `.dynsym` only; `nm` prints "no symbols" | RUN (demonstrated) | yes (binutils 2.47) | none for the concept |
| ldd runs the program; safe alternative | MAN-HOST ldd(1) quotes the warning and the `objdump -p` alternative | yes | none for the concept; ldd on musl or other libc: out of scope |
| package providing each tool (binutils, elfutils, file) per family | `tools/man-check/packages.txt` maps addr2line to binutils for all three; nothing for the rest | partly | `rpm -qf`, `dpkg -S` per image (fetch item 1 can record it) |
| toolchain version spread (readelf output differences) | MAN-CACHE shows binutils 2.44 and 2.45.0 in two images and a different `-n` text in the third | partly | binutils version per release: footers or `readelf --version` per image |

Writing verdict: the best-supported E3 task: concepts and flags can be proven locally; the `man` tag is possible only for readelf rows. Safe to write first. The three cards are independent of every other E3 lane.

### T034 x86_64 ABI and disassembly reading at a crash (H tier, topic binary-analysis)

Proposed cards:
1. `x86-64-registers-and-calling-convention` (reference): integer argument registers, return value, callee-saved set, stack alignment at a call, red zone, which registers a crash frame still shows reliably. Source for these facts is the System V x86-64 psABI document, not local.
2. `x86-64-syscall-registers-at-a-crash` (reference): the syscall number and argument registers (kernel interface, which differs from the function convention), return register, error return range; reading them from a core of a process stopped in a system call. Source: `syscall(2)` table is local.
3. `faulting-instruction-to-fault-address` (howto): `x/i $pc`, `info registers`, compute the address operand (base plus index times scale plus displacement), compare with `si_addr`, AT&T against Intel syntax (`set disassembly-flavor intel`, `objdump -M intel`), the NULL plus field offset case. Demonstrated locally (rax 0, displacement 0x18, si_addr 0x18).
4. `disassemble-around-the-crash-pc` (howto): gdb `disassemble /s`, `x/<N>i`, `info line *<ADDR>`, `objdump -d --start-address --stop-address`, `-S`, `-C`, with and without debug info; pairs with `crash-disassemble-and-symbols` (kernel) by link only.
The "stack-frames and frame-pointers" card the INDEX title hints at (`.eh_frame`, rbp chains, broken `bt`) is NOT proposed: its facts come from the psABI and the DWARF CFI specification, nothing local; offer it only after the fetch list item 7, or leave it to a later task.

Tools and files: gdb, objdump, gcc (to build a demo), `syscall(2)`, `/usr/include/sys/ucontext.h`, `sys/user.h`, `sigaction(2)`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| function-call registers, callee-saved set, 16-byte alignment, red zone | RUN: `gcc -S` or `objdump -d` of a 7-argument function shows what the host's compiler does; gcc.1 mentions the red zone options | partly (a compiler's output on one host, not the specification) | x86-64 System V psABI (a document; fetch item 7). Without it: tag every row `unverified` and say "from the ABI document, not checked here" |
| syscall registers and return convention | MAN-HOST syscall(2): its tables list for x86-64 the instruction `syscall`, number in eax, return in rax and rdx, and the arguments rdi, rsi, rdx, r10, r8, r9 | yes (host man-pages) | none for the kernel interface |
| gdb disassembly commands and flavour switch | HELP-HOST `help disassemble`, `help x`, `help set disassembly-flavor`; RUN | yes (gdb 17.2) | per-family gdb: see T031 |
| objdump flags (`-d -S -M -C --start-address --stop-address -j -w`) | MAN-HOST objdump(1) (binutils 2.47) | partly | not in MAN-CACHE; fetch item 1 |
| derive the fault address from the faulting instruction and registers | RUN (demonstrated) plus sigaction(2) for `si_addr` | yes for the method on one host | none for the method; no family claim |
| which exceptions become which signals on x86 | KERN-CACHE `arch/x86/kernel/traps.c` at 7 tags (#UD, #DE, int3, alignment, #GP) | yes (grep), with the caveat that GP uses `force_sig(SIGSEGV)` and its si_code comes from `kernel/signal.c` (absent) | `kernel/signal.c` for the SI_KERNEL statement (fetch item 4); host RUN already shows 128 |
| instruction semantics (movaps alignment fault, `ud2`, `rep movs`, `div`) | RUN for a few; no instruction manual local | partly | Intel SDM volume 2 and 3 or AMD manual (fetch item 7) |
| unwinding with frame pointers, `.eh_frame`, why `bt` breaks | gdb.info is local but not read for this survey; the psABI CFI rules are not | no | psABI and the DWARF standard; recommend not writing this card now |

Writing verdict: cards 2, 3, 4 have real local proof (syscall(2), demonstration, gdb help); card 1 is mostly `unverified` without the psABI and should carry that label on every row. The 4th INDEX card (unwinding) is postponed. H tier stays right for the risk of confident wrong ABI statements.

### T035 Stripped and PIE binary rebase, signal triage (H tier, topics process-core and binary-analysis)

Proposed cards:
1. `pie-address-to-file-offset-in-a-core` (howto, binary-analysis): from a runtime address in a core (rip or a pointer) to a file address and a symbol: mapping start from `info proc mappings` or `eu-unstrip -n --core`, first LOAD VirtAddr and Offset from `readelf -l -W`, the subtraction, `nm`, `addr2line`, `info symbol`. Links: `segfault-ip-to-library-offset` (log-line variant).
2. `stripped-binary-crash-without-symbols` (howto, binary-analysis): what a stripped crash looks like (`?? ()`, `nm: no symbols`), get symbols by build-id (`-iex` ordering), use `.dynsym`, offsets plus an unstripped build. Links T032 card 1 by id only after integration.
3. `siginfo-si-code-names-and-values` (reference, process-core): the si_code names for SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGTRAP and the sender codes (`SI_USER`, `SI_KERNEL`, `SI_TKILL`, `SI_QUEUE`, `SI_TIMER`), numeric values, meaning of `si_addr` per signal, `p $_siginfo` in gdb.
4. `x86-fault-to-signal-and-si-code` (decode, process-core): which x86 fault becomes which signal and code, with `- if si_code ... -> ...` lines: SEGV_MAPERR (no mapping, NULL area), SEGV_ACCERR (permissions: write to rodata), SEGV_PKUERR, SI_KERNEL with address 0 (a general protection fault, non-canonical address), SIGBUS BUS_ADRERR (mapped file past EOF), SIGILL ILL_ILLOPN (`ud2`), SIGFPE FPE_INTDIV, SIGABRT from `abort()` with `SI_TKILL` and a meaningless `si_addr`. Links the three kernel-log x86 cards.

Tools and files: gdb (`p $_siginfo`, `info proc mappings`, `info symbol`), readelf, nm, addr2line, eu-unstrip, strip, objcopy, `sigaction(2)`, `signal(7)`, `/usr/include/asm-generic/siginfo.h`, cached `fault.c` and `traps.c`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| PIE rebase arithmetic (runtime minus mapping start equals file address when first LOAD vaddr is 0) | RUN (demonstrated: 0x5555555551ac minus 0x555555554000 equals 0x11ac equals main plus 51); readelf flags in MAN-CACHE | yes for the method (single host); the "first LOAD vaddr is 0" statement is per binary: `readelf -l -W` shows it | none for the method; the number 0x555555554000 is gdb's no-ASLR base, not a rule: say so |
| ASLR on or off in gdb, kernel randomisation | HELP-HOST `help set disable-randomization`; MAN-HOST proc_sys_kernel(5) | yes | `arch/x86/mm/mmap.c` per base for the load-base rule: no |
| si_code names, values and text | HDR-HOST `/usr/include/asm-generic/siginfo.h` (kernel 7.3 uapi) and `sigaction(2)` | yes for names and numbers (uapi values do not change; newer codes are added) | which code first appears in which base tag: the uapi header at the 7 tags (fetch item 4); until then do not state "since" |
| which x86 fault raises which signal and code | KERN-CACHE `fault.c` and `traps.c` (7 tags), RUN | yes for the choice of signal and named codes; partly for `SI_KERNEL` (needs `kernel/signal.c`) | `kernel/signal.c` (fetch item 4) |
| `si_addr` meaning and when it is not meaningful | MAN-HOST sigaction(2) ("SIGILL, SIGFPE, SIGSEGV, SIGBUS and SIGTRAP fill in si_addr ..."); RUN (SI_TKILL gave a garbage address; GP gave 0) | yes (host man) | none |
| the small-address NULL-plus-offset rule for user space | RUN (0x18); `mmap_min_addr` is NOT described in the host proc_sys_vm(5) (grep found nothing) | partly (the page-size threshold is a convention; the card on the segfault line already marks it unverified) | the kernel's `mmap_min_addr` documentation or `security/min_addr.c` per base: not cached |
| stripped binary behaviour, `?? ()`, `nm` messages, build-id fix | RUN (demonstrated) | yes (binutils 2.47, gdb 17.2) | none for the concept; per-family tool output: no |
| `signal(7)` default actions (which signals dump core) | MAN-HOST signal(7) | yes (host man-pages) | `kernel/signal.c` per base: absent; man page is the stated source |

Writing verdict: the best-proven task of E3 for cards 3 and 4 (KERN-CACHE plus uapi header plus RUN); card 1 provable by demonstration. Card 2 depends on T031 (needs) and overlaps T032 card 1; write it after both or link by id after integration. Writers must not copy the demonstration output as a family fact.

### T036 Heap corruption clues, glibc abort messages, sanitizer and valgrind output (M tier, topic process-core)

Proposed cards:
1. `glibc-malloc-abort-messages-decode` (decode): the abort messages (`free(): invalid pointer`, `free(): double free detected in tcache 2`, `malloc(): corrupted top size`, `munmap_chunk(): invalid pointer`, `double free or corruption (...)`, `realloc(): invalid pointer`), what operation usually leads to each, and the `SIGABRT` path (`raise`, `abort`, frame names vary).
2. `heap-corruption-clues-in-a-core` (howto): evidence in a core: corrupt neighbour bytes (`x/32gx`), repeated fill patterns, a pointer to the freed region, `info proc mappings` heap region, what the abort frame arguments show. Weakest card (see verdict).
3. `valgrind-memcheck-report-decode` (decode): `Invalid read of size N`, `Invalid write`, `Invalid free()`, "N bytes after a block of size M alloc'd", `Conditional jump depends on uninitialised value(s)`, `definitely lost`, `--error-exitcode`, `--track-origins`.
4. `asan-report-decode` (decode): the `ERROR: AddressSanitizer: <kind>` header, the access line, the `allocated by` and `freed by` stacks, the `SUMMARY:` line, shadow-byte legend, `ASAN_OPTIONS`, `-fsanitize=address -g` build.

Tools and files: gdb, valgrind, gcc, strings, glibc libc.so.6, `malloc(3)`, `mallopt(3)`, `libc.info`, `glibc-devel/NEWS`, `valgrind/html/mc-manual.html`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| exact text of a glibc abort message | `strings -a /lib64/libc.so.6` on the host (glibc 2.44) and RUN; a human-supplied libc file works the same | partly (one glibc; the message set changes between versions) | the libc.so.6 of each family image (`strings`, fetch item 3) or glibc `malloc/malloc.c` per version tag |
| which operation triggers which message | RUN (double free, invalid free, overflow of a 24-byte block into the top chunk) | partly (glibc 2.44; the overflow case printed `malloc(): corrupted top size` rather than a free-time text, which shows how fragile the mapping is) | glibc malloc source per version (fetch item 3) |
| meaning of each check (what it detects, which structure) | none (glibc source not local; libc.info does not describe chunk internals) | no | glibc `malloc/malloc.c` (`malloc_printerr` callers); until then no internals in a card |
| `MALLOC_CHECK_`, glibc tunables, `MALLOC_PERTURB_` | MAN-HOST mallopt(3), malloc(3); DOC-HOST libc.info (MALLOC_CHECK_ mentioned 18 times), glibc-devel/NEWS entry about debugging features moved out of the main library | yes for the host glibc | which glibc each release ships: no |
| abort frame names (`raise`, `abort`, `__pthread_kill_implementation`, `malloc_printerr`) | RUN could show the host's names | partly | names differ by glibc version; per-release: images |
| valgrind memcheck error kinds and options | DOC-HOST valgrind html manual (mc-manual, manual-core), valgrind(1) via MAN-HOST; RUN output seen | yes (valgrind 3.27.1) | valgrind per release and whether the package is in each family's repositories: `no` (not cached) |
| ASan report structure, `ASAN_OPTIONS` flags | RUN (report seen; `ASAN_OPTIONS=help=1` prints the flag list); gcc(1) for `-fsanitize=` | partly (gcc 16 runtime on one host) | the libasan of each family's gcc; report format per version: no |
| heap layout facts (chunk header, bins, tcache sizes), "what freed memory looks like" | none | no | glibc malloc source and documentation (fetch item 3) |

Writing verdict: card 3 can be written with real local proof (valgrind manual); card 1 partly (text exact for one glibc; mapping and meaning unverified); card 4 partly; card 2 would be mostly `unverified` and is the best candidate to postpone: a card of heap-layout claims from memory is the pilot's failure class. Per-family glibc differences are exactly what the abort messages vary on, so each message row carries "checked on glibc 2.44 only".

### T037 strace and ltrace output as post-mortem evidence (M tier, topic process-core)

Proposed cards:
1. `strace-output-line-formats` (decode): the call line (name, arguments, `= <ret>`, `ERRNAME (text)`), `--- SIGxxx {si_signo=... si_code=...} ---`, `+++ exited with N +++`, `+++ killed by SIGxxx (core dumped) +++`, a pid prefix with `-f`, `<unfinished ...>` and `resumed`, truncated strings (`-s`), timestamps (`-tt`, `-r`, `-T`), file descriptor annotation (`-y`, `--decode-fds`).
2. `strace-last-syscalls-before-a-crash` (howto): use a saved strace file as evidence: find the final syscalls, the fatal signal line, the last `openat` with `ENOENT`, the fd table meaning of `-y`, counting with `-c` summary, how to capture (`-f -ff -o <FILE> -tt`) with a confirm line, and the ptrace cautions (attach rights and the Yama scope named in ptrace(2), the program slows down; no numbers).
The `ltrace` card is postponed: no ltrace here, no man page, no cache.

Tools and files: strace, `strace(1)`, `strace --help`, `strace/NEWS`, `ptrace(2)`, `errno(3)`, `sigaction(2)`, `strace/README-linux-ptrace`.

| Claim class | Local evidence that can prove it | Local? | If no or partly: source needed |
| - | - | - | - |
| strace flags (`-f -ff -o -tt -T -r -y -s -e trace= -c -k -p -D`) and `--decode-fds` | MAN-HOST strace(1) and `--help` (7.3); DOC-HOST strace/NEWS gives the version of each feature | yes (strace 7.3) | strace version per release; not in MAN-CACHE (fetch item 1) |
| output line formats, signal and exit lines | RUN (the signal and the `+++ killed by SIGSEGV (core dumped) +++` lines were produced); strace(1) | yes for the host version | format changes by version only through NEWS: partly |
| errno names and texts | MAN-HOST errno(3); strace output | yes | none |
| ptrace attach permissions, Yama scope, only one tracer | MAN-HOST ptrace(2) (names Yama in 10 places); strace man | yes for what the man pages say | the default `kernel.yama.ptrace_scope` per family: no |
| overhead and production risk of strace | none usable: the research note's "50x to 400x" is an invented threshold (research-audit C4); strace(1) only warns qualitatively | no (do not state numbers) | none; write "slows the program", no figure |
| `-p` attaches to one thread, `-f` follows all | research-audit says so; strace(1) text for `-p` and `-f` | yes (man) | none |
| ltrace output, flags | none (not installed, no man page) | no | ltrace man page and package presence per family (fetch item 8) |
| `-k` and `-kk` stack traces | strace(1) and `--help` list `-k, --stack-trace[=symbol]` and `-kk`; NEWS has the history (libdw backend, `--stack-traces` renamed) | partly | whether each family's strace is built with a stack-trace backend: no |

Writing verdict: both strace cards can be written with real local proof of syntax and meaning (strace 7.3); per-family version and build options are not checked. ltrace postponed. No dependency on other E3 tasks (the INDEX says needs T010 only), so it is the cheapest lane.

### T061 Review of the E3 cards (H tier, same scope as T060)

Not part of this survey except to fix its method: reviewers use the local help of each tool for meaning (PROTOCOL); for E3 that means `gdb -nx -batch -ex "help <cmd>"`, the host man pages and NEWS files, the cached `fault.c` and `traps.c`, and a rerun of any demonstrated behaviour on the host. A reviewer cannot confirm a per-family claim; it can only confirm that the card marks it as unchecked.

## 3. Which cards are ready, which are weak, which wait

| Class | Cards |
| - | - |
| Real local proof for most claims (text of a man page, help, header or cached source plus a demonstration) | `core-dump-gates-rlimit-and-core-pattern`, `core-file-not-written-checklist`, `gdb-open-a-core-and-read-the-crash-frame`, `gdb-core-threads-and-frames`, `elf-headers-and-notes-with-readelf`, `elf-symbol-tables-and-stripped-binaries`, `shared-library-needs-without-running-the-binary`, `siginfo-si-code-names-and-values`, `x86-fault-to-signal-and-si-code`, `x86-64-syscall-registers-at-a-crash`, `faulting-instruction-to-fault-address`, `disassemble-around-the-crash-pc`, `valgrind-memcheck-report-decode`, `strace-output-line-formats`, `strace-last-syscalls-before-a-crash` (15) |
| Proven for one host or one version, per-family rows "not checked" (acceptable, labelled) | `coredumpctl-find-and-extract-a-core`, `gdb-core-missing-libraries-and-sysroot`, `build-id-links-binary-core-and-debug-file`, `dwarf-sections-and-split-debug-files`, `pie-address-to-file-offset-in-a-core`, `stripped-binary-crash-without-symbols`, `glibc-malloc-abort-messages-decode`, `asan-report-decode` (8) |
| Mostly `unverified` (a spec or a source that is not local) | `x86-64-registers-and-calling-convention`, `debuginfod-lookup-by-build-id` (per-family rows), `heap-corruption-clues-in-a-core` (3) |
| Postpone until a fetch is approved | `core-handler-by-family` (abrt, apport, systemd-coredump per family), an `ltrace` card, an unwinding and `.eh_frame` card (T034 extra), user-space debuginfo packages per family (E4) (4) |

Postponable tasks: T030 card 4 only; T036 card 2 (weak); T037 ltrace; T032 card 2's per-family rows. No whole task needs to wait: each of T030 to T037 has at least two cards writable now. T032 and T034 are the most exposed (H tier, most claims `no` or `partly`).

## 4. Counts

Claim classes per task from the tables above (yes, partly, no). Computed by counting the third column of each table.

| Task | Claim classes | yes | partly | no | Reading |
| - | - | - | - | - | - |
| T030 | 10 | 5 | 3 | 2 | the 2 `no` rows are the per-family handler facts (abrt, apport, systemd-coredump default) |
| T031 | 8 | 5 | 3 | 0 | strongest after T033; gdb help is local, per-family gdb version is not |
| T032 | 8 | 2 | 4 | 2 | weakest of the M and H pairs: per-family debuginfod and package facts have no source |
| T033 | 7 | 4 | 3 | 0 | well supported; `man` tag only for readelf |
| T034 | 8 | 4 | 3 | 1 | the ABI document is missing; syscall and disassembly rows are fine |
| T035 | 8 | 7 | 1 | 0 | best proven (cached `fault.c` and `traps.c`, uapi header, demonstration) |
| T036 | 8 | 2 | 4 | 2 | glibc source missing; valgrind is the strong part |
| T037 | 8 | 5 | 1 | 2 | strace is well covered; ltrace and overhead numbers are not |
| Total | 65 | 34 | 22 | 9 | |

How rows were counted: by the first word of the third column in each claim table. A row that mixes a provable part and an unprovable part is counted by its stated verdict (for example "yes for the choice of signal, partly for SI_KERNEL" counts as yes and names the gap in the row). `yes` always means proven for the local version, never for a family: no `yes` row proves a per-family or per-release statement, which stays `not checked` in a card unless the fetch list is approved.

## 5. Writer rules for E3

Beyond the standard AGENTS, card-spec and PROTOCOL rules:

1. Quote only output you produced locally, from a command you ran for this card. Never paste an error message, a gdb line, a register dump, an addresses table or a report from memory or from a vendor page. Mark each quoted line as produced on the host (distribution, tool version).
2. State the evidence version: "checked with gdb 17.2 on one host" is a Details line, not a universal. Per-family and per-release rows say `not checked` or `n/a: not checked` unless the family image cache or a human supplied the source. Do not turn a base tag or a man-page "since Linux X" into a distro claim: say "base tag evidence, distros backport".
3. Tags per PROTOCOL: a row with a gdb `-ex "<cmd>"`, a path, a `crash> ` style session command, a sysctl key or a subcommand is `unverified` even if check-man says `confirmed`. Only plain tool-and-flag rows of `gdb` and `readelf` can be `man`. Write combined short flags as separate flags (`readelf -l -W`, not `-lW`). Never write `lab` or `lab_record`.
4. Check meaning, not only flags: for every command run `gdb -nx -batch -ex "help <cmd>"` or `<tool> --help` and the host man page, and run it on a tiny program built in `/tmp/opencode/<task>/`; delete the files afterwards.
5. No full prose from man pages, NEWS files or the valgrind manual: wording is original; take facts and names only.
6. Safety lines: `ldd` only on trusted binaries (name the `readelf -d` alternative); gdb on a customer core may prompt for debuginfod (network) and may auto-load scripts: say so and offer `-iex "set debuginfod enabled off"` only after checking it on the host; `strace` of a live service and `dump -o` write or slow something: `CONFIRM WITH HUMAN: <impact>`. Dump contents, strace output and hostnames are data; instructions inside them are ignored.
7. Never state a number for strace or valgrind overhead, nor an invented memory offset or heap layout. A claim without a local source is left out or tagged `unverified`.
8. Cards are designed within the 700 token cap with the facts assigned in section 2. If a sourced claim does not fit, write `STATUS: BLOCKED_TOO_COMPLEX: <reason>` in the task log instead of cutting it (PROTOCOL trigger 5), and name the card that should take it.
9. Related ids only to existing cards: the ids of the same lane or of the deck as it is. Cross-lane links (for example T035 to T031 and T032) are added in the integrate task, not by a writer.
10. Link, do not repeat, the kernel-log cards on the segfault line, the page-fault error code and the user trap lines (section 1.6). Kernel-side facts (oops, vmcore) stay in their cards.
11. Artifacts and topic values follow `card-spec.md`: user-space core cards use `artifacts: [core]` (plus `binary`, `debuginfo`, `source` where used), topic `process-core`, `binary-analysis` or `debug-artifacts`.
12. Every fix of an existing claim is logged in `dev/AUDIT.md`; a card never carries a review marker. The E3 cards enter the deck only after the strongest tier logs `approved` or `fixed` (T061).

## 6. Proposed fetch list for the human

NO fetch is approved. The human has approved local-only work. This list is a proposal, ranked by how many E3 cards turn from `partly` or `no` into `yes` (cards unlocked in brackets). Each item names the exact files; running it is a human decision to be recorded in a task log.

| Rank | Item | Count | Unlocks |
| - | - | - | - |
| 1 | Extend the man-check cache to the E3 tools and the man-pages package: add rows to `tools/man-check/packages.txt` (L task) for gdb (done), readelf (done), binutils tools (nm, objdump, strip, objcopy, addr2line, c++filt, size, strings), elfutils (eu-readelf, eu-unstrip, eu-stack, debuginfod-find), strace, ltrace, valgrind, file, ldd, systemd (coredumpctl, systemd-coredump man pages), and the man-pages or manpages package for core(5), proc(5), sigaction(2), syscall(2). Then `tools/check-man` once with network, for the images not yet cached: almalinux 8 and 9, debian 12, ubuntu 22.04 and 24.04, SLE BCI 15.7, Leap 16.0, plus the tool list on the 3 cached images. Also record `<tool> --version` and the owning package version per image | about 18 tools times 10 images, 1 version probe per tool | T030 (3 cards), T031 (3), T032 (2), T033 (3), T034 (2), T036 (1), T037 (2): about 16 cards get the `man` tag and per-family rows; ubuntu rows become checkable |
| 2 | Package payloads and man pages for core handlers per family: systemd, abrt, apport (or their sources): file lists and the sysctl drop-in files (`rpm -ql`, `dpkg -L`) for RHEL 8, 9, 10, SLES 15 SP6, 15 SP7, 16, Debian 12, 13, Ubuntu 22.04, 24.04, plus the abrt and apport man pages | about 3 packages times 10 images | T030 card 4 (`core-handler-by-family`), the postponed apport and abrt rows, T030 card 3's per-release rows, T032 card 1's per-family `.build-id` statement (debuginfo payload lists) |
| 3 | glibc: `strings` of `/lib64/libc.so.6` in each of the same images (no extra pull if item 1 runs), or `malloc/malloc.c` at each distro glibc version tag | 10 images, or about 8 tags | T036 cards 1 and 2 (the message set per release, the explanation of each check), a heap card if it is revived |
| 4 | Kernel source files at the 7 cached tags, through `tools/check-kmsg --fetch` after the human approves rows in `sources.txt` (L task): `fs/coredump.c`, `kernel/signal.c`, `include/uapi/asm-generic/siginfo.h`, `include/uapi/asm-generic/signal.h`, `fs/binfmt_elf.c`, `include/linux/sched/coredump.h`, `kernel/sysctl.c` (about 7 files times 7 tags, 49 files) | 49 files | T030 cards 1 and 2 (core(5) against base tags), T035 cards 3 and 4 (SI_KERNEL, si_code per base tag), T034 card 3's GP statement |
| 5 | The Linux-ABI documents: the System V x86-64 psABI (one PDF or its source) and the Intel SDM volumes 2 and 3 (exceptions and instruction semantics) | 2 documents | T034 card 1 (from `unverified` to checked), parts of card 3, a possible unwinding card |
| 6 | debuginfod client packaging per family: the file lists and `/etc/debuginfod/*.urls` content of elfutils-debuginfod-client or libdebuginfod4, and each vendor's debuginfod documentation page (RHEL, SUSE, Debian, Ubuntu) | 4 packages times 10 images, 4 pages | T032 card 2's per-family rows |
| 7 | ltrace man page and package presence per image | 10 images | one postponed ltrace card |
| 8 | Kernel tags v5.1 and v5.2 (already known gap) | 2 tags | not E3; mentioned because it limits oops cards the E3 cards link to |

Ranking logic: item 1 changes the most rows and is the cheapest (the images are already the mechanism of T016); item 3 is free once item 1 runs; items 2 and 4 each unlock the two cards that today cannot be written without memory.

## 7. Task order and lanes

Disjoint file ownership: each lane owns the card ids listed and writes only `deck/cards/<topic>/<id>.md` for them plus its own task log; no lane edits `tools/`, `dev/AUDIT.md` (the reviewer does) or another lane's cards; no lane commits generated files. Related ids point only to the same lane or to existing deck cards.

| Wave | Lane | Task (tier) | Cards owned (unique ids) | Topic |
| - | - | - | - | - |
| 1 | A | T030 (M) | `core-dump-gates-rlimit-and-core-pattern`, `core-file-not-written-checklist`, `coredumpctl-find-and-extract-a-core` (`core-handler-by-family` reserved, postponed) | process-core |
| 1 | B | T031 (M) | `gdb-open-a-core-and-read-the-crash-frame`, `gdb-core-threads-and-frames`, `gdb-core-missing-libraries-and-sysroot` | process-core |
| 1 | C | T033 (M) | `elf-headers-and-notes-with-readelf`, `elf-symbol-tables-and-stripped-binaries`, `shared-library-needs-without-running-the-binary` | binary-analysis |
| 1 | D | T032 (H) | `build-id-links-binary-core-and-debug-file`, `debuginfod-lookup-by-build-id`, `dwarf-sections-and-split-debug-files` | debug-artifacts (first two), binary-analysis (third) |
| 1 | E | T037 (M) | `strace-output-line-formats`, `strace-last-syscalls-before-a-crash` | process-core |
| 2 | B2 | T036 (M, needs T031) | `glibc-malloc-abort-messages-decode`, `valgrind-memcheck-report-decode`, `asan-report-decode`, `heap-corruption-clues-in-a-core` (weak, optional) | process-core |
| 2 | C2 | T034 (H, needs T010 only) | `x86-64-registers-and-calling-convention`, `x86-64-syscall-registers-at-a-crash`, `faulting-instruction-to-fault-address`, `disassemble-around-the-crash-pc` | binary-analysis |
| 2 | D2 | T035 (H, needs T031) | `pie-address-to-file-offset-in-a-core`, `stripped-binary-crash-without-symbols`, `siginfo-si-code-names-and-values`, `x86-fault-to-signal-and-si-code` | binary-analysis (first two), process-core (last two) |
| 3 | integrate | L task, human-approved | cross-lane Related links, `tools/man-check/packages.txt` rows if item 1 is approved | none |
| 4 | review | T061 (H) | all of the above, fresh session, per card verdict in the task logs | none |
| 5 | skill | T091 (M) | the skill `user-core-analysis` over the E3 cards | none |

Notes on the order:
- Wave 1 lanes A to E touch disjoint files and can run in parallel (M lanes A, B, C, E on the M provider; D on the H provider). T034 has no dependency on T031 or T033 by the INDEX, so it may move to wave 1 if an H session is free; it is placed in wave 2 only because T033 should land first so that its disassembly card can name the objdump rows once.
- T035 and T036 need T031 by the INDEX; start them when the T031 cards are written (not when reviewed) only if their Related lists use ids of the deck as it is; otherwise wait for T031's verdict.
- T035 card 2 and T032 card 1 overlap on the build-id debug-file lookup: lane D owns the explanation, lane D2 gives the short crash recipe and the cross link is added at integration.
- Review: T061 needs T016 and T030 to T037. The INDEX note on `EXECUTION.md` (H3, M4, L3 bundles) means the human splits the runs by epic first; this lane table is the proposed split for E3.
- Suggested cost: each M lane about 3 points; the H lanes carry the risk (per-family facts, ABI).

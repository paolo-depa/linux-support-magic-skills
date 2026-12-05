# N2-X runner log: kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost

Task N2-X, lane N2-X, tier M. Host kernel from `uname -r`: 7.3.6-2-default (the lane brief's survey names 7.3.5-1). Run as non-root, every command under `timeout 10`; nothing written outside `/tmp/opencode/N2-X/`. Source tree for C1 to C22 and C24: `/usr/src/linux-7.3.6-2`. Tool versions on this host: GNU sed 4.10, grep 3.12, coreutils 9.12, gzip 1.15.

## kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: runner

| Claim | Exact command | Exit code | First 15 lines of output (structure) | Host and tool version | What the card says | Result |
| - | - | - | - | - | - | - |
| C1 | `sed -n 318,335p /usr/src/linux-7.3.6-2/Documentation/locking/lockdep-design.rst` | 0 | `Performance:` header; line `render the system practically unusably slow.`; no percentage in range | 7.3.6-2-default, GNU sed 4.10 | checking every lock event would be practically unusably slow | AGREE |
| C2 | `sed -n 318,335p /usr/src/linux-7.3.6-2/Documentation/locking/lockdep-design.rst` | 0 | line `only once. A simple stack of` present | 7.3.6-2-default, GNU sed 4.10 | each lock sequence checked only once | AGREE |
| C3 | `grep -n "INFO: lockdep is turned off." /usr/src/linux-7.3.6-2/kernel/locking/lockdep.c` | 0 | matches at lines 6866 and 6894 | 7.3.6-2-default, GNU grep 3.12 | this string is printed by lockdep | AGREE |
| C4 | `sed -n 18,26p /usr/src/linux-7.3.6-2/lib/debug_locks.c` | 0 | comment line `shut up after that.` present | 7.3.6-2-default, GNU sed 4.10 | after the first bug later ones are not reported | AGREE |
| C5 | `sed -n 47,48p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kasan.rst` | 0 | line `Generic KASAN is supported on x86_64, arm, arm64, powerpc, riscv, s390, xtensa,` present | 7.3.6-2-default, GNU sed 4.10 | generic KASAN supports x86_64 | AGREE |
| C6 | `sed -n 18,22p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kasan.rst` | 0 | line `it has significant performance and memory overheads.` present | 7.3.6-2-default, GNU sed 4.10 | significant performance and memory overheads | AGREE |
| C7 | `sed -n 89,102p /usr/src/linux-7.3.6-2/lib/Kconfig.kasan` | 0 | help line `Consumes about 1/8th of available memory at kernel start and adds an` present | 7.3.6-2-default, GNU sed 4.10 | about 1/8th of memory at start | AGREE |
| C8 | `sed -n 89,102p /usr/src/linux-7.3.6-2/lib/Kconfig.kasan` | 0 | line `overhead of ~50% for dynamic allocations.` present | 7.3.6-2-default, GNU sed 4.10 | about 50 percent for dynamic allocations | AGREE |
| C9 | `sed -n 89,102p /usr/src/linux-7.3.6-2/lib/Kconfig.kasan` | 0 | line `The performance slowdown is ~x3.` present | 7.3.6-2-default, GNU sed 4.10 | slowdown about x3 | AGREE |
| C10 | `sed -n 141,160p /usr/src/linux-7.3.6-2/lib/Kconfig.kasan` | 0 | KASAN_INLINE help line `Faster than KASAN_OUTLINE (gives ~x2 boost for` present | 7.3.6-2-default, GNU sed 4.10 | KASAN_INLINE about x2 faster for some workloads | AGREE |
| C11 | `sed -n 141,160p /usr/src/linux-7.3.6-2/lib/Kconfig.kasan` | 0 | line `but makes the kernel's .text size much bigger.` present | 7.3.6-2-default, GNU sed 4.10 | .text gets much bigger | AGREE |
| C12 | `sed -n 103,105p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kasan.rst` | 0 | line `By default, KASAN prints a bug report only for the first invalid memory access.` present | 7.3.6-2-default, GNU sed 4.10 | only the first bad access is reported by default | AGREE |
| C13 | `grep -n "BUG: KASAN" /usr/src/linux-7.3.6-2/mm/kasan/report.c` | 0 | line 247 `pr_err("BUG: KASAN: %s in %pS\n", ...)`; also line 619 | 7.3.6-2-default, GNU grep 3.12 | reports start with `BUG: KASAN:` | AGREE |
| C14 | `sed -n 14,18p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | line `thread scans the memory every 10 minutes (by default) and prints the` present | 7.3.6-2-default, GNU sed 4.10 | a kernel thread scans every 10 minutes by default | AGREE |
| C15 | `sed -n 22,25p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | example line `# cat /sys/kernel/debug/kmemleak` present | 7.3.6-2-default, GNU sed 4.10 | leaks listed in `/sys/kernel/debug/kmemleak` | AGREE |
| C16 | `sed -n 255p /usr/src/linux-7.3.6-2/mm/Kconfig.debug` | 0 | line `feature will introduce an overhead to memory` present; no number | 7.3.6-2-default, GNU sed 4.10 | adds overhead to allocations, no figure | AGREE |
| C17 | `sed -n 288,292p /usr/src/linux-7.3.6-2/mm/Kconfig.debug` | 0 | help line `kmemleak scan may be cpu intensive and can` present | 7.3.6-2-default, GNU sed 4.10 | a scan may be CPU intensive | AGREE |
| C18 | `sed -n 288,292p /usr/src/linux-7.3.6-2/mm/Kconfig.debug` | 0 | line `stall user tasks at times.` present | 7.3.6-2-default, GNU sed 4.10 | a scan can stall user tasks at times | AGREE |
| C19 | `sed -n 41,42p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | line `modified at run-time by writing to the` present | 7.3.6-2-default, GNU sed 4.10 | writes are run-time parameter changes | AGREE |
| C20 | `sed -n 43,46p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | item `off` with `disable kmemleak (irreversible)` present | 7.3.6-2-default, GNU sed 4.10 | `off` is irreversible | AGREE |
| C21 | `sed -n 57,58p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | item `scan` with `trigger a memory scan` present | 7.3.6-2-default, GNU sed 4.10 | `scan` starts a scan | AGREE |
| C22 | `sed -n 59,62p /usr/src/linux-7.3.6-2/Documentation/dev-tools/kmemleak.rst` | 0 | item `clear` with `clear list of current memory leak suspects, done by` present | 7.3.6-2-default, GNU sed 4.10 | `clear` clears the list | AGREE |
| C23 | `zgrep -e CONFIG_PROVE_LOCKING -e CONFIG_KASAN -e CONFIG_DEBUG_KMEMLEAK /proc/config.gz` | 0 | three lines: `# CONFIG_DEBUG_KMEMLEAK is not set`, `# CONFIG_KASAN is not set`, `# CONFIG_PROVE_LOCKING is not set` | 7.3.6-2-default, gzip 1.15 | this host has none of the three set | AGREE |
| C24 | `ls -d /usr/src/linux-7.3.6-2` | 0 | prints `/usr/src/linux-7.3.6-2` | 7.3.6-2-default, coreutils 9.12 | the named source tree is 7.3.6 | AGREE |
| C25 | - | - | - | 7.3.6-2-default | run-time percentage of lockdep: not checked | SKIPPED (quote-only: tools/claimcheck) |
| C26 | - | - | - | 7.3.6-2-default | stock distro settings and package names: not checked | SKIPPED (quote-only: tools/claimcheck) |
| C27 | - | - | - | 7.3.6-2-default | each option needs a built kernel and a reboot: lane rule | SKIPPED (quote-only: tools/claimcheck) |

Note: C23 was run both as the writer's `zcat /proc/config.gz` piped to grep and as the pipe-free `zgrep` form above; outputs were identical. The host now runs 7.3.6-2-default while the survey names 7.3.5-1; `uname -r` recorded. No `perf` was run, nothing needed root, and the kmemleak debugfs file was not touched.

trial: claims=27 agree=24 disagree=0 cannot-run=0 skipped=3
STATUS: DONE
cost: in=9000 out=3000 (estimate)

# N5-F: whole-deck check-man dry run (D4-approved network run)

Files changed: none tracked (report: dev/logs/man-check-2026-12-14.json and .md; this log: dev/logs/N5-F.md).

## Run

Command: `python3 tools/check-man --out dev/logs/man-check-2026-12-14`
Wall time: ~2 min (all images already local; no pulls)
Images pulled: none (all 8 approved images were already local)
Exit status: 0
stdout (full):
```
check-man: report goes under dev/logs/; it is untracked unless you commit it
wrote dev/logs/man-check-2026-12-14.json and dev/logs/man-check-2026-12-14.md
dry run: cards unchanged (use --apply to rewrite tags)
```

Images probed (main): almalinux:10, almalinux:9, debian:13, bci-base:15.6
Images probed (candidates): bci-base:15.7 (local), registry.suse.com/suse/sle15:15.6 (local)
Cards with no `## Commands` section (skipped): 6 (benchmark-method-baseline-repeat-and-tool-limits, ebpf-tracing-overhead-and-measure-before-use, kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost, log-lines-over-reading-pitfalls, sysstat-collection-restart-marks-and-retention, use-method-run-queue-and-saturation)

## Installs

No image pulls were needed. All four main images and two candidate images were already local.

### almalinux:10 (rhel)
Installed cleanly: man-db (base), elfutils (for eu-unstrip), plus many others already in base image.
Install failures:
- **libdebuginfod1**: "No match for argument: libdebuginfod1" — package does not exist in AlmaLinux 10 repos. The debuginfod-find binary IS present in the base image (tool found; cache has .present).
- **coreutils**: conflict with coreutils-single (already installed in base). All coreutils tools ARE present.

### almalinux:9 (rhel)
Installed cleanly: man-db (base).
Install failures:
- **subscription-manager**: tool absent (.missing cached from prior run; no install attempt in this run's log).

### debian:13 (debian)
Installed cleanly: man-db, binutils, elfutils (eu-unstrip), libdebuginfod1t64, devscripts (debuild), dpkg-dev, linux-perf (perf), trace-cmd, and all others. No install errors.
Notable: libdebuginfod1t64 installed but debuginfod-find binary is NOT provided by that package (tool missing → .missing).

### registry.suse.com/bci/bci-base:15.6 (sles)
Installed cleanly: man, elfutils (eu-unstrip), libdebuginfod1, rpm-build, and most others.
Install failures:
- **perf**: "not found in package names" — not available in BCI 15.6 repos.
- **rpm**: conflict with rpm-ndb (already installed in base). The rpm tool IS present in the base image.

### D4-guessed package outcomes (summary)

| D4 guess | Result |
|---|---|
| eu-unstrip → elfutils (all families) | PRESENT in almalinux:10, debian:13, bci-base:15.6. elfutils installed cleanly on all three. ✓ |
| debuginfod-find → libdebuginfod1 (rhel/sles) | almalinux:10: package not in repos, tool present in base. bci-base:15.6: libdebuginfod1 installed but binary not provided → .missing. |
| debuginfod-find → libdebuginfod1t64 (debian) | debian:13: installed but binary not provided → .missing. |
| subscription-manager → subscription-manager (rhel) | almalinux:9: .missing (tool not in base image, no install attempted this run). |

## Report (whole deck)

Overall row-status counts (721 rows across 206 cards with commands):
- confirmed: 160
- flag-missing: 19
- not-checkable: 167
- tool-missing: 375

Proposed tags: 151 rows → `man`, 570 rows → `unverified`.

## E4 (debug-artifacts)

Row-status counts (57 rows across 18 cards):
- confirmed: 34
- flag-missing: 4
- not-checkable: 14
- tool-missing: 5

### Card-by-card confirmed rows

| Card | Confirmed rows |
|---|---|
| build-id-links-binary-core-and-debug-file | 1, 2, 3, 4 |
| debug-kernel-flavor-is-not-the-debuginfo-package | 1 |
| debuginfo-package-per-family | 1, 4 |
| debuginfod-urls-make-analysis-tools-contact-servers | 1, 2, 3 |
| debuild-dh-strip-dbgsym-packages-and-deb-build-options | 1, 2, 3, 4 |
| kernel-debuginfo-package-contents-vmlinux-and-module-files | 1 |
| kernel-flavor-suffix-and-debuginfo-package-names-per-family | 1 |
| kernel-module-identity-vermagic-modinfo-and-module-symvers | 1, 2, 3, 4, 5, 6 |
| rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module | 1, 5, 6 |
| rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros | 1 |
| symbols-must-match-the-dump | 1, 3, 4, 5, 6 |
| userland-compiler-flags-for-debug-info-optimization-and-frame-pointers | 2, 3, 4 |

### Non-confirmed rows (for reference)

| Card | Row | Result | Note |
|---|---|---|---|
| debuginfo-package-per-family | 2 | not-checkable | kernel path |
| debuginfo-package-per-family | 3 | not-checkable | kernel path |
| debuginfo-package-per-family | 5,7,8,9 | not-checkable | kernel path |
| debuginfo-package-per-family | 6 | tool-missing | |
| debuginfod-lookup-by-build-id | 1,2,3 | tool-missing | debuginfod-find missing (see above) |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | 1,3 | not-checkable | kernel path |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | 2 | tool-missing | |
| kernel-debug-info-dwarf-btf-options-and-what-btf-carries | 1 | not-checkable | |
| kernel-debuginfo-package-contents-vmlinux-and-module-files | 2 | not-checkable | kernel path |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | 1 | not-checkable | |
| kernel-lockdep-and-kmemleak-report-strings-and-table-limits | 1 | not-checkable | |
| rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module | 2 | flag-missing | |
| rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module | 3,4 | not-checkable | |
| rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros | 2 | flag-missing | |
| symbols-must-match-the-dump | 2 | flag-missing | |
| userland-compiler-flags-for-debug-info-optimization-and-frame-pointers | 1 | flag-missing | |

## Cache

Before (4 dirs, 96 files total):
```
dev/cache/man-check/almalinux_10/ 32
dev/cache/man-check/almalinux_9/ 5
dev/cache/man-check/debian_13/ 31
dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/ 28
```

After (same 4 dirs, 804 files total, +708):
```
dev/cache/man-check/almalinux_10/ 271  (+239)
dev/cache/man-check/almalinux_9/ 5  (+0)
dev/cache/man-check/debian_13/ 274  (+243)
dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/ 254  (+226)
```

No new cache dirs created (no new images used). almalinux_9 unchanged (same 5 files: dnf.man, dnf.help, dnf.present, _install.log, subscription-manager.missing).

## Checks

`git status --short` (verbatim):
```
 M tools/check-man
 M tools/man-check/packages.txt
 M tools/test_check_man_out.py
?? dev/logs/N5-0.md
?? dev/logs/N5-D4.md
?? dev/logs/N5-E.md
?? dev/logs/N5-F0.md
?? dev/logs/N5-F1.md
?? dev/logs/N5-P.md
?? dev/logs/man-check-2026-12-14.json
?? dev/logs/man-check-2026-12-14.md
?? tools/test_check_man_parse.py
```

Cache dir not visible in git status (git-ignored as expected).

Result: dry run complete; report at dev/logs/man-check-2026-12-14.{json,md}.
STATUS: DONE
cost: in=80000 out=15000 (estimate)

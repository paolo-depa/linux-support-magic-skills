# N2-L: Related links among the 14 E4 cards

Lane N2-L, editor. Read all 14 cards before linking. Snapshot taken first:
`tools/snapshot --dest /tmp/opencode/N2-L/base ...` exited 0 (14 files, sums ok,
compare ok). Links point only to another of the 14 cards, chosen where both
cards' text shows the relation. No self-link. All ids exist.

## Files changed

- deck/cards/debug-artifacts/kernel-config-debug-options-read-from-running-kernel-or-vmcore.md
- deck/cards/debug-artifacts/kernel-debug-info-dwarf-btf-options-and-what-btf-carries.md
- deck/cards/debug-artifacts/kernel-kallsyms-and-unwinder-choice-decide-trace-quality.md
- deck/cards/debug-artifacts/kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost.md
- deck/cards/debug-artifacts/debug-kernel-flavor-is-not-the-debuginfo-package.md
- deck/cards/debug-artifacts/kernel-flavor-suffix-and-debuginfo-package-names-per-family.md
- deck/cards/debug-artifacts/kernel-debuginfo-package-contents-vmlinux-and-module-files.md
- deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md
- deck/cards/debug-artifacts/rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module.md
- deck/cards/debug-artifacts/rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros.md
- deck/cards/debug-artifacts/debuild-dh-strip-dbgsym-packages-and-deb-build-options.md
- deck/cards/debug-artifacts/userland-compiler-flags-for-debug-info-optimization-and-frame-pointers.md
- deck/cards/performance/perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources.md
- deck/cards/performance/trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports.md
- dev/logs/N2-L.md

Other modified paths in `git status` (deck/eval/questions.jsonl, dev/backlog/review-core.md,
dev/e4a-fact-survey.md, dev/lane-brief.md, dev/skeleton.md and the N2-*.md logs) belong
to other lanes; not touched here.

## Links added per card

- kernel-config-debug-options-read-from-running-kernel-or-vmcore (559 -> 638):
  - kernel-debug-info-dwarf-btf-options-and-what-btf-carries: DEBUG_INFO and BTF options
  - kernel-kallsyms-and-unwinder-choice-decide-trace-quality: KALLSYMS and unwinder options
  - kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: KASAN, kmemleak, lockdep options
- kernel-debug-info-dwarf-btf-options-and-what-btf-carries (567 -> 617):
  - kernel-config-debug-options-read-from-running-kernel-or-vmcore: where the options are read
  - kernel-kallsyms-and-unwinder-choice-decide-trace-quality: ORC tables in a module
- kernel-kallsyms-and-unwinder-choice-decide-trace-quality (583 -> 661):
  - kernel-config-debug-options-read-from-running-kernel-or-vmcore: the KALLSYMS options
  - kernel-debug-info-dwarf-btf-options-and-what-btf-carries: ORC tables in a module
  - kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: lockdep and kmemleak select KALLSYMS
- kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost (624 -> 674):
  - kernel-config-debug-options-read-from-running-kernel-or-vmcore: the detector options
  - kernel-kallsyms-and-unwinder-choice-decide-trace-quality: detectors select KALLSYMS
- debug-kernel-flavor-is-not-the-debuginfo-package (619 -> 669):
  - kernel-flavor-suffix-and-debuginfo-package-names-per-family: flavor and package names
  - kernel-debuginfo-package-contents-vmlinux-and-module-files: what the debuginfo holds
- kernel-flavor-suffix-and-debuginfo-package-names-per-family (639 -> 686):
  - debug-kernel-flavor-is-not-the-debuginfo-package: debug kernel vs symbols
  - kernel-debuginfo-package-contents-vmlinux-and-module-files: what the package installs
- kernel-debuginfo-package-contents-vmlinux-and-module-files (623 -> 666):
  - kernel-flavor-suffix-and-debuginfo-package-names-per-family: package names
  - debug-kernel-flavor-is-not-the-debuginfo-package: debug kernel vs symbols
- kernel-module-identity-vermagic-modinfo-and-module-symvers (610 -> 636):
  - rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module: building the module
- rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module (560 -> 608):
  - kernel-module-identity-vermagic-modinfo-and-module-symvers: srcversion and symvers
  - kernel-flavor-suffix-and-debuginfo-package-names-per-family: release and flavor
- rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros (628 -> 699):
  - debuild-dh-strip-dbgsym-packages-and-deb-build-options: the Debian builder
  - userland-compiler-flags-for-debug-info-optimization-and-frame-pointers: optflags
  - kernel-debuginfo-package-contents-vmlinux-and-module-files: what the package installs
- debuild-dh-strip-dbgsym-packages-and-deb-build-options (688 -> 699, trimmed):
  - rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: the RPM builder
- userland-compiler-flags-for-debug-info-optimization-and-frame-pointers (630 -> 674):
  - rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: optflags
  - debuild-dh-strip-dbgsym-packages-and-deb-build-options: dpkg-buildflags
- perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources (646 -> 699):
  - trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports: offline file from another host
  - kernel-kallsyms-and-unwinder-choice-decide-trace-quality: --kallsyms names
- trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports (625 -> 678):
  - perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources: offline file from another host
  - kernel-kallsyms-and-unwinder-choice-decide-trace-quality: the stored kallsyms

29 new Related lines in total.

## Trims

debuild-dh-strip-dbgsym-packages-and-deb-build-options: the card was 688 tokens,
738 with two new links added. One link was dropped, leaving 713 with the single
rpmbuild link; three filler cuts brought it to 699.

- `<NN>` the first two build-id digits, `<REST>` the others.
  -> `<NN>` first two build-id digits, `<REST>` rest.
- policy recommends supporting the variable. dh_strip also reads `noautodbgsym`
  and its alias `noddebs`.
  -> policy recommends it. dh_strip reads `noautodbgsym`, alias `noddebs`.
- Debian dbgsym packages are named `<NAME>-dbgsym` ...
  -> dbgsym packages are named `<NAME>-dbgsym` ...

Token count before trim: 713; after trim: 699. No command, tag, number, path,
flag or source row removed.

## Verification

- tools/snapshot (before edits): exit 0, 14 files, sums ok, compare ok.
- tools/room --limit 700 on the 14 files: exit 0, 0 over.
- tools/lanecheck --related-only --base /tmp/opencode/N2-L/base --limit 700 --no-stray
  on the 13 cards whose only change is Related: all PASS (2 checks each: size,
  related-only, +N -0 lines).
- tools/validate.py: 0 errors, 185 warnings (pre-existing over-600 budget warnings
  across the deck; reviewed cards may be 600-700).

STATUS: DONE
cost: in=42000 out=9000 (estimate)

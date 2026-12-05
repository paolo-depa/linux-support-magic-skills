# N2-P pass-2 reviews of 14 E4 cards (detectors card, Related links); verdicts and audit

Lanes: P, RL.

## Lane P

## kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: fixed

Defects by class (all found by reviewer static; the runner had 24 AGREE, 0 DISAGREE, 0 CANNOT-RUN, 3 SKIPPED):
- Reversed or too narrow logic (reviewer static): `if INFO: lockdep is turned off. -> the first locking bug was reported` is not the only cause. In `kernel/locking/lockdep.c` the string is printed by `debug_show_all_locks` and `debug_show_held_locks` whenever `debug_locks` is already 0, and `debug_locks_off_graph_unlock` also switches lockdep off on table-full lines such as `BUG: MAX_LOCKDEP_KEYS too low!` (line 1375, `print_lockdep_off` says "turning off the locking correctness validator."). Fixed: the line now names both causes and says other causes are not checked. The runner C3/C4 rows proved only the string and the first-bug comment, so the overreach passed them.
- Claim true on the writer's host only / lane rule (reviewer static): the card never named the host kernel ("This host's config" and "tree 7.3.6"). Fixed to "This host (kernel 7.3.6-2-default)" and "7.3.6-2 source tree on this host" (`uname -r` = 7.3.6-2-default, runner note, C24 tree exists).
- Version boundary (reviewer static): figures were stated with no per-release note after KD-16 was cut. Added the Pitfall "Figures are for the 7.3.6-2 tree; other releases, backports: not checked."
- Unsupported nuance (reviewer static): "about 50% more for dynamic allocations" adds "more" (of what is not stated). Kconfig help says "adds an overhead of ~50% for dynamic allocations". Reworded to the overhead wording.
- No other class hit: no command row, no placeholder, no card id inline, no pipe, no state-changing step (kmemleak writes named in words in Pitfalls), tags: `verified: none` is right for a card with no Commands table. Quotes re-read in /usr/src/linux-7.3.6-2: Kconfig.kasan 1/8th, ~50%, ~x3, ~x2 boost, .text much bigger; kasan.rst x86_64 and "significant performance and memory overheads", first-report default; kmemleak.rst 10 minutes, `off` irreversible, `scan`, `clear`; mm/Kconfig.debug overhead and "stall user tasks at times"; lockdep-design.rst "unusably slow", "only once". All match the card.

Calibration: re-ran C9 (`sed -n 89,102p lib/Kconfig.kasan`, read-only, output under /tmp/opencode/N2-P/): line `The performance slowdown is ~x3.` present, matches the runner AGREE. Runner calibrated: matches.

Unchecked: distro settings and packages (KD-15, `n/a: not checked`); lockdep and kmemleak run-time percentages (KD-6, none exist locally); other lockdep switch-off causes; release boundaries of every figure (KD-16 not read, not stored); whether "~50%" refers to memory or time (source silent); `tools/claimcheck` ran only via the runner (SKIPPED rows C25 to C27 are rules or `not checked` rows, compared by hand: fine).

Size: 624 tokens by `tools/room` (writer was 554); under the 700 limit, over the 600 validator warning. The warning is one of the 181 and not an error; the added tokens are the fixes above.

Rows KD-1 to KD-16, cut or shortened (writer log N2-W1 read only after my own comparison):
- KD-1: cut (default n, DEBUG_KERNEL, select list); logged under Cut rows. The lane order cut the select list first only; cutting the rest is not a cost loss.
- KD-2 (cost): kept in full.
- KD-3: shortened to the INFO line; logged (and corrected by me, see above).
- KD-4: cut; logged.
- KD-5: cut; logged. Now the `MAX_LOCKDEP_KEYS too low!` string is in the card again as a cause for the KD-3 line (line 1375 checked); the 8191 and `lock-classes` parts stay cut.
- KD-6 (cost): kept ("Percentage: not checked").
- KD-7 (cost): shortened (bug classes, arm64-only note cut); logged; the cost words and x86_64 are kept.
- KD-8 (cost): shortened (GCC or Clang cut); logged; 1/8th, 50%, x3 kept.
- KD-9 (cost): shortened (CONFIG_STACKTRACE cut); logged; x2 and .text kept.
- KD-10: shortened to the first-report sentence; logged.
- KD-11 (cost): shortened (debugfs mount, 600 period cut); logged; 10 minutes, debugfs file kept.
- KD-12 (cost): kept in full.
- KD-13: shortened (boot parameters, uid 1000 denial); logged; the state-change warning and irreversible `off` kept.
- KD-14: cut; logged. KD-15: kept as `n/a: not checked` once. KD-16: cut; logged.
- Result: no cost row was lost without a log entry; all seven cost rows are present, KD-7, KD-8, KD-9, KD-11 shortened to non-cost parts only. No sourced cost number lost.

Does the card name the host kernel as the lane rule asks? Before my edit: no (it said "this host" without the kernel name). After: yes, "kernel 7.3.6-2-default" (host now; the lane brief says 7.3.5-1, noted, the `/proc/config.gz` check is the running kernel).

Question drafts (/tmp/opencode/E4-KDET/Q.jsonl): both judged right, not edited. Q1 is prose about KASAN time and memory cost, answered by the card (x3, 1/8th, 50%); Q2 is the log string in the card symptoms and body, class log, topic debug-artifacts. Neither holds a reviewer note.

Checks after the edit: `tools/room --limit 700` exit 0; `tools/validate.py` 0 errors; `tools/check-man --offline` run, exit 0, dry run (no tags rewritten; it wrote its report under /tmp/opencode/man-check/).

## For the human
- Card is 624 tokens (validator warns above 600). If a 600 target matters, cut the Pitfalls release note or the eBPF Related reason.
- The host kernel moved from 7.3.5-1 (lane brief) to 7.3.6-2-default; the card names the new one.

trial: reran=1-per-card fixes=4 found-by-runner-disagree=0 found-by-reviewer-static=4 found-by-reviewer-cannot-run=0

lane-cost: in=60000 out=6000 (estimate)

## Lane RL

Sources used: brief, review-core, the 14 cards, base copies in /tmp/opencode/N2-L/base, N2-L log sections "Links added per card" and "Trims". No runner log, no calibration run. No claim restored, so no audit file.

## kernel-config-debug-options-read-from-running-kernel-or-vmcore: approved

| Link | Verdict | Reason |
| - | - | - |
| kernel-debug-info-dwarf-btf-options-and-what-btf-carries | true | config card lists DEBUG_INFO, DEBUG_INFO_BTF; target is the card on those options and BTF |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | true | config card lists KALLSYMS, KALLSYMS_ALL, UNWINDER_ORC; target is about exactly those |
| kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost | true | config card lists KASAN, DEBUG_KMEMLEAK, PROVE_LOCKING; target covers those detectors |

## kernel-debug-info-dwarf-btf-options-and-what-btf-carries: approved

| Link | Verdict | Reason |
| - | - | - |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | true | the options this card names are read by the methods in the target |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | true | this card shows loop.ko has `.orc_unwind`, `.orc_unwind_ip`; target says ORC reads those tables |

## kernel-kallsyms-and-unwinder-choice-decide-trace-quality: fixed

| Link | Verdict | Reason |
| - | - | - |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | true | KALLSYMS options are read by the target's methods and listed in it |
| kernel-debug-info-dwarf-btf-options-and-what-btf-carries | true | both cards name `.orc_unwind`, `.orc_unwind_ip` |
| kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost | true as a pointer, label false | the select fact is only in THIS card; the target never mentions KALLSYMS or select. Label changed to "lockdep and kmemleak costs", which the target covers |

Edit: Related label only.

## kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost: fixed

| Link | Verdict | Reason |
| - | - | - |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | true | config card lists KASAN, DEBUG_KMEMLEAK, PROVE_LOCKING and how to read them |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | true after relabel; old label false | old label "detectors select KALLSYMS": the kallsyms card says only LOCKDEP selects KALLSYMS and KALLSYMS_ALL and DEBUG_KMEMLEAK selects KALLSYMS; it says nothing for KASAN, and "detectors" includes KASAN. This card has no KALLSYMS text. New label "lockdep and kmemleak select KALLSYMS" matches the target text |

Edit: Related label only. The relation was confirmed from the text of the kallsyms card (lockdep, kmemleak), not for KASAN.

## debug-kernel-flavor-is-not-the-debuginfo-package: approved

| Link | Verdict | Reason |
| - | - | - |
| kernel-flavor-suffix-and-debuginfo-package-names-per-family | true | both define flavor and name `kernel-<flavor>-debuginfo` style packages |
| kernel-debuginfo-package-contents-vmlinux-and-module-files | true | target lists what a debuginfo package installs; this card says debuginfo holds symbols |

## kernel-flavor-suffix-and-debuginfo-package-names-per-family: approved

| Link | Verdict | Reason |
| - | - | - |
| debug-kernel-flavor-is-not-the-debuginfo-package | true | both state `-dbg` and debug flavors are not the same as symbols |
| kernel-debuginfo-package-contents-vmlinux-and-module-files | true | both name `kernel-debuginfo-common-<arch>` and `linux-image-<KVER>-dbg`; target lists installed files |

## kernel-debuginfo-package-contents-vmlinux-and-module-files: approved

| Link | Verdict | Reason |
| - | - | - |
| kernel-flavor-suffix-and-debuginfo-package-names-per-family | true | shares the variant packages and `-common-<arch>` rule |
| debug-kernel-flavor-is-not-the-debuginfo-package | true | target explains debug kernel versus symbols package |

## kernel-module-identity-vermagic-modinfo-and-module-symvers: approved

| Link | Verdict | Reason |
| - | - | - |
| rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module | true | target builds the module and compares `srcversion`, as this card describes |

## rebuild-crashed-kernel-build-environment-for-an-out-of-tree-module: approved

| Link | Verdict | Reason |
| - | - | - |
| kernel-module-identity-vermagic-modinfo-and-module-symvers | true | this card compares `srcversion` and uses `Module.symvers`; target covers both |
| kernel-flavor-suffix-and-debuginfo-package-names-per-family | true | this card uses `<KVER>`, `<KREL>`, `<FLAVOR>`; target explains the flavor suffix of the release |

## rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros: approved

| Link | Verdict | Reason |
| - | - | - |
| debuild-dh-strip-dbgsym-packages-and-deb-build-options | true | this card's debian row says "use debuild and dh_strip"; target is that card |
| userland-compiler-flags-for-debug-info-optimization-and-frame-pointers | true | this card builds with `gcc %{optflags}`; target has `rpm --eval '%optflags'` |
| kernel-debuginfo-package-contents-vmlinux-and-module-files | true (loose) | both describe the files a debuginfo package installs under `/usr/lib/debug`; target is kernel-specific, label "what the package installs" is general |

## debuild-dh-strip-dbgsym-packages-and-deb-build-options: approved

| Link | Verdict | Reason |
| - | - | - |
| rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros | true | its rhel/sles rows say "use rpmbuild"; target is the RPM builder with the same build-id layout |

Trim judged in the Trims section.

## userland-compiler-flags-for-debug-info-optimization-and-frame-pointers: approved

| Link | Verdict | Reason |
| - | - | - |
| rpmbuild-debuginfo-debugsource-subpackages-and-build-id-link-macros | true | this card's rhel row `rpm --eval '%optflags'`; target builds with `%{optflags}` |
| debuild-dh-strip-dbgsym-packages-and-deb-build-options | true | both carry `dpkg-buildflags --get CFLAGS` |

## perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources: approved

| Link | Verdict | Reason |
| - | - | - |
| trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports | true | both cards are about reading a recorded file on another host |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | true | this card names `--kallsyms` for symbols; target explains kallsyms content and zero addresses without privilege |

## trace-cmd-dat-file-carries-event-formats-and-kallsyms-for-offline-reports: approved

| Link | Verdict | Reason |
| - | - | - |
| perf-data-file-read-on-another-host-build-id-archive-and-symbol-sources | true | same offline-file topic |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | true | this card stores kallsyms (`dump --kallsyms`); target explains what kallsyms holds |

## Trims

Compared the debuild card with its base copy (diff). Three line edits plus the one added link:
- `<NN>` "the first two build-id digits, ... the others" -> "first two build-id digits, ... rest": same meaning, nothing lost.
- "policy recommends supporting the variable. dh_strip also reads `noautodbgsym` and its alias `noddebs`" -> "policy recommends it. dh_strip reads `noautodbgsym`, alias `noddebs`": "it" refers to `DEB_BUILD_OPTIONS`, the subject of the bullet; "also" dropped, not a fact. Both flags and the alias remain.
- "Debian dbgsym packages" -> "dbgsym packages": the card is Debian-only (title, rows, `debian-debug` archive); no family scope lost.

Lost: no command, tag, number, path, flag or source row. Table, tags, CONFIRM line, Pitfalls, sources unchanged. Verdict: lossless, so the trim stays; card approved. lanecheck related-only fails on this card as expected (section body changed by the trim).

## Checks after edits
- tools/room --limit 700 on the 14 cards: exit 0, 0 over (max 699).
- tools/lanecheck --related-only --base /tmp/opencode/N2-L/base --limit 700 --no-stray: pass on 13 cards; the trimmed card fails related-only only through the trim, size passes.
- tools/validate.py: 0 errors, 185 warnings (unchanged).

## For the human
- The kallsyms/detectors "select" relation is confirmed for lockdep and kmemleak from the kallsyms card text only; KASAN is not claimed. The select facts themselves remain tagged unverified in that card.

trial: reran=0 fixes=2 found-by-runner-disagree=0 found-by-reviewer-static=2 found-by-reviewer-cannot-run=0

lane-cost: in=60000 out=7000 (estimate)

STATUS: DONE
cost: in=120000 out=13000 (sum of the lane estimates)

# LK-1: lockdep card routing decision

## Findings

### Measure note (read first)
- The validator measures a skill body as `lib.tokens(text after the front matter)`, with `lib.tokens = ceil(chars / 3.5)` (`tools/validate.py` `check_skill`; warn above 1000, error above 1500).
- `tools/room` measures the WHOLE file, front matter included. The figure "kernel-oops-triage 982" in E-8 is the room figure; the validator body is **866**. E-3's "996" for debug-artifact-building is the validator body figure (room says 1124). All headroom below uses the validator body measure, because that is the one that gates `validate.py`.
- Body counts were computed with `lib.split_front_matter` + `lib.tokens` (read-only, nothing written).

### Lockdep and adjacent cards (grep -ril lockdep deck/cards/ finds exactly four; all in topic debug-artifacts; card tokens by `tools/room`, first column)
| id | tokens | topic | content |
| - | - | - | - |
| kernel-lockdep-and-kmemleak-report-strings-and-table-limits | 595 | debug-artifacts, artifacts: kernel-log | Report headers (`possible circular locking dependency detected`, recursive locking, inconsistent lock state), table-limit `BUG: MAX_LOCKDEP_KEYS too low!`, kmemleak `new suspected memory leaks`; lockdep reports only the first bug, so read the first splat. Related: taint-flags-decode. |
| kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost | 677 | debug-artifacts, artifacts: kernel-log | Needs a rebuild and reboot; the authors' stated costs for lockdep, generic KASAN (about x3), kmemleak; `INFO: lockdep is turned off.` means an earlier first bug or a full table; `BUG: KASAN:` reports only the first bad access. Symptoms are all log strings. |
| kernel-kallsyms-and-unwinder-choice-decide-trace-quality | 658 | debug-artifacts, artifacts: live, kernel-log | KALLSYMS and unwinder options; a `? ` before a trace address is unreliable; LOCKDEP selects KALLSYMS. Not a lockdep card: it is the trace-quality card. |
| kernel-config-debug-options-read-from-running-kernel-or-vmcore | 638 | debug-artifacts | Reading the build config (names PROVE_LOCKING, KASAN, DEBUG_KMEMLEAK). Already dealt by debug-artifact-building (step 2); no change. |

### Candidate skills (validator body tokens, headroom to 1000)
| skill | body | headroom | scope fit |
| - | - | - | - |
| kernel-oops-triage | 866 | 134 | Reads a kernel-log fault report (BUG/GPF/#PF/panic, taint, trace) from pasted lines. Both lockdep cards have `artifacts: kernel-log`, string-level symptoms, and L links taint-flags-decode, which this skill deals. Fits, funded. |
| kernel-hang-analysis | 999 | 1 | Stall classes (hung task, lockup, RCU, NFS). A lockdep splat is a report, not a stall. Cannot fund (a card id line alone costs about 19). Rejected. |
| kernel-crash-analysis | 789 | 211 | Vmcore sessions in crash/drgn. Funded, but a splat is read from the log, and oops-triage step 7 already hands a vmcore to it. Single home preferred. Rejected. |
| log-triage | 995 | 5 | Routing entry skill; its step 6 lists skills by symptom. A route "lockdep splat kernel-oops-triage;" costs about 10 tokens; no trim identified. Not funded. |
| debug-artifact-building | 996 | 4 | Scope is getting or building debug artifacts for a dump. L is kernel-output reading (E-3 exclusion stands). D (run-time cost) would need the card id line (about 19) plus a pointer (about 22) = about 41 tokens and a trim of at least 37 that no line in the skill safely gives (intro and gotchas are guards). Not funded. |

Oops-triage intent from dev/skill-set.md: "oops and panic decoding, taint flags". A lockdep splat sits next to that (WARNING-class kernel-log report with taint, followed by a trace), and the decode script (step 4) already decodes any saved trace. dev/skill-map.md has no per-card entry for the four cards (they postdate the map), so nothing in the map contradicts this.

## Decision

### Card 1: kernel-lockdep-and-kmemleak-report-strings-and-table-limits -> deal to kernel-oops-triage
### Card 2: kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost -> deal to kernel-oops-triage
One home for both; no other skill changes. The step 2 sentence below IS the routing sentence for a lockdep splat, so no step 7 change is needed (step 7 already names kernel-hang-analysis for a stall; a lockdep deadlock that hangs the host reaches it there).

Exact edits for the M lane (skills/kernel-oops-triage; `tools/skeleton` writes the `## Cards dealt` list and the front matter from `references.txt`):

1. `skills/kernel-oops-triage/references.txt`: insert two ids directly after `x86-page-fault-oops-extra-lines` (reading order of step 2):
   - `kernel-lockdep-and-kmemleak-report-strings-and-table-limits`
   - `kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost`
   Hand goes 10 -> 12 cards (below the 16 ceiling in dev/skill-map.md).
2. SKILL.md step 1, hand-kept text:
   - before: ``Find the oops, BUG, general protection fault, `#PF` or panic line.``
   - after: ``Find the oops, BUG, general protection fault, `#PF`, panic or lockdep line.``
   (without this, step 1's "or the log has no kernel fault" could dismiss a lockdep splat)
3. SKILL.md step 2, hand-kept text: after ``...with the extra lines from `references/x86-page-fault-oops-extra-lines.md`.`` and before ` Done when each headline field...` add exactly:
   ``For a lockdep splat read `references/kernel-lockdep-and-kmemleak-report-strings-and-table-limits.md`; for `INFO: lockdep is turned off.` or `BUG: KASAN:` read `references/kernel-lockdep-kasan-kmemleak-detectors-and-their-run-time-cost.md`.``
   (preceded by one space; both quoted strings appear verbatim in the cards)
4. `references.txt` line `#! description:` (skeleton copies it to the front matter): replace "kernel-mode page fault or panic, or a Tainted flag:" with "kernel-mode page fault, panic, lockdep splat or a Tainted flag:". New description 231 characters (limit about 300), still quoted (contains a colon). The description is front matter, so it costs no body tokens. Without this a lone lockdep splat never matches the skill.
5. After the edits: `python3 -B tools/skeleton`, `python3 -B tools/build.py`, `python3 -B tools/export.py`, `python3 -B tools/validate.py`. Optional doc touch, not required: dev/skill-set.md line 48 scope "oops and panic decoding, taint flags" may gain ", lockdep splat strings".

Token arithmetic (validator body measure, computed on the real text with the three edits applied in memory):
- before: 866 (3031 chars)
- edit 2 (step 1): +9 chars -> 869 on its own
- edit 3 (step 2 sentence): +240 chars
- Cards dealt: two lines `- <id>\n`, +128 chars
- total +377 chars -> 3408 chars -> **974 tokens**, headroom 26 under 1000 (no warning). Full-file `tools/room` will read about 1090; that is not the gate (hang-analysis, log-triage and others already read above 1000 on room with 0 warnings).
- Every later edit to this skill must stay within 26 tokens; do not add more cards without a trim.

### Card 3 (not a lockdep card, asked for completeness): kernel-kallsyms-and-unwinder-choice-decide-trace-quality -> accepted gap for now
- Natural home would be kernel-oops-triage step 4 (a `? ` before a trace address). With a short pointer (`A `? ` before a trace address is unreliable: references/<id>.md`) plus the id line, the body reaches 1011 tokens (computed), 11 over the 1000 budget. No safe trim of at least 11 tokens in that skill was identified, so no target is named.
- Accepted gap, sentence to carry: none now (no skill can carry it unfunded). A later task may fund it by trimming oops-triage text by at least 11 tokens, or by moving it to a skill with headroom; that is outside LK1.
- Other candidates: hang-analysis 1 and log-triage 5 headroom cannot fund; debug-artifact-building is at 4.

### Accepted gaps stated
- debug-artifact-building: stays without the two lockdep cards (E-3 exclusions stand). Routing sentence: none can be added (headroom 4); the config card it deals already lists PROVE_LOCKING, KASAN and DEBUG_KMEMLEAK, and the oops-triage hand now carries the cost card.
- log-triage: no lockdep route added (headroom 5, route about 10 tokens, trim not identified). A lockdep splat there is a fault line; the engineer reaches kernel-oops-triage by its description. Candidate for a later task: add `lockdep splat kernel-oops-triage;` to the step 6 "Else skill" list together with a trim of at least 5 tokens.
- kernel-hang-analysis, kernel-crash-analysis: no change.

## Checks
- `python3 -B tools/validate.py 2>&1 | tail -1` -> `213 cards, 24 skills: 0 errors, 0 warnings` (nothing changed by this task; only this log was written).
- `python3 -B tools/skeleton --check` -> `23 skills, up to date`.
- Token arithmetic reproduced with `tools/_lib.py` `split_front_matter` and `tokens` on in-memory text only; no skill or card file written.

STATUS: DONE

cost: in=60000 out=9000 (estimate)

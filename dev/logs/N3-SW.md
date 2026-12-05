# N3-SW Skill-writer Log: log-triage

Task N3-SW. Lane: N3-SW. Role: skill-writer, tier H. Goal: new entry skill `log-triage` (planned in `dev/skill-set.md`, no ADR).
Changed: `skills/log-triage/SKILL.md`, `skills/log-triage/references.txt`, `skills/log-triage/references/` (generated), this log.

## Routing table (symptom to card id or skill)

| Symptom in the pasted lines | Card id or skill |
|---|---|
| where are the logs, journal or rsyslog | log-sources-journald-and-rsyslog |
| journal filter by unit, priority, time, format | log-journalctl-filter-flags |
| rotated or compressed text logs | log-rotated-and-compressed-text-logs |
| filter a text log by pattern or window | log-text-file-filtering-grep-awk |
| which boot, several boots or files | log-boot-ids-and-merging-timelines |
| timestamps jump or order is wrong | log-clock-jumps-and-time-source |
| missing lines, log starts mid-boot | log-gaps-from-rate-limits-and-ring-wrap |
| repeated messages, top messages | log-counting-and-deduplicating-messages |
| does this line matter (new, rate, neighbours) | log-line-triage-by-context |
| alarming wording, harmless | log-alarming-wording-but-informational |
| routine-looking line that is a fault | log-routine-looking-lines-that-are-faults |
| one hit, silent path, dead code | log-lines-over-reading-pitfalls |
| which error came first | log-first-error-versus-cascade |
| kernel BUG at line | kernel-bug-at-line-and-report-fields |
| Tainted letters | kernel-taint-flags-decode |
| oops RIP function offset | oops-address-to-source-line |
| segfault at ip sp error | segfault-line-fields-and-visibility |
| OOM, MCE, EDAC, PCIe AER, IOMMU | skill hardware-memory-evidence |
| NVIDIA Xid | skill gpu-hpc-fabric |
| hung task, lockup, RCU stall | skill kernel-hang-analysis |
| NFS | skill nfs-analysis |
| block, SCSI, NVMe, ext4, XFS | skill storage-latency-analysis |
| link, tx timeout, martian, conntrack | skill network-drop-analysis |
| unit result, start limit, emergency, initramfs | skill systemd-investigation |
| AVC, AppArmor, audit, sshd, PAM | skill access-control-forensics |
| sos or supportconfig archive | skill support-archive-reading |
| dmesg -T wall-clock drift | skill time-dns-tls (its card log-dmesg-ctime-drift) |

## Design choices

- Entry skill: it deals the method and time cards plus the few kernel-fault decodes no skill holds. Symptom classes that another skill already owns are routed by skill name, so no card is copied twice and the body stays under the size limit. The skill names come from `dev/skill-set.md` and the `references.txt` of each skill.
- The 1,000-token body limit decided the card list: each dealt card costs its id twice (list and workflow). Cards dealt in other skills and covered by a neighbour (log-journalctl-previous-boot-and-saved-journal, log-dmesg-ctime-drift, log-auth-lines-are-data) were dropped; the data rule is a Rules line instead.
- Order: ask the human, normalise, one clock, holes and repeats, judge lines, route and mark the first error, report a timeline. Step 1 holds what to ask the human.
- Body measures 998 tokens by `tools/_lib.tokens`; description 230 characters, double-quoted by the generator.
- No command, flag or path appears in the hand-written text; the Gotchas are card-id pointers only.

## Not dealt

The 19 cards of `kernel-log` and `system-log` that were in no skill at start (found by reading every `references.txt`; `tools/skeleton --audit` only prints per skill): 13 are dealt (nine system-log and four kernel-log). Six are not:

| Card | Reason |
|---|---|
| oops-saved-log-decode-script | needs a vmlinux image and a script run; belongs to the planned `kernel-oops-triage` |
| x86-general-protection-fault-line-fields | oops depth card; planned `kernel-oops-triage`; body budget |
| x86-page-fault-error-code-decode | oops depth card; planned `kernel-oops-triage`; body budget |
| x86-page-fault-oops-extra-lines | oops depth card; planned `kernel-oops-triage`; body budget |
| x86-user-trap-lines-ip-sp-error | user-mode trap line; planned `user-core-analysis` or `kernel-oops-triage`; body budget |
| segfault-ip-to-library-offset | needs the library file and a symbol tool; planned `user-core-analysis` |

## Checks

| Command | Result |
|---|---|
| python3 tools/skeleton | 19 skills, 0 written (final) |
| python3 tools/build.py (once references.txt was final; rerun to confirm) | 20 skills, 182 references; `git status --short -- skills` lists only `skills/log-triage/` |
| tools/skeleton --check | exit 0 |
| tools/validate.py | 210 cards, 20 skills: 0 errors; no warning for log-triage |

Note: build.py ran several times while the card list was being cut for size; the last run wrote nothing and removed nothing.

Temporary files: `/tmp/opencode/dealt.txt`, `/tmp/opencode/before.txt` (scratch lists, removed). No cache or bytecode created by this lane.

Result: skill `log-triage` written with 17 cards dealt, body 998 tokens, all checks pass.

STATUS: DONE
cost: in=60000 out=14000 (estimate)

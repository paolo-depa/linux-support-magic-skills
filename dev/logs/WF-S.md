# WF-S schema: artifacts value live and topics packages and time-dns-tls; README topic list

Lanes: S, RD.

## Lane S

Lane WF-S, role writer, tier M. Schema-only task (no card written, moved or relabelled).

## Changes

- `tools/_lib.py`: `TOPICS` gains `packages` and `time-dns-tls` after `live-system`; `ARTIFACTS` gains `live` after `log`.
- `tools/convert`: `ARTIFACT_BY_TOPIC` gains `packages: [live]` and `time-dns-tls: [live]`, keeping the topic map complete with the new vocabulary. Checked first with `grep -n "live-system" tools/*.py tools/test_*.py`, which found `tools/convert:81` (`ARTIFACT_BY_TOPIC`); this file does list topics.
- `dev/card-spec.md`: the `artifacts` front-matter row gains `live` (output of commands run on a live host) after the `log` entry; the topics table gains two rows after `live-system`: `packages` and `time-dns-tls` with the wording the task gave. The worked example cards are untouched.
- `tools/test_validate.py`: `test_artifact_live_accepted` (an `artifacts: [live]` card validates; the existing `test_defect_unknown_artifact` still fails an unknown value), plus `test_topic_packages_in_its_folder_passes` and `test_topic_time_dns_tls_in_its_folder_passes`. No other `tools/test_*.py` asserts the exact topic or artifact list (`grep -n "live-system"` and `grep -n "kernel-log" tools/test_validate.py` only hit this file).

## Verification

- `PYTHONDONTWRITEBYTECODE=1 python3 -B` on every `tools/test_*.py`: all pass (claimcheck 22, eval_export 16, fixtures 5, kgrep 10, kmsg 8, lane_brief 17, man 8, mkmanifest 16, skeleton 10, taskcommit 14, validate 27).
- `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/validate.py`: `153 cards, 13 skills: 0 errors, 176 warnings`. The existing deck is unchanged; the warnings are the pre-existing ones from the deck cards.
- `git diff --stat` shows only `tools/_lib.py`, `tools/convert`, `dev/card-spec.md` and `tools/test_validate.py` from this lane; the other modified/untracked files (workflow templates, `tools/mkmanifest` and its tests, ADR 0010/0011, `dev/decisions.md`, etc.) belong to other lanes and were not touched.

## Other places that name the topic list

`grep -rn "live-system" tools dev/card-spec.md dev/GLOSSARY.md AGENTS.md skills/*/references.txt` found, besides the files edited above (`tools/_lib.py`, `tools/test_validate.py`, `tools/convert`, `dev/card-spec.md`):

- `skills/package-and-livepatch-forensics/references.txt:4` - `#! topics: system-log, live-system, kernel-log`
- `skills/procfs-sysfs-inspection/references.txt:4` - `#! topics: live-system`
- `skills/stuck-process-debugging/references.txt:4` - `#! topics: live-system, kernel-log, process-core`
- `skills/time-dns-tls/references.txt:4` - `#! topics: system-log, live-system`

`dev/GLOSSARY.md` and `AGENTS.md` name no topic list. A broader `grep -rn "#! topics:" skills/*/references.txt` also shows per-skill topic subsets in `skills/access-control-forensics`, `benchmarking`, `bpftrace-bcc-tracing`, `kernel-hang-analysis`, `performance-measurement`, `support-archive-reading`, `systemd-investigation` and `vendor-escalation-package`. Those are each skill's own selection, not the vocabulary; none was edited.

Temporary files: none created beyond this log; no bytecode or `__pycache__` left by the `-B`/`PYTHONDONTWRITEBYTECODE=1` runs.

lane-cost: in=24000 out=3800 (estimate)

## Lane RD

## Edit

- README.md line 31: replaced the nine-topic list with the eleven-topic list (added `packages` and `time-dns-tls`).
- Old: `` `performance` and `live-system`; ``
- New: `` `performance`, `live-system`, `packages` and `time-dns-tls`; ``

## Checks

- grep for old wording (`` `performance` and `live-system` ``): 0 matches (gone).
- grep for new wording (`` `live-system`, `packages` and `time-dns-tls` ``): 1 match, line 31 (correct).
- `git diff --stat README.md`: 1 file changed, 1 insertion(+), 1 deletion(-) — only line 31.

## Validator

`tools/validate.py`: 153 cards, 13 skills: 8 errors, 150 warnings.
All 8 errors are "differs from its source card; run tools/build.py" for skill reference copies (stale generated files, not mine). Warnings are token-budget overflows on cards.

Result: edit applied exactly once, only README.md line 31 changed.

lane-cost: in=8000 out=3000 (estimate)

STATUS: DONE
cost: in=32000 out=6800 (sum of the lane estimates)

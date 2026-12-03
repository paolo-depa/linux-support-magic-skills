# E12-RV: review of the topic `ha-cluster` change

Reviewer, tier H. No card and no claims table, so claimcheck does not apply. Reviewed: `git diff` of the six tracked files and the three new files, against `git show 9cb6ee4`, ADR 0011, `dev/worker-brief.md` and the survey sections "Result per original card" and "Decisions for the human". No file was edited by this review; no defect found.

## ADR 0012: approved

- Front matter (`status: accepted`, `approved: 2026-12-03`, `amends: 0005`) and sections (Decisions, Considered options, Consequences) follow ADR 0011.
- Topic `ha-cluster`, folder `deck/cards/ha-cluster/`, and the spec wording "high-availability cluster state: corosync membership and quorum, Pacemaker fencing, SBD and DLM evidence" are exact and equal to the `dev/card-spec.md` row.
- Seven planned cards: the list matches the survey's seven cluster cards (corosync token, votequorum, Pacemaker quorum, STONITH, SBD device, SBD timeouts, DLM) with the STONITH card under its renamed wording.
- "Nothing else moves": no card moves, no id changes, `live-system` keeps its meaning, the three NFS cards use existing topics. Matches the task statement and ADR 0011 decision 3.
- No invented decision found. All four considered options are marked "Rejected by the human".
- For the human to confirm (unchecked): the four option names ("four cluster cards in `live-system`", "hold those cards", "name it `cluster`", "`ha-cluster` for the five live-command cards only"). The survey names options (a) `live-system` and (b) hold, but not the last two. I had only the task's statement that all alternatives were rejected, so I could not trace those two to a source.

## decisions.md entry 27: approved

- Diff is 16 added lines at the end, no removed line (`git diff dev/decisions.md` shows no `-` line), so entry 26 and earlier are untouched. Numbering 27 follows 26.
- Content check against the human answers: fetch landed; ten cards (three NFS, seven cluster, the two split cards among them); topic approved and recorded in ADR 0012; both renamed ids exactly `nfs-estale-stale-file-handle-cause-and-client-evidence` and `stonith-fencing-loop-evidence-and-delay-options`; fence, confirm and acknowledge steps only as human-only pitfalls (survey D4 wording); disagreeing sources stated both ways (D5); NFSv4 grace card in `kernel-log` (D7); log text decoded from source strings (D8); the sanitised corosync excerpt never arrived; fetch items still NOT APPROVED stay NOT APPROVED.
- Same shape as the neighbouring entries (Context, Options, Recommendation, Status).

## tools edits (`tools/_lib.py`, `tools/convert`): approved

- `_lib.py`: one line, `"ha-cluster"` appended to `TOPICS`. `convert`: one line, `"ha-cluster": ["live"]` in `ARTIFACT_BY_TOPIC`, the same default as `packages` and `time-dns-tls` in `9cb6ee4`. Nothing else changed; the `live` artifact value exists since ADR 0010.
- A grep for other files naming `time-dns-tls` found only skills, cards, logs, ADR 0011, `dev/topic-recheck.md`, `dev/skill-*.md`, `deck/eval` and `deck/index.jsonl`. None of them needs a topic row at this point (no `ha-cluster` card or question exists), and `9cb6ee4` changed none of them either.

## test (`tools/test_validate.py`): approved

- New `test_topic_ha_cluster_in_its_folder_passes` copies the style of the two precedent tests and asserts exit 0 and "0 errors".
- Scratch proof under `/tmp/opencode/E12-RV/` (a copy of `tools/` and `deck/`; `"ha-cluster"` removed from `TOPICS` in the copy only): `python3 -B tools/test_validate.py` fails, `FAIL: test_topic_ha_cluster_in_its_folder_passes`, with `ERROR deck/cards/ha-cluster/sample-ha-cluster-card.md: topic must equal the folder name and be one of [... 'time-dns-tls']`, 28 tests, `FAILED (failures=1)`, exit 1. The real tree passes (28 OK). The scratch copy is deleted.

## README.md and dev/card-spec.md: approved

- README: topic list reads "..., `packages`, `time-dns-tls` and `ha-cluster`"; one line, same pattern as `9cb6ee4`.
- card-spec: one row appended after `time-dns-tls` in the topic table, exact wording. No other line changed.

## dev/logs/E12-A.md and dev/logs/E12-B.md: approved

- Both start with an H1, end with one `STATUS: DONE` and one integer cost line, and their file lists agree with `git status` (nine paths changed or new before this log, no other file changed).

## Checks run (`PYTHONDONTWRITEBYTECODE=1`, `python3 -B`)

- `tools/validate.py`: exit 0, 168 cards, 16 skills, 0 errors, 150 warnings (existing).
- `tools/eval.py --fail-under 0.8`: exit 0, overall 0.98.
- Every `tools/test_*.py` (claimcheck, eval_export, fixtures, kgrep, kmsg, lane_brief, man, mkmanifest, skeleton, taskcommit, validate): exit 0.
- `git status --short`: only the nine named paths plus this log.

Result: approved, no fix. One item for the human: confirm the last two rejected-option names in ADR 0012.
STATUS: DONE
cost: in=60000 out=5000 (estimate)

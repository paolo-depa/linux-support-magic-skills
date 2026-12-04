# N1-D: apply the new network rewrite to the digest and the checklist

Task N1-D. Lane N1-D. Role editor, tier M. Files changed: `dev/digest.md`, `dev/orchestrator-checklist.md`, `dev/logs/N1-D.md`. The many other modified paths in `git status --short` belong to other lanes (N1-E1 and the deck/skill work), not to this task; `AGENTS.md` is not touched.

## Step 1: Place 7 and Place 8 applied

Checklist Place 7 (line 11): replaced `a network step or ...` with `a network step that the worker network rule forbids (`dev/worker-brief.md` section 1), or ...`.
- `grep -c "a network step that the worker network rule forbids" dev/orchestrator-checklist.md` -> 1.
- `grep -c "a network step or" dev/orchestrator-checklist.md` -> 0.

Digest Place 8:
- 8a line 12: the ask-first bullet now names `a network step the worker rule forbids` and `tools/fetch-sources --fetch`.
- 8b line 43: lane rule 9 now says `stores approved rows ... never a worker; storing is optional`.
- 8c line 44: lane rule 10 now says the survey reads sources directly, no inventory stage.
- 8d line 69: the fetch-sources tool bullet now says `stores approved rows`.
- 8e: added the network bullet at the end of section 4.
Checks: `grep -c "inventories local sources"` -> 0; `grep -c "^- Network, workers: read only"` -> 1; `grep -c "^10. The survey lane reads sources directly"` -> 1.

## Step 2: new section 9 appended

`## 9. Parallel lanes, commits and logs` with the four bullets on parallelism, one commit per task, push only on request, and the log shape.
Checks: `grep -c "^## 9. Parallel lanes, commits and logs"` -> 1; `(source: dev/backlog/PROTOCOL.md Parallelism)` -> 1; `(source: dev/backlog/PROTOCOL.md Commits)` -> 2; `(source: dev/worker-brief.md Output)` -> 1.

## Step 3: bare source names repaired

Every bare `PROTOCOL.md` and `EXECUTION.md` in `dev/digest.md` now carries the `dev/backlog/` prefix, in citations and elsewhere; no other word of any existing bullet changed.
Checks: `grep -o "[a-z/]*PROTOCOL.md" | grep -vc "^dev/backlog/PROTOCOL.md$"` -> 0; same form for `EXECUTION.md` -> 0.

## Step 4: checklist Read before planning replaced

The paragraph under `## Read before planning` is replaced with the wording from the task: start from `dev/digest.md` and `tools/state`, open a long page only when the task touches it, and keep the `AGENTS.md` read-first duty for a repository change.
Checks: `grep -c "^Read .dev/digest.md. and run .tools/state. first" dev/orchestrator-checklist.md` -> 1; no `a network step or` remains -> 0.

## Step 5: size cap

`tools/room --limit 3000 dev/digest.md` exits 0 with `2911` tokens, under the 3000 cap. No further edit was needed.

## Other checks

- `grep -E "^(- |[0-9]+\. )" dev/digest.md | grep -vc "(source: "` -> 0 (every bullet and numbered line has a source).
- `grep -c "/tmp" dev/digest.md` -> 0.
- `git diff --stat -- AGENTS.md` prints nothing.
- `tools/validate.py` -> `196 cards, 19 skills: 0 errors, 170 warnings` (pre-existing size warnings).

Result: digest and checklist updated as specified; digest 2911 tokens; validator 0 errors.
STATUS: DONE
cost: in=20000 out=2500 (estimate)

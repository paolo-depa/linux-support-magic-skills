# PI-1 workflow documents

- dev/backlog/templates/dispatch.md: new; the local-only, escalation and cleanup paragraphs verbatim in a fixed-text block, the fill-in fields, the prompt shape, a 13-line worked example, and the note that lane rules belong in the survey's lane table.
- dev/worker-brief.md: section 4 gains the validator-warning line, section 5 the 550-token writer target, section 6 the `tools/kgrep` line, section 7 the notes-in-log line; now 49 lines.
- dev/backlog/templates/writer.md: design step names the 550-token target, claims table names the exact `tools/kgrep` command with its per-tag result for kernel claims, new draft retrieval check step with `--out` under `/tmp/opencode/<LANE>/`, last step allows export only with `--out`.
- dev/backlog/templates/reviewer.md: per-card heading fixed as `## <card-id>: <verdict>`, `tools/kgrep` named for kernel claims, question-draft notes go in the log not in `q`.
- dev/backlog/templates/survey.md: claims table gains the column "Exact command and result per tag"; a claim marked `yes` must carry its command and result there.
- dev/backlog/PROTOCOL.md: `Worker prompts` names dispatch.md as the prompt source; `Cost log` now per epic and per tier, worker figures stay estimates.
- dev/decisions.md: item 11 status set to answered; new item 14 for the T193 two-pass review trial, answered.

Step 8: `python3 tools/export.py --out /tmp/opencode/pi1/index.jsonl` wrote 105 records, the first 5 lines of deck/eval/questions.jsonl scored recall@3=1.00 with exit 0 through `python3 tools/eval.py --chunks ... --questions ... --show-misses`, and `git status --short` showed no change to deck/index.jsonl. Every flag worked as written, so no document text needed fixing. `python3 tools/validate.py`: 0 errors (warnings are pre-existing card warnings).

STATUS: DONE
cost: in=56000 out=5200 (estimate)

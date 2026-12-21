# LC-1: first bounded live check (tools/levelc, fx-noise-daily-jobs)

## Run
- base URL read from: `~/.config/opencode/opencode.jsonc`, provider entry `l3llm`, field `settings.baseURL` (value not recorded here). The key variable name `L3LLM_API_KEY` is listed in the same entry's `env`; its value was not read or printed. Presence confirmed by name only.
- pre-run state: `git log --oneline -1` = `657d82c MR-2: record push fact (review log update)`; `tools/levelc --dry-run` exit 0, 21 fixtures.
- command: `L3LLM_BASE_URL=<from-config> python3 -B tools/levelc --only fx-noise-daily-jobs --timeout 60 --max-seconds 300`
- exit code: 0. Duration: 6.4 s for the single call (tool reports 6 s).
- the URL was passed inline for this invocation only; not written to any file.

## Result
- fixture fx-noise-daily-jobs, run 1: status ok, 6.4 s.
- facts 2/2 (1.00). Noise forbidden: 0 hit, 0 suspect. Cards named 1/2 (informational; cites `log-line-triage-by-context`).
- verdict line: `NOT JUDGED (subset)   (exit 0)`. Expected for a single-fixture subset; no MET/NOT MET verdict is issued.
- model/server line as stored: `levelc: model l3llm/default (server: default), endpoint l3ml.prg2.suse.org, deal expected, runs 1, seed 1, prompt levelc-p1`. Model returned: `default`. Nothing key-like in it; the host appears because the tool records `endpoint_host` by design.
- calls: 1 ok, 0 empty, 0 truncated, 0 error. complete=True, stop_reason=None, temperature 0.0, max_tokens 4096.
- regrade (`tools/levelc --regrade dev/logs/levelc-2026-12-21.json --out <scratch>`): exit 0. The regraded summary equals the written report summary (checked programmatically).
- review template (`tools/levelc --review-template dev/logs/levelc-2026-12-21.json`): exit 0, 0 entries (review list is "none"). Written to `dev/logs/levelc-2026-12-21.review.json` with `decisions: []`, `reader: ""`.
- reports written: `dev/logs/levelc-2026-12-21.md`, `dev/logs/levelc-2026-12-21.json`, `dev/logs/levelc-2026-12-21.review.json`.

## Judgment
- loader: pass. The `.json` report regrades with exit 0 and reproduces the summary. `--regrade` needs `--out` when the report already exists; the `.md` file is not accepted as input.
- fill step: workable mechanically, but not exercised at real size. This run produced 0 review entries, so only the empty-template path ran.
- defects: none that need redaction. Possible concern for the human: `endpoint_host` stores the bare host `l3ml.prg2.suse.org`. The full base URL with scheme `https://l3ml.prg2.suse.org` is not present in any report, and the key is absent. I did NOT redact the host; it is a designed field and not a secret. Flagged for a decision.
- security check: the key value is absent from every report file and from /tmp/opencode (checked programmatically, value not printed). The scheme-prefixed URL is absent.

## Security and cleanup
- no repo or /tmp/opencode file contains the key value or the scheme-prefixed URL.
- scratch removed: /tmp/opencode/lc1_* (regrade outputs, template text, timestamp file).
- kept as lane output: the three levelc-2026-12-21 files above. No __pycache__ created (-B throughout).
- pre-existing uncommitted changes in the working tree (for example tools/levelc, deck/eval/logs/README.md, dev/decisions.md) were not touched by this lane.

STATUS: DONE
cost: in=2500 out=200 (estimate)

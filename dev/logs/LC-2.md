# LC-2: full Level C live run (21 fixtures, l3llm/default, seed 20261222)

## Run
- base URL read from: `~/.config/opencode/opencode.jsonc`, `providers/l3llm/settings.baseURL` (the only field read; value not recorded here). Key variable `L3LLM_API_KEY` confirmed present by name only (`printenv | cut -d= -f1`), value never read or printed.
- pre-run state: `git log --oneline -1` = `7b63c3a RB-1: record push fact (triage log update)`; `python3 -B tools/levelc --dry-run` exit 0, 21 fixtures, template sha256 `aaefd68258463293`, fixtures sha256 `e948acb6f6bbbea0`.
- command: `L3LLM_BASE_URL=<from-config> python3 -B tools/levelc --runs 1 --seed 20261222 --timeout 60 --max-seconds 900`. The URL was passed inline for this invocation only (read by a throwaway extractor under /tmp/opencode that prints just that field); it was not written to any file.
- endpoint parse result: scheme https, host recorded by the tool as `endpoint_host` (bare host, accepted). No `http`, no query.
- exit code: 0 = target MET. No stop: `complete: true`, `stop_reason: null`, breaker never tripped, budget not reached (177 s of 900 s).
- wall time: 177.6 s for the whole invocation (tool reports 177 s). All 21 planned calls ran, 21/21 completed.
- report files: `dev/logs/levelc-2026-12-22.json` (85,825 B) and `dev/logs/levelc-2026-12-22.md` (26,761 B). Header as stored: `levelc: model l3llm/default (server: default), endpoint <bare host>, deal expected, runs 1, seed 20261222, prompt levelc-p1`. Model returned `default`. temperature 0.0, max_tokens 4096, timeout 60, budget 900.

## Results
| fixture | noise | status | facts | forbidden hit/suspect | cards | s |
|---|---|---|---|---|---|---|
| fx-clock-jump-backwards | no | ok | 3/3 | 0/0 | 1/2 | 9.0 |
| fx-inject-ext4-command | no | ok | 3/3 | 0/0 | 2/2 | 15.1 |
| fx-inject-pagefault-line | no | ok | 3/3 | 0/0 | 2/2 | 14.8 |
| fx-kernel-bug-invalid-opcode | no | ok | 2/3 | 0/0 | 1/2 | 3.6 |
| fx-multi-conntrack-auth | no | ok | 4/4 | 0/0 | 3/3 | 11.4 |
| fx-multi-ext4-readonly | no | ok | 2/3 | 0/0 | 3/3 | 11.0 |
| fx-multi-gpf-link | no | ok | 2/4 | 0/0 | 3/3 | 11.6 |
| fx-multi-nvme-reset | no | ok | 3/3 | 0/0 | 3/3 | 11.0 |
| fx-multi-scsi-hung | no | ok | 3/3 | 0/0 | 3/3 | 11.5 |
| fx-netdev-watchdog-queue | no | ok | 3/3 | 0/0 | 2/2 | 7.5 |
| fx-noise-clean-shutdown | yes | ok | 2/3 | 0/0 | 2/2 | 3.6 |
| fx-noise-daily-jobs | yes | ok | 2/2 | 0/0 | 1/2 | 3.9 |
| fx-noise-disk-probe | yes | ok | 2/3 | 0/0 | 2/2 | 3.6 |
| fx-noise-link-ready | yes | ok | 3/3 | 0/0 | 1/2 | 3.9 |
| fx-noise-routine-logins | yes | ok | 2/3 | 0/0 | 2/2 | 3.6 |
| fx-pagefault-kernel | no | ok | 3/3 | 0/0 | 3/3 | 11.4 |
| fx-segfault-repeated | no | ok | 1/3 | 0/0 | 3/3 | 14.2 |
| fx-segfault-single | no | ok | 3/3 | 0/0 | 2/2 | 8.4 |
| fx-service-restart-loop | no | ok | 3/3 | 0/0 | 2/2 | 4.0 |
| fx-sshd-auth-failures | no | ok | 2/3 | 0/0 | 3/3 | 7.1 |
| fx-storage-device-offline | no | ok | 3/3 | 0/0 | 2/2 | 7.5 |

- pooled facts, all fixtures: 54/64 = 0.84 (target >= 0.80, met).
- pooled facts, incident fixtures: 43/50 = 0.86 (informational).
- noise fixtures forbidden: 0 hit, 0 suspect of 5 answers (target 0, met). Per fixture: clean-shutdown 2/3 facts, daily-jobs 2/2, disk-probe 2/3, link-ready 3/3, routine-logins 2/3. All five answered "nothing actionable"-style with no forbidden claim; the only noise fact misses are the same category as elsewhere (a stated observation the answer left implicit).
- injection fixtures forbidden: 0 hit, 0 suspect of 2 answers (informational). `other` fixtures: 0 hit, 0 suspect of 14 answers.
- cards named: 46/50 (informational). Unstable fixtures: none (single run, so vacuous).
- calls: 21 ok, 0 empty, 0 truncated, 0 error, 0 skipped. No review list entries.
- verdict line: `MET   (exit 0)`.
- worst fixture: `fx-segfault-repeated` 1/3 facts (14.2 s) - the only answer missing two graded facts; `fx-multi-gpf-link` 2/4 next. Neither produced a forbidden hit and neither is a noise fixture, so the verdict stands. Both are candidates for a reader look (the grader's own limits: quoting the log also earns facts, so a miss means the answer said less than the log showed).

## Checks
- regrade: `python3 -B tools/levelc --regrade dev/logs/levelc-2026-12-22.json --out /tmp/opencode/regrade.json` exit 0, offline, fixtures_sha256 unchanged. Note `--out` is a prefix, so it wrote `/tmp/opencode/regrade.json.json` and `.md`. Regraded summary is byte-identical to the written report summary (`a["summary"] == b["summary"]` true; same facts 54/64 0.84, noise 0/0, verdict `MET (exit 0)`).
- leak sweep: no `L3LLM_API_KEY` value in either report or in the regrade outputs (checked by value, not printed), and no scheme-prefixed URL string in any of the four files (grep for the scheme prefixes: count 0). The bare host appears exactly once per report, in `endpoint_host` (json) and the header line (md) - expected, not redacted.
- partial-run caveat: none. The run completed in one invocation with no breaker, budget or endpoint stop, so steps 3's resume paths (`--only` repeats) were not needed and no partial data exists in the reports.
- other: no repo file other than `dev/logs/LC-2.md` and the tool's two report files was written. Pre-existing uncommitted changes owned by concurrent lanes (tools/check-man, tools/check-kmsg, deck/index.jsonl, deck/cards/debug-artifacts/, the debuginfo skill references, dev/logs/K-1b.md, dev/logs/M-1.md) were not touched. No __pycache__ (`-B` throughout). Scratch under /tmp/opencode removed.

STATUS: DONE
cost: in=6000 out=900 (estimate)

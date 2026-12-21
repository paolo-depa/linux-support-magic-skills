# LB-2: fresh review of LB1 (levelc in-call bounds + redaction)

## Verdict

`fixed` - the LB1 fix meets all three L-3 observations; one sibling leak of observation c (`finish_reason`, a server string stored unredacted) was found and fixed with a test; two LB1 remainder statements are corrected below. No design-level drift.

## Checks

Stub servers on 127.0.0.1 (ports in the 91xx range, deleted afterwards), no model call, fake key `sk-FAKEKEY123`. The CLI floor for `--timeout` is 10 s, so each case ran twice: through the CLI at `--timeout 10`, and in-process through `ModelClient.chat` at 2 s.

1. Deadline (observation a), actual vs expected:
   - (a) accept + drip header fragments every 0.5 s for 120 s: in-process 2.00 s vs 2; CLI two calls of 10.001 s vs 10, `error: timeout`, run continued to the 2nd fixture, exit 3 (incomplete), wall 20.16 s vs 20. Before the fix the drip kept resetting the per-read socket wait.
   - (b) accept, read the request, send nothing: 2.00 s vs 2; CLI 10.001 + 10.001 s, `timeout`, wall 20.15 s. Variant "headers complete with Content-Length 1000, then nothing": 2.00 s; CLI 10.001 s x2, wall 20.15 s.
   - (c) sleep mid-body (100 of 5000 bytes sent, then sleep): 2.00 s; CLI 10.001 s x2, wall 20.15 s.
   - Breaker: with all 21 fixtures against the drip server, 3 timeouts at 10 s each, then `stop_reason: breaker`, 18 `skipped`, exit 3, the process exited at 30.13 s (3 x 10 + 0.13), so no thread or socket held it open. The timeouts count toward the breaker; the run continued between them.
2. Budget (observation b):
   - Mid-call trip, `--timeout 10 --max-seconds 4`, header-only server: call cut at 4.001 s, `error: budget` with detail "run budget (--max-seconds) ran out during the call", 20 skipped (`budget`), `stop_reason: budget`, `complete: false`, `NOT JUDGED (incomplete)`, exit 3, wall 4.13 s.
   - Not re-added per call: server answers OK after 3 s, `--timeout 10 --max-seconds 7`: calls took 3.003 s, 3.002 s, then the third was cut at 0.996 s (limit = 7 - 6.005), `error: budget`, wall 7.13 s (a fresh budget per call would have given 10 s on the third). `execute` recomputes `left = max_seconds - elapsed` before each call and passes `min(timeout, left)`; the relabel to `budget` applies only when `limit < settings.timeout`.
3. Thread hygiene:
   - Per-call objects: each `chat` builds a new `_Exchange` (lock, sock, flags, raw, error) and a new connection; `ModelClient` itself holds only endpoint and key, read-only. A lingering worker writes only to its own `_Exchange`, which the caller has already abandoned, so it cannot touch the next call's state. Shown: a patched resolver sleeping 6 s on the first lookup only: call 1 returned `timeout` with one `levelc-call` thread still alive; call 2 (valid answer, 3 s) succeeded normally while it lingered; no thread left at t = 7 s.
   - Sockets: after the shutdown path no `levelc-call` thread survives (checked 1.5 s after return in all four stub cases); the daemon flag means a thread stuck in a resolver never holds the process open (the breaker run exited at 30.13 s).
   - The remainder is real (DNS has no socket to shut down) and bounded, but LB1's wording needs two corrections: (i) the call does not return "at `--timeout`" in that case; `_expire` joins the worker for `CALL_GRACE`, so a worker stuck in DNS makes the call return at timeout + 1.0 s (measured 3.00 s for a 2 s timeout); the same 1 s can overrun `--max-seconds` once. Accepted: bounded, small against 120 s and 1800 s defaults. (ii) A lingering worker is bounded by the resolver, not by `min(30, timeout)`: that socket cap bounds `connect()` and TLS reads, but `getaddrinfo` is not governed by it. A backlog-full listener (connect hangs) returned `timeout` at 2.00 s with no thread left, because the socket timeout equals the call timeout when it is at most 30 s. A late resolver return then makes the worker connect, see the expired flag and close; it sends no request and no key.
4. Redaction (observation c): stub returning the key in `model`, in a `usage` key, a `usage` value and a nested list: `grep` for the key gives 0 hits in stdout, stderr, `report.json`, `report.md`; JSON shows `"m-<redacted>-x"`, `"<redacted>": "v <redacted>"`, `["<redacted>"]`; the md header and the stdout summary show `server: m-<redacted>-x`. `redact_value` is built on the existing `redact` (one implementation, same replacement text, same function the error detail and answer content use); no second helper.
   - Gap found and fixed: `finish_reason` is also a server string stored raw (`res["finish_reason"] = reply.finish_reason`); a sentinel in it reached `report.json` (new test failed before the fix).
   - `--regrade` remainder: the stored `model`/`usage`/`finish_reason` of an older report are copied as they are. Judged acceptable as logged: a re-redaction needs the key, which `--regrade` deliberately never reads; no live run has happened yet (live check still deferred, no `dev/logs/levelc-*` report exists), so no pre-fix report with real values exists. Not worth a code path to print a notice; the logged remainder stands. The 1 MiB body cap as the only bound on `usage` is also acceptable (the report carries it as-is, bounded).
5. Tests: LB1's 5 new tests cover a (drip test; existing hung-server test unchanged), b (end-to-end budget, limit = min(timeout, remaining), relabel only below the full timeout) and c (model/usage in json and md). The diff of `tools/test_levelc.py` has no removed lines, so no existing test was weakened. After my added test the file has 57 tests, all OK.
6. Lines run (after my fix):
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1232 tests in 58.203s` / `OK` (LB1 recorded 1219; the extra tests belong to other lanes plus my 1; I did not touch them).
   - `python3 -B tools/levelc --dry-run`: exit 0, 21 `] prompt` lines.
   - `env -u L3LLM_BASE_URL python3 -B tools/levelc`: exit 2, one line (`levelc: L3LLM_BASE_URL is not set; ...`).
   - `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
7. Scope: LB-lane files are `tools/levelc`, `tools/test_levelc.py`, `dev/logs/LB-1.md` (+ this log). `git status` also shows P-lane (`tools/check-kmsg`, `tools/test_kmsg.py`, `dev/logs/P-1.md`) and other lanes' files (`dev/skill-map.md`, `skills/user-core-analysis/SKILL.md`, `tools/check-man`, `tools/man-check/packages.txt`, `dev/logs/MR-1.md`, `tools/test_check_man_subhelp.py`); none touched by me. (I briefly wrote a scratch copy of the old tool into `tools/` for a baseline and removed it at once; `git status` shows no trace.)

## Fixes applied

1. `tools/levelc` line 624 (`call_model`):
   - Before: `res["finish_reason"] = reply.finish_reason`
   - After: `res["finish_reason"] = redact_value(reply.finish_reason, settings.key)`
   - Test: `tools/test_levelc.py`, new `test_finish_reason_is_redacted_in_json_and_md` (failed before, passes after).
   - Re-run: `python3 -B tools/test_levelc.py` gave `Ran 57 tests` / `OK`; full suite, dry run, exit-2 run and validate as listed in check 6.

## Observations (not defects)

- The LB-1 text "the call still returns at `--timeout`" and "bounded by `min(30, timeout)`" for the DNS case should read "returns at timeout + `CALL_GRACE` (1 s)" and "bounded by the resolver". The log is not edited (it is LB1's record); this log is the correction.
- A hostile TLS handshake stays bounded by the socket timeout (no socket to shut down yet); not tested here (no TLS stub).

STATUS: DONE
cost: in=95000 out=11000 (estimate)

- Push done 2026-12-21 at the human's request: e0e866d..46d6644  main -> main.

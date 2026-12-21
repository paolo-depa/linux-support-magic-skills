# LB-1: levelc in-call bounds + model/usage redaction (L-3 observations)

Scope: `tools/levelc`, `tools/test_levelc.py`, this log. No live model call (stub on 127.0.0.1 only), no git write. The fix was approved by the human.

## Changes

(a) Per-call deadline is now a hard wall deadline (L-3 observation a).
- Mechanism: `ModelClient.chat` runs the exchange (connect, request, read) in a worker thread named `levelc-call` (daemon). The caller joins it for `--timeout`. On expiry the caller, under a lock, marks the exchange expired and calls `shutdown(SHUT_RDWR)` on the socket if one exists. That wakes a read blocked on a server that drips headers or holds the connection. The caller then joins the worker for `CALL_GRACE` (1 s) and raises `ModelError("timeout")`.
- The worker checks the expired flag right after connect, under the same lock, so a socket created after expiry is not used. It closes its connection in `finally`, under the lock.
- Recorded as before: result `error: timeout`, counts toward the breaker, run continues. The existing 8 KiB chunk deadline check stays.
- Remainder (not fixable in this structure): DNS (`getaddrinfo`) and the connect phase have no socket to shut down. The call still returns at `--timeout` and the run continues, but the worker thread lingers until that blocking call returns, bounded by the resolver and by `min(30, timeout)`. It then sees the expired flag and closes. Stray threads are therefore bounded in time, not zero.
- Stop reason: none (this is a call result, not a run stop).
- Tests added: `test_drip_headers_are_interrupted_at_the_timeout_not_at_the_socket_wait` (stub mode `drip` sends a status line and one header fragment every 0.2 s for about 10 s; timeout 1 s; asserts `timeout` in under 3 s and that no `levelc-call` thread survives 3 s). Before the fix this path waited for the server (about 10 s, then `unreachable`). Existing `test_client_hung_server_returns_timeout_within_deadline_plus_one_socket_wait` still passes unchanged.

(b) `--max-seconds` bounds an in-flight call (L-3 observation b).
- Mechanism: `execute` computes the remaining budget (`max_seconds - elapsed`) before each call and passes `limit = min(timeout, remaining)` to `call_model` (new optional parameter; default `settings.timeout`). The client therefore interrupts the call at the budget with the same mechanism as (a).
- A timeout that happens while `limit < timeout` is relabelled from `timeout` to `budget` in `call_model`, with detail "run budget (--max-seconds) ran out during the call".
- Stop reason: `budget`, the existing convention (`report.stop_reason`). The in-flight call is recorded as `error: budget` and does not count toward the breaker. Remaining calls are `skipped` with reason `budget`. Exit 3, `complete: false`, verdict `NOT JUDGED (incomplete)`.
- Tests added: `test_run_budget_trips_mid_call_and_stops_the_run_with_stop_reason_budget` (end to end, stub in drip mode, `--timeout 10 --max-seconds 2`; asserts exit 3, stop_reason `budget`, first result `error: budget`, 20 skipped, one request sent, under 5 s); `test_call_limit_is_the_smaller_of_timeout_and_remaining_budget` (the limits passed to the client are 25, 15, 5 for a 25 s budget with 10 s calls); `test_timeout_during_a_budget_limited_call_is_recorded_as_budget` (a `timeout` at a limit below the per-call timeout becomes `budget`; at the full timeout it stays `timeout`).
- Existing `test_run_budget_skips_remaining_calls` (fake clock) passes unchanged.

(c) Server-reported `model` and `usage` are redacted (L-3 observation c).
- Mechanism: `call_model` applies the new `redact_value` (the existing `redact` rule, applied to every string in a JSON-like value, keys included) to `reply.model` and `reply.usage` before storing them. The fields stay present in the JSON; their values carry `<redacted>` where the key appeared. Both report files and the stdout header are built from these stored values, so every output is covered.
- Remainder: `--regrade` re-reads stored results without a key, so it cannot redact anything new; a report written before this fix keeps its stored `model`/`usage` as they were. The `usage` object is not separately size-capped (the 1 MiB body cap is the only bound).
- Test added: `test_model_and_usage_are_redacted_in_json_and_md` (fake client returns a model name and usage with the sentinel key in a value and a key; asserts the sentinel is absent from stdout, stderr, `report.json` and `report.md`, and that the redacted forms are present).

Existing tests updated: none. No existing test encoded the old 30 s behaviour. Before: 51 levelc tests, OK (L-3). After: the same 51 unchanged plus 5 new, 56 tests, OK.

## Checks

- `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/test_levelc.py`: `Ran 56 tests in 4.554s` / `OK`.
- Full suite `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py" 2>&1 | tail -3`: `Ran 1219 tests in 57.647s` / `OK`. (L-3 recorded 1208; the 6 extra tests beyond the +5 from this lane come from other test files changed since L-3, not from this change.)
- `python3 -B tools/levelc --dry-run`: exit 0, 21 `] prompt` lines, `planned calls: 21 (1 run(s) x 21 fixtures)`.
- `env -u L3LLM_BASE_URL python3 -B tools/levelc`: exit 2, one line: `levelc: L3LLM_BASE_URL is not set; a run needs the model endpoint (use --dry-run to build the prompts without it)`.
- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- Leftovers: no `__pycache__` or scratch files created by this lane. `tools/check-kmsg` and `tools/test_kmsg.py` show as modified in `git status`; they are not this lane's work and were not touched.

STATUS: DONE
cost: in=60000 out=9000 (estimate)

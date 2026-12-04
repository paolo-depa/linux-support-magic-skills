# L0-C — tools/state deck counts

Files changed (all new):
- `tools/state` — read-only counter, five lines, `--repo DIR`.
- `tools/test_state.py` — six unittest cases.
- `dev/logs/L0-C.md` — this log.

## Edits and checks

| Edit | Check |
| - | - |
| `tools/state` added, executable, header/docstring/argparse/exit codes modeled on `tools/ledger` | `python3 tools/state` prints the five lines, exit 0; `stat -c %A` shows `-rwxr-xr-x` |
| `tools/state` counts cards, topics, questions, skills and test files as the spec defines | `tools/test_state.py` case 1 compares the exact five lines on a temporary repository |
| `tools/state` exits 2 with one stderr line when the repository or a counted path is missing | cases 2 and 3, one stderr line and no traceback |
| no bytecode from a copied tool with `PYTHONDONTWRITEBYTECODE` unset | case 4: no `__pycache__` under the temporary repository |
| read-only, executable | case 5: file snapshot unchanged, `os.access(TOOL, os.X_OK)` |
| real repository still prints five lines | case 6, live `test-files` count equal to `tools/test_*.py` |

## Real repository: tool against find and wc

| Count | `tools/state` | Independent count |
| - | - | - |
| cards | 196 | `find deck/cards -mindepth 2 -maxdepth 2 -name '*.md' -type f`, then `wc -l` = 196 |
| topics | 13 | one `find` per `deck/cards/*/` with at least one `.md` = 13 |
| questions | 349 | `grep -c '[^[:space:]]' deck/eval/questions.jsonl` = 349 (file has 349 lines) |
| skills | 19 | folders `skills/*/` holding `SKILL.md` = 19 |
| test-files | 21 | `find tools -maxdepth 1 -name 'test_*.py' -type f`, then `wc -l` = 21 |

`test-files` is 21, not 19, because other lanes added `tools/test_room.py` and another test file while this task ran. The count is live, as the acceptance asks.

## Verification

- `python3 tools/test_state.py` — 6 tests, OK (run twice).
- `python3 tools/validate.py` — 196 cards, 19 skills: 0 errors, 171 warnings (all existing).
- `git status --short` — my paths are only `tools/state`, `tools/test_state.py`, `dev/logs/L0-C.md`. Other changed paths belong to other lanes: `dev/backlog/EXECUTION.md`, `dev/backlog/templates/writer.md`, `dev/orchestrator-checklist.md`, `dev/logs/L0-B.md`, `dev/logs/L0-D.md`, `dev/logs/L0-E.md`, `dev/logs/L0-V.md`, `tools/room`, `tools/test_room.py`.

No temporary files left: every test case used `tempfile.TemporaryDirectory`, removed on cleanup; no file was deleted.

Result: `tools/state` and `tools/test_state.py` are done; tests and validator pass.

STATUS: DONE
cost: in=60000 out=6000 (estimate)

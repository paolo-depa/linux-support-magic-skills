# N5-P: check-man env -u parse fix (decision entry 8)

Files changed: tools/check-man, tools/test_check_man_parse.py (this log: dev/logs/N5-P.md).

## Bug

Old parser loop skipped every word after `env` that looked like a flag, so `env -u DEBUGINFOD_URLS readelf -h` stopped at `DEBUGINFOD_URLS` and classified it as the tool. The real card row then reported `tool-missing` under a bogus tool name.

## Fix

The `env` option loop now remembers the option word and consumes the following argument word for `-u`/`--unset`, `-C`/`--chdir` and `-S`/`--split-string`, bounds-checked, following the `sudo` block pattern.

## Tests

New `tools/test_check_man_parse.py` (unittest, loads check-man via SourceFileLoader, no network):
- `env -u DEBUGINFOD_URLS readelf -h` -> tool `readelf`, flags `["-h"]`.
- `env -i readelf -h` -> tool `readelf`.
- `env DEBUGINFOD_URLS= readelf -h` -> tool `readelf` (assignment regression guard).
- `sudo -u root readelf -h` -> tool `readelf` (sudo block regression guard).

Run with `python3 -B -m unittest tools.test_check_man_parse tools.test_check_man_out tools.test_man`:

    Ran 18 tests in 0.205s

    OK

## Affected rows

    deck/cards/debug-artifacts/debuginfod-urls-make-analysis-tools-contact-servers.md:37:| all | `env -u DEBUGINFOD_URLS readelf --debug-dump=info <BIN>` | unverified |

Only that one row uses `env -u`; no card file was edited.

Result: parse fix in, tests green.
STATUS: DONE
cost: in=7000 out=1200 (estimate)

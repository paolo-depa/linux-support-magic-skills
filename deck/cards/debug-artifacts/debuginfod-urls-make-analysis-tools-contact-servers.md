---
id: debuginfod-urls-make-analysis-tools-contact-servers
title: With DEBUGINFOD_URLS set, gdb and readelf may contact servers on their own
topic: debug-artifacts
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [gdb, readelf, eu-unstrip]
artifacts: [binary, core, debuginfo]
symptoms: [gdb asks about debuginfod, readelf is slow on a stripped file, is my core sent to a server]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# With DEBUGINFOD_URLS set, gdb and readelf may contact servers on their own

## Summary
With `$DEBUGINFOD_URLS` set, opening a customer core or binary can send its build-ids to a debuginfod server before you asked for a download. Check the variable first and switch the clients off when the data must stay on the host.

## Details
- Evidence: gdb 17.2, readelf 2.47 and elfutils 0.196 docs and runs on one openSUSE Tumbleweed host; no server was contacted. Other families: not checked.
- `<BIN>` is the binary, `<CORE>` the core file.
- debuginfod-find(1): a profile script may set `$DEBUGINFOD_URLS` from `/etc/debuginfod/*.urls`; this host's login shell had it set.
- gdb.info: gdb queries servers by build-id for missing debug files, only if built with libdebuginfod. Its default for `set debuginfod enabled` is `ask` interactively and `off` non-interactively; a `-batch` run here printed `ask`. `off` stops queries.
- readelf(1): a build with debuginfod support also contacts the servers when following debug links under `--debug-dump`, unless `do-not-use-debuginfod`. This host's readelf lacks the option (it warned `Unrecognized debug option`). Alma 10 help lists it; Debian 13 and SLE BCI 15.6 help do not, their man pages do.
- elfutils NEWS 0.178: libdwfl tries debuginfod as fallback. `eu-unstrip` was not tested against a server.
- if `echo "$DEBUGINFOD_URLS"` prints a URL -> assume gdb, readelf and elfutils tools may send build-ids.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `echo "$DEBUGINFOD_URLS"` | unverified |
| all | `gdb -nx -batch -iex "set debuginfod enabled off" -ex "info sharedlibrary" <BIN> <CORE>` | unverified |
| all | `env -u DEBUGINFOD_URLS readelf --debug-dump=info <BIN>` | unverified |

## Related
- debuginfod-lookup-by-build-id: the deliberate lookup
- dwarf-sections-and-split-debug-files: what a debug link is

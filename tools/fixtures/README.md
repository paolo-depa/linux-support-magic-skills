# Fixture kit

Small C programs and the cores they produce, for card writers and reviewers
who would otherwise rebuild the same test binaries by hand. `build.py` embeds
every source, so the kit needs only gcc, gdb and objcopy.

Output goes to `dev/cache/fixtures/` (git-ignored) and nowhere else. A crash
program is only run under `gdb`; the subprocess always has `RLIMIT_CORE` set to
zero, and no `core_pattern`, `ulimit` or other system setting is touched.

Artifacts are evidence for THIS host and toolchain only, never for a RHEL,
SLES or Debian family. `MANIFEST.txt` records the build command and the gcc,
gdb and objcopy versions used.

## Commands

| Command | Does |
| - | - |
| `python3 tools/fixtures/build.py` | build every artifact that is missing |
| `python3 tools/fixtures/build.py --list` | show present, missing and the reason |
| `python3 tools/fixtures/build.py --clean` | delete only `dev/cache/fixtures/` contents |
| `python3 tools/fixtures/build.py --path NAME` | print the path of one artifact |
| `python3 tools/fixtures/build.py --group GROUP` | build one group (used by tests) |
| `python3 tools/fixtures/build.py --out DIR` | write under DIR instead (tests) |

A group is skipped, naming the tool, when gcc, gdb or objcopy is absent.

## Groups and names

- `plain`: `plain-nopie`, `plain-nopie-g`, `plain-pie`, `plain-pie-g` and a
  `.stripped` copy of each.
- `shared`: `libfixture.so` and `needs-lib`, which needs it at run time.
- `crash`: `crash-null-write`, `crash-bad-call`, `crash-ud2`, `crash-kill`,
  `crash-double-free`, `crash-invalid-free`, `crash-heap-overflow`.
- `cores`: `<crash-name>.core` for each crash program, made with gdb
  `generate-core-file` after the fault.
- `debuglink`: `plain-nopie-g.debug` (via `objcopy --only-keep-debug`) and
  `plain-nopie-g.debuglink` (a stripped copy with `--add-gnu-debuglink`).

Each crash binary does nothing at start but its fault.

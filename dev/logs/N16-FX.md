# N16-FX: N16 fix of the specimen C sources (asm spacing, read declaration)

Worker: lane N16-FX, tier M. Fixes the two defects of dev/logs/N16-R.md and
re-verifies; no other change. No network, no VM, no run of any specimen or card
command, no commit.

Files changed:
- dev/lab/scenarios/process-core/siginfo-si-code-names-and-values.toml
- dev/lab/scenarios/binary-analysis/faulting-instruction-to-fault-address.toml
- dev/lab/scenarios/process-core/x86-fault-to-signal-and-si-code.toml
- dev/lab/scenarios/binary-analysis/x86-64-syscall-registers-at-a-crash.toml
- dev/logs/N16-FX.md (this log)

## Fix 1 - the `__asm__` spacing (6 pre blocks, 3 files)

Old (hlt block, identical in the three files):
`"printf 'int main(void){__asm__volatile(\"hlt\");return 0;}' > /tmp/hlt.c",`
New:
`"printf 'int main(void){__asm__ volatile(\"hlt\");return 0;}' > /tmp/hlt.c",`

Old (int3 block, identical in the three files):
`"printf 'int main(void){__asm__volatile(\"int3\");return 0;}' > /tmp/int3.c",`
New:
`"printf 'int main(void){__asm__ volatile(\"int3\");return 0;}' > /tmp/int3.c",`

Locations (2 blocks per file, `__asm__volatile(` -> `__asm__ volatile(`, one
identifier -> function-like asm statement with a space):
- dev/lab/scenarios/process-core/siginfo-si-code-names-and-values.toml, hlt row 2 (line 75) and int3 row 4 (line 118)
- dev/lab/scenarios/binary-analysis/faulting-instruction-to-fault-address.toml, hlt row 2 (line 74) and int3 row 3 (line 94)
- dev/lab/scenarios/process-core/x86-fault-to-signal-and-si-code.toml, hlt row 1 (line 56) and int3 row 3 (line 96)

The non-canonical specimen (`register ... __asm__("rax")`) is untouched, and no
`__asm__volatile` remains in any scenario file.

## Fix 2 - the undeclared `read` (2 pre blocks, 1 file)

File: dev/lab/scenarios/binary-analysis/x86-64-syscall-registers-at-a-crash.toml

Old (rows 1 and 2, both pre blocks, lines 60 and 83):
`"printf 'int main(void){char c;int r=read(0,&c,1);return r;}' > /tmp/block.c",`
New (identical in both rows):
`"printf 'long read(int,void*,unsigned long);int main(void){char c;int r=read(0,&c,1);return r;}' > /tmp/block.c",`

Header comment, old (row 1 comment, lines 43-44):
```
# core. The C has no header include and relies on the implicit `read`
# declaration on purpose, so the build needs no glibc-devel. The trailing `;
```
New:
```
# core. The C has no header include and declares `read` itself, so the build
# needs no glibc-devel. The trailing `;
```
Row 2 comment, old (lines 68-69): `# sets for the call number. The build is the same implicit-declaration specimen` / `# as in row 1.`
New: `# sets for the call number. The build is the same self-declaring specimen` / `# as in row 1.`

The header note that glibc-devel is absent and that the header row is deferred
to the exploration run is unchanged, and the source still has no include, so
the build still needs no glibc-devel.

## Verification

1. tomllib parse of the four touched files: ok, rows 4, 3, 4, 3.
2. Offline loader and matcher (`tools/lab` via SourceFileLoader, bytecode off,
   `load_scenario` / `scenario_card` / `match_rows`): no error, every row
   matched: siginfo 4/4, faulting-instruction 3/3, x86-fault 4/4, syscall 3/3 =
   14 of 14. The command cells did not change.
3. Cross-file copies: `uniq -c` on the hlt line across the three files shows 3
   identical copies; the same for the int3 line; `diff` of copy 1 against copy
   2 and against copy 3 is empty for both blocks ("identical"). Bodies:
   `int main(void){__asm__ volatile("hlt");return 0;}` and
   `int main(void){__asm__ volatile("int3");return 0;}`.
4. Compile test of all seven specimen sources, workstation `gcc (SUSE Linux)
   16.2.1 20261106`, each source extracted from the printf of its pre, written
   to /tmp/opencode/n16fx/<name>.c, compiled with the flags of that pre, then
   the directory deleted. Exit codes:
   - /tmp/crash.c, `-g -O0`: 0
   - /tmp/pie.c, `-g -O0 -fPIE -pie`: 0
   - /tmp/hlt.c, `-g -O0`: 0
   - /tmp/noncanon.c, `-g -O0`: 0
   - /tmp/int3.c, `-g -O0`: 0
   - /tmp/nullctl.c, `-g -O0`: 0
   - /tmp/block.c, `-g -O0`: 0
   7 of 7 compiled, no warning printed. Nothing was run.
   Method note: the crash.c pre passes `\n` to shell `printf` as part of its
   format string, so the written file ends with a newline; the extraction applies
   that printf escape (`\n` -> newline) before compiling.
5. `git status --short`: the four scenario files are still untracked (they are
   new in batch N16), dev/lab/sources.txt stays modified from the batch (not by
   this lane), and this log is the only new path. No file outside the
   may-change set was touched; no __pycache__ was written (bytecode off, no new
   .pyc in tools/__pycache__).

STATUS: DONE
cost: in=30000 out=3500 (estimate)

# N18-FX: N18 review fixes (three defects of N18-R)

Files changed: dev/lab/scenarios/binary-analysis/elf-headers-and-notes-with-readelf.toml,
dev/lab/scenarios/process-core/x86-fault-to-signal-and-si-code.toml, tools/lab, dev/lab.md

## Fixes

### Defect 1: elf-headers header comment false for the twin row

File: dev/lab/scenarios/binary-analysis/elf-headers-and-notes-with-readelf.toml, header lines 2-5.

Before:

```
# (PIE specimen). Every row is a VM row: `pre` sets core_pattern to a plain file
# and core_uses_pid to 0, then crashes an own specimen, so the guest kernel
# writes the core, the fixture is `natural` and the read-only card keeps
# changes_state = false. Every row carries the anchored positive check(s) of
# N18-H (the spec in dev/logs/N18-H.md).
```

After (the sentence N18-R defect 1 proposes, verbatim, rewrapped to the file's comment width; the following expectation sentences are rewrapped to fit, wording unchanged):

```
# (PIE specimen). Every row is a VM row with fixture `natural`, and the
# read-only card keeps changes_state = false. In rows 1 to 4 `pre` sets
# core_pattern to a plain file and core_uses_pid to 0, then crashes an own
# specimen, so the guest kernel writes the core; row 5 (the non-PIE twin) only
# builds a plain binary and never runs it. Every row carries the anchored
# positive check(s) of N18-H (the spec in dev/logs/N18-H.md). Expected
# observations: S1 header Type CORE and notes NT_PRSTATUS/NT_SIGINFO/NT_FILE
# with a Page size field; S2 Type DYN (label recorded, not asserted: binutils)
# and first LOAD VirtAddr 0; the S2 non-PIE twin (a plain binary, built but not
# run) Type EXEC.
```

### Defect 2: x86-fault row-2 comment stale about `<ADDR>`

File: dev/lab/scenarios/process-core/x86-fault-to-signal-and-si-code.toml, comment above row 2.

Before:

```
# a named register (rax) so a later check can read <ADDR> from a static place.
```

After (N18-R's proposed rationale, verbatim):

```
# a named register (rax) so the register holding the pointer is static (the
# companion scenario faulting-instruction-to-fault-address reads it); the check
# here reads si_addr, which is 0.
```

The `Expected observation` line below it is unchanged.

### Defect 3: run-index wording for claims

File: dev/lab.md line 165 (section 6, Run id).

Before: "the 1-based position of the scenario row (newline-joined; 0 for a run that is no scenario row, such as `collect` or a hand record)"

After: "the 1-based position of the scenario row, or of the claim's step for a claim (newline-joined; 0 for a run that is no scenario step at all, such as `collect` or a hand record)"

File: tools/lab, `make_run_id` docstring (1017-1022).

Before: "`row_index` is the 1-based position of the scenario row, so two rows of one fingerprint that start in the same second keep distinct ids (0 for a run that is no scenario row: collect, hand)."

After: "`row_index` is the 1-based position of the scenario row, or of the claim's step for a claim, so two rows of one fingerprint that start in the same second keep distinct ids (0 for a run that is no scenario step at all: collect, hand)."

File: tools/lab, `build_result` docstring (1049-1054).

Before: "`row_index` is the 1-based position of the scenario row (0 when the run is no scenario row)"

After: "`row_index` is the 1-based position of the scenario row, or of the claim's step for a claim (0 when the run is no scenario step at all)"

No code change. Call sites verified (grep `make_run_id(` / `build_result(` / `build_hand_result(` in tools/lab; only these four pass an index):

- tools/lab:5478 `_build` result path: `row_index=pair.index + 1`. `pair.index` is the 0-based index into `_plan`'s `steps` list (tools/lab:5356-5363: `match_rows` pairs first, then claims), so rows get their 1-based scenario row position. Correct.
- tools/lab:5493-5495 claim branch: `make_run_id(..., pair.index + 1)`, the same step index, i.e. the claim's 1-based position after the rows. Correct, and it is what the old wording failed to describe.
- tools/lab:5227 `collect`: `0`. Correct.
- tools/lab:7362 `build_hand_result`: `0`. Correct.

## Verification

- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tools -p "test_*.py"`: `Ran 1117 tests`, `OK`.
- tomllib parse of the two edited TOMLs: elf-headers 5 rows, x86-fault 4 rows, both parse.
- Offline loader over the six epic scenarios (`SourceFileLoader` on tools/lab, `sys.dont_write_bytecode`, `load_scenario` + `scenario_card` + `match_rows`): elf-headers 5, pie-address 6, x86-64-syscall 3, faulting-instruction 3, x86-fault 4, siginfo 4 = 25/25, no claims in these files.
- `python3 -B tools/validate.py`: 212 cards, 20 skills: 0 errors, 2 warnings (the two known state-change heuristics).
- `git status --short`: modified dev/lab.md, tools/lab, tools/test_lab.py and the six scenario TOMLs; untracked dev/logs/N18-0.md, N18-M1.md, N18-S.md, N18-H.md, N18-C.md, N18-R.md and this log. Nothing else.
- No `__pycache__` created (`find . -name __pycache__ -newermt "-30 minutes"` is empty; all runs used `-B` / `PYTHONDONTWRITEBYTECODE=1`).

STATUS: DONE
cost: in=41000 out=2600 (estimate)

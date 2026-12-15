# N18-AP: N18 the real --apply run (six scenarios, anchored checks, tag writing)

Files changed by the run: 95 new result files under `dev/lab/results/` (by the tool, not by this lane). No card was retagged: the tool skipped all six cards for size, so `deck/cards/` is unchanged (see Tags). This log (`dev/logs/N18-AP.md`) is the only file authored by this lane.

## Run

Command (exact):

```
python3 -B tools/lab run \
  dev/lab/scenarios/binary-analysis/elf-headers-and-notes-with-readelf.toml \
  dev/lab/scenarios/binary-analysis/pie-address-to-file-offset-in-a-core.toml \
  dev/lab/scenarios/binary-analysis/x86-64-syscall-registers-at-a-crash.toml \
  dev/lab/scenarios/binary-analysis/faulting-instruction-to-fault-address.toml \
  dev/lab/scenarios/process-core/x86-fault-to-signal-and-si-code.toml \
  dev/lab/scenarios/process-core/siginfo-si-code-names-and-values.toml \
  --apply
```

- Exit code: 1 (from the single expected failure; the run did NOT stop early, no STOP line, needs approval 0).
- Elapsed time: 1840 s (about 30.7 minutes), as reported by `ASSESS ... elapsed_s=1840`.

## Report

Full final report, verbatim:

```
lab: stale: no stale vm dirs
lab report 2026-12-15 session 20261215-6b495640
PASS  elf-headers-and-notes-with-readelf row 1 deb13 run 20261215-8e7aff3c
PASS  elf-headers-and-notes-with-readelf row 1 alma9 run 20261215-acab0f84
PASS  elf-headers-and-notes-with-readelf row 1 sles15sp7 run 20261215-66fc6612
PASS  elf-headers-and-notes-with-readelf row 1 sles16 run 20261215-3a3abfb8
PASS  elf-headers-and-notes-with-readelf row 4 deb13 run 20261215-29906cec
PASS  elf-headers-and-notes-with-readelf row 4 alma9 run 20261215-bd38a851
PASS  elf-headers-and-notes-with-readelf row 4 sles15sp7 run 20261215-10a44ed6
PASS  elf-headers-and-notes-with-readelf row 4 sles16 run 20261215-3dbb7cbd
PASS  elf-headers-and-notes-with-readelf row 1 deb13 run 20261215-21fcbb0a
PASS  elf-headers-and-notes-with-readelf row 1 alma9 run 20261215-411b2ea9
PASS  elf-headers-and-notes-with-readelf row 1 sles15sp7 run 20261215-af31053a
PASS  elf-headers-and-notes-with-readelf row 1 sles16 run 20261215-d3b56281
PASS  elf-headers-and-notes-with-readelf row 2 deb13 run 20261215-cf0c7204
PASS  elf-headers-and-notes-with-readelf row 2 alma9 run 20261215-928f829d
PASS  elf-headers-and-notes-with-readelf row 2 sles15sp7 run 20261215-4bbc4715
PASS  elf-headers-and-notes-with-readelf row 2 sles16 run 20261215-7a408b49
PASS  elf-headers-and-notes-with-readelf row 1 deb13 run 20261215-ba561692
PASS  elf-headers-and-notes-with-readelf row 1 alma9 run 20261215-96e631c9
PASS  elf-headers-and-notes-with-readelf row 1 sles15sp7 run 20261215-c7245d24
PASS  elf-headers-and-notes-with-readelf row 1 sles16 run 20261215-6f2d5f9f
PASS  pie-address-to-file-offset-in-a-core row 1 deb13 run 20261215-237aab36
PASS  pie-address-to-file-offset-in-a-core row 1 alma9 run 20261215-654c982e
PASS  pie-address-to-file-offset-in-a-core row 1 sles15sp7 run 20261215-fa417296
PASS  pie-address-to-file-offset-in-a-core row 1 sles16 run 20261215-1e160091
PASS  pie-address-to-file-offset-in-a-core row 2 deb13 run 20261215-98904a7e
PASS  pie-address-to-file-offset-in-a-core row 2 alma9 run 20261215-248a4a7e
PASS  pie-address-to-file-offset-in-a-core row 2 sles15sp7 run 20261215-44a86bc3
PASS  pie-address-to-file-offset-in-a-core row 2 sles16 run 20261215-9771b15b
PASS  pie-address-to-file-offset-in-a-core row 3 deb13 run 20261215-0c6a32e4
PASS  pie-address-to-file-offset-in-a-core row 3 alma9 run 20261215-30436d1b
PASS  pie-address-to-file-offset-in-a-core row 3 sles15sp7 run 20261215-9e18f343
PASS  pie-address-to-file-offset-in-a-core row 3 sles16 run 20261215-253caf69
PASS  pie-address-to-file-offset-in-a-core row 4 deb13 run 20261215-62b8fe74
PASS  pie-address-to-file-offset-in-a-core row 4 alma9 run 20261215-287bc566
PASS  pie-address-to-file-offset-in-a-core row 4 sles15sp7 run 20261215-6753497a
PASS  pie-address-to-file-offset-in-a-core row 4 sles16 run 20261215-e061ac6d
PASS  pie-address-to-file-offset-in-a-core row 5 deb13 run 20261215-194c8427
PASS  pie-address-to-file-offset-in-a-core row 5 alma9 run 20261215-091dd1ac
PASS  pie-address-to-file-offset-in-a-core row 5 sles16 run 20261215-c73b470e
PASS  pie-address-to-file-offset-in-a-core row 5 sles15sp7 run 20261215-2d9dea6d
PASS  x86-64-syscall-registers-at-a-crash row 1 deb13 run 20261215-68178a6b
PASS  x86-64-syscall-registers-at-a-crash row 1 alma9 run 20261215-71afb30a
PASS  x86-64-syscall-registers-at-a-crash row 1 sles15sp7 run 20261215-dbe0cd48
PASS  x86-64-syscall-registers-at-a-crash row 1 sles16 run 20261215-59ae438b
PASS  x86-64-syscall-registers-at-a-crash row 2 deb13 run 20261215-3492a450
PASS  x86-64-syscall-registers-at-a-crash row 2 alma9 run 20261215-fbb5a4f0
PASS  x86-64-syscall-registers-at-a-crash row 2 sles15sp7 run 20261215-b7416820
PASS  x86-64-syscall-registers-at-a-crash row 2 sles16 run 20261215-52244807
PASS  x86-64-syscall-registers-at-a-crash row 3 alma9 run 20261215-fc704fe4
PASS  x86-64-syscall-registers-at-a-crash row 3 sles15sp7 run 20261215-0e26df3c
PASS  x86-64-syscall-registers-at-a-crash row 3 sles16 run 20261215-513b9b70
PASS  faulting-instruction-to-fault-address row 1 deb13 run 20261215-059db92e
PASS  faulting-instruction-to-fault-address row 1 alma9 run 20261215-5c0dd817
PASS  faulting-instruction-to-fault-address row 1 sles15sp7 run 20261215-bad7bbd1
PASS  faulting-instruction-to-fault-address row 1 sles16 run 20261215-3890a79d
PASS  faulting-instruction-to-fault-address row 2 deb13 run 20261215-f6802139
PASS  faulting-instruction-to-fault-address row 2 alma9 run 20261215-06c92277
PASS  faulting-instruction-to-fault-address row 2 sles15sp7 run 20261215-b36088d4
PASS  faulting-instruction-to-fault-address row 2 sles16 run 20261215-d7696b2b
PASS  faulting-instruction-to-fault-address row 3 deb13 run 20261215-9e3af713
PASS  faulting-instruction-to-fault-address row 3 alma9 run 20261215-c404d91e
PASS  faulting-instruction-to-fault-address row 3 sles15sp7 run 20261215-d96bcc83
PASS  faulting-instruction-to-fault-address row 3 sles16 run 20261215-f96ae2b9
PASS  x86-fault-to-signal-and-si-code row 1 deb13 run 20261215-2f744ab8
PASS  x86-fault-to-signal-and-si-code row 1 alma9 run 20261215-719f2ad6
PASS  x86-fault-to-signal-and-si-code row 1 sles15sp7 run 20261215-e089f5c3
PASS  x86-fault-to-signal-and-si-code row 1 sles16 run 20261215-d982d92c
PASS  x86-fault-to-signal-and-si-code row 1 deb13 run 20261215-e7b88e3b
PASS  x86-fault-to-signal-and-si-code row 1 alma9 run 20261215-cfdeea61
PASS  x86-fault-to-signal-and-si-code row 1 sles15sp7 run 20261215-e9b83c26
PASS  x86-fault-to-signal-and-si-code row 1 sles16 run 20261215-c8c6b3f7
PASS  x86-fault-to-signal-and-si-code row 1 deb13 run 20261215-b0e02860
PASS  x86-fault-to-signal-and-si-code row 1 alma9 run 20261215-829900f6
PASS  x86-fault-to-signal-and-si-code row 1 sles15sp7 run 20261215-52ea054a
PASS  x86-fault-to-signal-and-si-code row 1 sles16 run 20261215-2af7d094
PASS  x86-fault-to-signal-and-si-code row 1 deb13 run 20261215-e0a223fb
PASS  x86-fault-to-signal-and-si-code row 1 alma9 run 20261215-f9ff5481
PASS  x86-fault-to-signal-and-si-code row 1 sles15sp7 run 20261215-028ca54f
PASS  x86-fault-to-signal-and-si-code row 1 sles16 run 20261215-b215444c
PASS  siginfo-si-code-names-and-values row 1 deb13 run 20261215-eb43d0db
PASS  siginfo-si-code-names-and-values row 1 alma9 run 20261215-9af4ba22
PASS  siginfo-si-code-names-and-values row 1 sles15sp7 run 20261215-88e915de
PASS  siginfo-si-code-names-and-values row 1 sles16 run 20261215-11a680df
PASS  siginfo-si-code-names-and-values row 1 deb13 run 20261215-df977b22
PASS  siginfo-si-code-names-and-values row 1 alma9 run 20261215-422ccd32
PASS  siginfo-si-code-names-and-values row 1 sles15sp7 run 20261215-daa358be
PASS  siginfo-si-code-names-and-values row 1 sles16 run 20261215-d723bd29
PASS  siginfo-si-code-names-and-values row 1 deb13 run 20261215-feb17679
PASS  siginfo-si-code-names-and-values row 1 alma9 run 20261215-cfad8427
PASS  siginfo-si-code-names-and-values row 1 sles15sp7 run 20261215-cde1d648
PASS  siginfo-si-code-names-and-values row 1 sles16 run 20261215-96fdb0fa
PASS  siginfo-si-code-names-and-values row 1 deb13 run 20261215-d67c8874
PASS  siginfo-si-code-names-and-values row 1 alma9 run 20261215-b6301218
PASS  siginfo-si-code-names-and-values row 1 sles15sp7 run 20261215-a4fe3caf
PASS  siginfo-si-code-names-and-values row 1 sles16 run 20261215-736d3d02
FAIL  x86-64-syscall-registers-at-a-crash row 3 deb13  class scenario bug  check exit_code exit code 2; check regex no match
NOTE  apply: SKIP  elf-headers-and-notes-with-readelf  skipped size (746 tokens > 700)
NOTE  apply: SKIP  pie-address-to-file-offset-in-a-core  skipped size (776 tokens > 700)
NOTE  apply: SKIP  x86-64-syscall-registers-at-a-crash  skipped size (731 tokens > 700)
NOTE  apply: SKIP  faulting-instruction-to-fault-address  skipped size (743 tokens > 700)
NOTE  apply: SKIP  x86-fault-to-signal-and-si-code  skipped size (716 tokens > 700)
NOTE  apply: SKIP  siginfo-si-code-names-and-values  skipped size (713 tokens > 700)
ASSESS rows_with_check=96 rows_without_check=0 tag_drops=0 elapsed_s=1840
--- lab: ran 96, pass 95, fail 1 (scenario bug 1, card disagreement 0, environment 0, refused 0), needs approval 0, tags written 0
```

## Tags

No card row was tagged. The report contains no `TAGS` line; instead the apply step emitted one `NOTE  apply: SKIP` line per card, and the summary line ends `tags written 0`:

- elf-headers-and-notes-with-readelf: SKIP, size 746 tokens > 700.
- pie-address-to-file-offset-in-a-core: SKIP, size 776 tokens > 700.
- x86-64-syscall-registers-at-a-crash: SKIP, size 731 tokens > 700.
- faulting-instruction-to-fault-address: SKIP, size 743 tokens > 700.
- x86-fault-to-signal-and-si-code: SKIP, size 716 tokens > 700.
- siginfo-si-code-names-and-values: SKIP, size 713 tokens > 700.

Per-card diff from `git diff --stat` over the six cards: empty. `git status --porcelain deck/cards/` is empty. No row changed tag, no `lab_record` id was added, no `verified:` front-matter field changed. The six cards are byte-for-byte unchanged.

## Results

- Baseline before the run: 472 result files.
- New result files written by this run: 95 (expected 96).
- Total after the run: 567 (expected 568).
- Why 95 and not 96: the one FAIL (`x86-64-syscall-registers-at-a-crash row 3 deb13`) printed no `run <id>` suffix and wrote no result file, so the 96 row-runs left 95 result files.

## Verification

`python3 -B tools/lab verify`:

```
lab: verify needs RUN-ID..., --all or --bases
```

Exit code 2 (usage error: bare `verify` requires run-ids, `--all` or `--bases`; no arguments were in the instruction, and per the "do not retry with changed arguments" rule it was not rerun with `--all`). No tags were written this run, so there were no new tags to check against result files.

`python3 -B tools/validate.py`:

```
WARN  deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
WARN  deck/cards/live-system/stuck-process-first-split-by-state-letter-and-syscall.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
212 cards, 20 skills: 0 errors, 2 warnings
```

Exit code 0. Matches expectation (212 cards, 20 skills, 0 errors, 2 warnings). No stale generated files: since no card was retagged, the deck index and `dist/` still match, so `tools/build.py` and `tools/export.py` were not needed and were not run.

## State

`git status --short` after the run:

- Modified (tracked, 9, unchanged from baseline): `dev/lab.md`, the six scenario TOMLs (`binary-analysis/elf-headers-and-notes-with-readelf.toml`, `binary-analysis/faulting-instruction-to-fault-address.toml`, `binary-analysis/pie-address-to-file-offset-in-a-core.toml`, `binary-analysis/x86-64-syscall-registers-at-a-crash.toml`, `process-core/siginfo-si-code-names-and-values.toml`, `process-core/x86-fault-to-signal-and-si-code.toml`), `tools/lab`, `tools/test_lab.py`.
- New (untracked): 95 result JSON files under `dev/lab/results/`, written by the tool.
- Untracked logs (pre-existing at baseline): `dev/logs/N18-0.md`, `N18-C.md`, `N18-FX.md`, `N18-H.md`, `N18-M1.md`, `N18-R.md`, `N18-R2.md`, `N18-S.md`.
- Untracked log (added by this lane): `dev/logs/N18-AP.md`.
- Deck cards: unchanged. No `dev/lab/requests.txt` line (needs approval 0). No STOP line. No other deviations beyond the two recorded above (result count 567 not 568; zero tags written because all six cards exceeded 700 tokens).

STATUS: DONE
cost: in=high out=medium (estimate)

# N16 phase handoff

## State
- Epic N16 (core-fixture lab epic, batch 1: six scenario files authored plus four dev/lab/sources.txt package rows) complete; HEAD before the batch c3ee295 (the N15 tip; 10 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; N16 touched dev/lab/ only).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1114 tests OK (N16 adds no tests).
- New scenarios (23 rows; all kind vm, changes_state false, kernel_dependent true, fixture natural; exploration batch: exit_code checks only, no positive checks yet - the anchored checks are batch 3, after the N17 run): dev/lab/scenarios/binary-analysis/elf-headers-and-notes-with-readelf.toml (4 rows: S1 core -h/-n, S2 PIE -h/-l -W), pie-address-to-file-offset-in-a-core.toml (5 rows, S2, FADDR tentative 0x0 until the N17 nm read), faulting-instruction-to-fault-address.toml (3 rows, S3: non-canonical REG=rax, hlt, int3), x86-64-syscall-registers-at-a-crash.toml (3 rows, stretch: blocked read plus kill -SEGV, catch syscall 0, grep __NR_read; glibc-devel deferred), dev/lab/scenarios/process-core/siginfo-si-code-names-and-values.toml (4 rows: S1 crash, S3 hlt/non-canonical/int3), x86-fault-to-signal-and-si-code.toml (4 rows, S3: hlt, non-canonical, int3, NULL-store control at offset 0x8). All 23 rows fingerprint-matched to card rows by the tools/lab offline loader.
- Sources: four package rows added (gdb sles 256; elfutils debian/rhel/sles 512, rhel stand_in yes); 34 rows total, all approved yes; approvals.txt and requests.txt do not exist (not needed).
- Test guard: tools/test_lab.py's pinned sources-row guard (SourcesTest::test_repo_sources_file_has_the_approved_rows) was updated by N16-FX2 (L) to 34 rows and the four new item names; the first close attempt was refused by the stale guard (34 != 30) and stopped before writing anything.
- N16-R (H) verdict fixed, two C defects the loader cannot see: the __asm__volatile( spacing (6 pre blocks, 3 files) and the implicit read declaration in /tmp/block.c (an error on gcc 14 and later); N16-FX (M) applied both; N16-R2 (H) re-review approved (7 of 7 specimen sources compile with the pre flags plus the non-PIE twin, 23 of 23 loader match, diff scope clean).
- Commit attribution: the four TOMLs that N16-FX fixed are committed by their authoring entries (N16-A, N16-B, N16-C) with the final content; N16-FX's commit holds the fix log (its log's "Files changed" lists the four TOMLs that carry the fixes).
- Not done: N17 exploration run (tools/lab doctor, fetch, run without --apply), N18 final checks plus the real --apply run, N19 hedge-removal card edits (review-gated), level A (D2 and D5 answered), level C (C2 approved; C1 needs the model name), entry 6 (per-tool reading approved; ADR draft next), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go with your recommendations" - the five-item sequence: (1) the D3 fetch (batch N15, done); (2) the lab epic, minimum set (gdb for sles, elfutils for the three families, stretch row in, no image rows) - N16 is its batch 1; (3) level A (D2: two classes; D5: A1 and A4); (4) level C (C2 now; C1 when the model is named); (5) entry 6 (per-tool reading; ADR draft first).
- Still open: the level C model name (C1); entry 47 (a) the found-words reading and (b) the No 18 handling; the entry 6 ADR adoption; the push.

## In flight
- None. All N16 lanes are merged in the batch commits (N16-0, N16-A, N16-B, N16-C, N16-R, N16-FX, N16-R2, N16-FX2, N16-Z).

## Traps
- The pre blocks end in `; true` (the crasher exits non-zero by design), so a build failure hides: a failed specimen compile shows up as a missing core, not a pre error. N16-R caught two specimen C defects this way (the __asm__volatile spacing; the implicit read declaration on gcc 14 and later) - future authoring batches should compile-test specimen sources before the review.
- Tracked input files may carry pinned test guards: dev/lab/sources.txt is pinned by tools/test_lab.py (row count plus exact item set); a batch that adds rows must update the guard in the same batch (done by N16-FX2).
- The tools/lab loader (load_scenario / scenario_card / match_rows via import) is the offline scenario check; import with -B and delete any __pycache__.
- taskcommit: every changed file must be listed in exactly one manifest entry (the staged-set check); a fix lane that touches another lane's files commits only its own log, and the authoring entries carry the final content (applied for N16-FX).
- The pie scenario's FADDR is tentative (0x0): N17 reads the crashing function's file address from `nm /tmp/pie.bin`; N18 sets the real value and the anchored check.
- glibc-devel is in no target's packages: if N17 shows /usr/include/asm/unistd_64.h missing on a target, a later batch adds the row.
- SLES gcc and gdb may sit in an add-on module of the registered base: unknown until the first N17 run.
- The N16-0 log ends STATUS: DONE but its reply was BLOCKED, because the orchestrator's prompt carried two wrong expectations (it expected 5 image rows where the prompt itself listed eight, and 12 process-core scenario files where eight exist); the repo state it found was correct.
- Carried over: the /tmp-copy trap (a /tmp copy of a tool that imports _lib needs the bin/ plus symlink pattern); the oops headline file is arch/x86/mm/fault.c; the martian and TCP sources rows are documentation-only; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (a review commit precedes a card change; the verdict log needs per-card lines); the conntrack card sits exactly at the 700-token ceiling; report deltas compare per-tag results, not check totals.

## Next
- Next run: N17 - the exploration run of the six scenarios (tools/lab doctor, fetch of the approved rows, run without --apply): the long VM lane; reads the excerpts, guest kernels and image digests; settles the SLES add-on and glibc-devel questions; records FADDR from nm.

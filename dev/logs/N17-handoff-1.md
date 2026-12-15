# N17 phase handoff

## State
- Epic N17 (core-fixture lab epic, batch 2: exploration run of the six scenarios without --apply) complete; HEAD before the batch 3a0038b (the N16 tip; 19 commits ahead of origin, nothing pushed); the batch commits follow in git log; nothing pushed.
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing).
- Full test suite: 1114 tests OK (N17 adds no tests).
- Exploration run: 92 row-runs on the four targets (debian13, alma9/rhel9 stand-in, sles15sp7, sles16); 84 result files (dev/lab/results/, 20261215-*); 0 tags written; 8 FAILs, all classified in N17-E (3 duplicate run-id, 4 step timeout, 1 scenario bug).
- Observables (all from the result-file excerpts; dev/logs/N17-E.md): S1 kernel-written core held on all four (Type CORE; NT_PRSTATUS, NT_PRPSINFO, NT_SIGINFO, NT_AUXV, NT_FILE; Page size: 4096 - a gdb-made core said 1; si_signo 11, si_code 1). S2 held on all four (Type DYN; label "Shared object file" on alma9, "Position-Independent Executable file" on the other three - the binutils difference the card's Pitfall names; first LOAD VirtAddr 0 inferred from the PHDR rows, the excerpt cuts the LOAD lines; eu-unstrip shows /tmp/pie.bin at a random base; addr2line with the tentative FADDR printed ?? as expected). S3 held on all four (hlt and non-canonical: SIGSEGV, si_code 128, si_addr 0; int3: SIGTRAP, 128; NULL store: si_code 1, si_addr 8; the faulting-instruction rows show mov (%rax),%eax with rax 0x4000000000000008 and $pc after the int3). Stretch: row 2 printed the catchpoint on all four; row 3 printed __NR_read 0 on alma9, sles15sp7 and sles16, and is missing on deb13 (exit 2).
- Failures (N17-E): three duplicate run-id collisions - the run id is sha256(fingerprint, target, scenario sha, image digest, start second), so same-fingerprint rows starting in the same second collide and the later record is refused (a result is never overwritten); the lost records (hlt in siginfo deb13, non-canonical in x86-fault alma9, int3 in x86-fault deb13) all ran with exit 0 and expected values, and other scenarios cover those fixture-target pairs, so no re-run; four step timeouts on stretch row 1 - the backgrounded `sleep 60` fifo writer holds the captured output pipes, so the step cannot end before the 60 s cap; one scenario bug - the header path /usr/include/asm/unistd_64.h is missing on deb13, a card-disagreement candidate for the review gate (the card says "header path per family: not checked").
- Open questions answered: SLES add-on - the base repos sufficed for gcc, gdb, binutils and elfutils on both SLES images; glibc-devel - only the debian13 header path is an issue; FADDR per target - 0x1135 (alma9, deb13, sles16) versus 0x6e6 (sles15sp7), so one static value does not work and pie row 5 must be split. Guests: deb13 6.12.118+deb13 (on the 8 December image base - the 15 December re-fetch was never turned into a base; the human decides before --apply), alma9 5.14.0-741.27.1.el9_9 (stand-in for rhel9), sles15sp7 6.4.0-150700.53.90, sles16 6.12.0-160000.40; all bios, no null guest fields.
- Not done: N18 (the make_run_id fix, the stretch pre fix, the pie row 5 FADDR split, the anchored checks, the deb13 refresh decision, the real --apply run), N19 (hedge-removal card edits through the review gate, including the debian header-path card disagreement), level A (D2 and D5 answered), level C (C2 approved; C1 needs the model name), entry 6 (per-tool reading approved; ADR draft next), the push.

## Decisions
- Answered at this gate (2026-12-15): the human's "go" for the N17 plan (preflight, fetch, two run lanes, analysis, close).
- Still open: the deb13 image refresh before --apply (keep the 8 December base or rebuild from the 15 December download); the level C model name (C1); entry 47 (a) the found-words reading and (b) the No 18 handling; the entry 6 ADR adoption; the push.

## In flight
- None. All N17 lanes are merged in the batch commits (N17-0, N17-F, N17-R1, N17-R2, N17-E, N17-Z).

## Traps
- The run id is sha256(fingerprint, target, scenario sha, image digest, start second): same-fingerprint rows starting in the same second collide and the later record is refused (a result is never overwritten). Three records were lost this way; make_run_id must be fixed before the --apply run (N18).
- A backgrounded process in a pre inherits the captured output pipes: a pre must not leave a child holding them (the stretch row 1 sleep 60 leaked them; the step timed out at 60 s on all four targets).
- The result-file excerpt is 512 bytes: the anchored checks (N18) must anchor on what is visible in the excerpts; the checks themselves run on the live output.
- The specimens are PIE by default on deb13 only: no check may anchor on an absolute address.
- The NULL-store specimen stores, but the card's seen case is a load: do not anchor on the instruction text for the x86-fault row 4.
- The non-PIE twin (/tmp/nopie.bin) is built by the S2 pre but no row exercises it (a candidate row for N18).
- The deb13 results are on the 8 December image base: the 15 December re-fetch (new upstream digest) was never turned into a base.
- /tmp/opencode vanished mid-N17 (a system tmp cleanup): the run lanes' scratch logs were gone by the close; N17-E had already read them.
- Carried over: the /tmp-copy trap (a /tmp copy of a tool that imports _lib needs the bin/ plus symlink pattern); the oops headline file is arch/x86/mm/fault.c; the martian and TCP sources rows are documentation-only; the level-B snapshots (N11, N14, N15) are frozen, re-derive never edit; the taskcommit card gate (a review commit precedes a card change; the verdict log needs per-card lines); the conntrack card sits exactly at the 700-token ceiling; report deltas compare per-tag results, not check totals; every changed file is listed in exactly one manifest entry.

## Next
- Next run: N18 - final checks and the real --apply run: the make_run_id fix (the tool, review-gated), the stretch pre fix, the pie row 5 FADDR split, the anchored checks over all rows, the deb13 refresh decision, the stretch scenario re-run, the --apply run, tag verification, close.
